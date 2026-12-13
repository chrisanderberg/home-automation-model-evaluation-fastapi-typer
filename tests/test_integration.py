"""Opt-in PostgreSQL integration coverage for the main data path."""

import os
import uuid

import pytest
from fastapi.testclient import TestClient

from automation_model_evaluation.main import app


pytestmark = pytest.mark.skipif(
    os.getenv("AME_RUN_INTEGRATION") != "1",
    reason="set AME_RUN_INTEGRATION=1 with a PostgreSQL AME_DATABASE_URL",
)


def test_aggregate_ingestion_rejects_cross_control_data_and_retries() -> None:
    """The database rejects mixed ownership and counts a retried delta once."""
    suffix = uuid.uuid4().hex
    control = "control-" + suffix
    other_control = "other-" + suffix
    client = TestClient(app)
    try:
        assert client.post("/controls/" + control, json={"name": "Control"}).status_code == 201
        assert client.post("/controls/" + other_control, json={"name": "Other"}).status_code == 201
        assert client.post("/controls/" + control + "/models/model", json={"name": "Model"}).status_code == 201
        assert client.post("/controls/" + control + "/conditions/night", json={"name": "Night"}).status_code == 201
        assert client.post("/controls/" + other_control + "/conditions/hot", json={"name": "Hot"}).status_code == 201
        assert client.post("/controls/" + control + "/evaluation-variants/strict", json={"name": "Strict"}).status_code == 201
        payload = {"acceptable_duration_ms": 90, "unacceptable_duration_ms": 10}
        headers = {"Idempotency-Key": "request-" + suffix}
        invalid = client.post("/controls/" + control + "/models/model/conditions/hot/evaluation-variants/strict/aggregate", json=payload, headers=headers)
        assert invalid.status_code == 404
        endpoint = "/controls/" + control + "/models/model/conditions/night/evaluation-variants/strict/aggregate"
        assert client.post(endpoint, json=payload, headers=headers).json() == {"idempotent_replay": False}
        assert client.post(endpoint, json=payload, headers=headers).json() == {"idempotent_replay": True}
        rows = client.get("/controls/" + control + "/aggregates?evaluation_variant_id=strict").json()
        assert rows[0]["acceptable_duration_ms"] == 90
        assert rows[0]["unacceptable_duration_ms"] == 10
    finally:
        client.delete("/controls/" + control)
        client.delete("/controls/" + other_control)
