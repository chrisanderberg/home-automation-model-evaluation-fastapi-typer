"""Persist control-scoped configuration and privacy-preserving aggregates."""

import hashlib
import json
from typing import Any, Optional

import psycopg
from psycopg.rows import dict_row

from automation_model_evaluation.schemas import AggregateDelta


class NotFoundError(Exception):
    """A requested resource or valid control-owned combination does not exist."""

    pass


class ConflictError(Exception):
    """A write would violate identity or idempotency expectations."""

    pass


class Repository:
    """Keep PostgreSQL details behind the API's domain-oriented operations."""

    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def _connect(self) -> psycopg.Connection[Any]:
        """Open a transaction-scoped connection that returns JSON-ready rows."""
        return psycopg.connect(self.database_url, row_factory=dict_row)

    def list_resources(self, table: str, control_id: Optional[str] = None) -> list[dict[str, Any]]:
        """List controls or one kind of dimension belonging to a control."""
        query, values = "SELECT * FROM " + table, ()
        if control_id and table != "controls":
            query += " WHERE control_id = %s"
            values = (control_id,)
        query += " ORDER BY name"
        with self._connect() as con, con.cursor() as cur:
            cur.execute(query, values)
            return list(cur.fetchall())

    def get_resource(self, table: str, control_id: str, resource_id: Optional[str] = None) -> dict[str, Any]:
        """Find a control or a dimension within its owning control."""
        if table == "controls":
            query, values = "SELECT * FROM controls WHERE control_id = %s", (control_id,)
        else:
            column = {"models": "model_id", "conditions": "condition_id", "evaluation_variants": "evaluation_variant_id"}[table]
            query, values = "SELECT * FROM " + table + " WHERE control_id = %s AND " + column + " = %s", (control_id, resource_id)
        with self._connect() as con, con.cursor() as cur:
            cur.execute(query, values)
            row = cur.fetchone()
        if row is None:
            raise NotFoundError()
        return row

    def create_resource(self, table: str, control_id: str, resource_id: Optional[str], name: str, description: str = "") -> dict[str, Any]:
        """Create configuration while preserving ownership and unique identity."""
        if table == "controls":
            query, values = "INSERT INTO controls (control_id, name) VALUES (%s, %s)", (control_id, name)
        else:
            column = {"models": "model_id", "conditions": "condition_id", "evaluation_variants": "evaluation_variant_id"}[table]
            columns, values = "control_id, " + column + ", name", (control_id, resource_id, name)
            if table == "evaluation_variants":
                columns += ", description"
                values += (description,)
            query = "INSERT INTO " + table + " (" + columns + ") VALUES (" + ", ".join(["%s"] * len(values)) + ")"
        try:
            with self._connect() as con, con.cursor() as cur:
                cur.execute(query, values)
        except psycopg.errors.ForeignKeyViolation as exc:
            raise NotFoundError() from exc
        except psycopg.errors.UniqueViolation as exc:
            raise ConflictError() from exc
        return self.get_resource(table, control_id, resource_id)

    def update_resource(self, table: str, control_id: str, resource_id: Optional[str], name: str, description: str = "") -> dict[str, Any]:
        """Update display metadata without changing resource identity or ownership."""
        if table == "controls":
            query, values = "UPDATE controls SET name = %s WHERE control_id = %s", (name, control_id)
        else:
            column = {"models": "model_id", "conditions": "condition_id", "evaluation_variants": "evaluation_variant_id"}[table]
            query = "UPDATE " + table + " SET name = %s" + (", description = %s" if table == "evaluation_variants" else "") + " WHERE control_id = %s AND " + column + " = %s"
            values = (name, description, control_id, resource_id) if table == "evaluation_variants" else (name, control_id, resource_id)
        with self._connect() as con, con.cursor() as cur:
            cur.execute(query, values)
            if cur.rowcount == 0:
                raise NotFoundError()
        return self.get_resource(table, control_id, resource_id)

    def delete_resource(self, table: str, control_id: str, resource_id: Optional[str] = None) -> None:
        """Delete configuration and let database cascades remove dependent data."""
        if table == "controls":
            query, values = "DELETE FROM controls WHERE control_id = %s", (control_id,)
        else:
            column = {"models": "model_id", "conditions": "condition_id", "evaluation_variants": "evaluation_variant_id"}[table]
            query, values = "DELETE FROM " + table + " WHERE control_id = %s AND " + column + " = %s", (control_id, resource_id)
        with self._connect() as con, con.cursor() as cur:
            cur.execute(query, values)
            if cur.rowcount == 0:
                raise NotFoundError()

    def add_delta(self, control_id: str, model_id: str, condition_id: str, variant_id: str, delta: AggregateDelta, request_id: str) -> bool:
        """Add aggregate evidence exactly once for one model-condition-variant row."""
        payload = {"control_id": control_id, "model_id": model_id, "condition_id": condition_id, "variant_id": variant_id, **delta.model_dump()}
        fingerprint = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        with self._connect() as con, con.cursor() as cur:
            # An idempotency key identifies one exact aggregate update, not merely a request name.
            cur.execute("INSERT INTO ingestion_requests (request_id, payload_fingerprint) VALUES (%s, %s) ON CONFLICT DO NOTHING RETURNING request_id", (request_id, fingerprint))
            if cur.fetchone() is None:
                cur.execute("SELECT payload_fingerprint FROM ingestion_requests WHERE request_id = %s", (request_id,))
                if cur.fetchone()["payload_fingerprint"] != fingerprint:
                    raise ConflictError()
                return True
            try:
                # Aggregate rows retain totals only; individual observations are intentionally discarded.
                cur.execute("""INSERT INTO aggregates VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (control_id, model_id, condition_id, evaluation_variant_id) DO UPDATE SET
                acceptable_duration_ms = aggregates.acceptable_duration_ms + EXCLUDED.acceptable_duration_ms,
                unacceptable_duration_ms = aggregates.unacceptable_duration_ms + EXCLUDED.unacceptable_duration_ms,
                acceptable_to_unacceptable_transition_count = aggregates.acceptable_to_unacceptable_transition_count + EXCLUDED.acceptable_to_unacceptable_transition_count,
                unacceptable_to_acceptable_transition_count = aggregates.unacceptable_to_acceptable_transition_count + EXCLUDED.unacceptable_to_acceptable_transition_count""", (control_id, model_id, condition_id, variant_id, *delta.model_dump().values()))
            except psycopg.errors.ForeignKeyViolation as exc:
                raise NotFoundError() from exc
        return False

    def list_aggregates(self, control_id: str, variant_id: Optional[str] = None) -> list[dict[str, Any]]:
        """Return observed combinations in stable report order."""
        query, values = "SELECT * FROM aggregates WHERE control_id = %s", (control_id,)
        if variant_id:
            query += " AND evaluation_variant_id = %s"
            values += (variant_id,)
        query += " ORDER BY evaluation_variant_id, model_id, condition_id"
        with self._connect() as con, con.cursor() as cur:
            cur.execute(query, values)
            return list(cur.fetchall())
