"""Expose configuration, aggregate ingestion, and reporting through HTTP."""

from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Response, status

from automation_model_evaluation.config import Settings
from automation_model_evaluation.repository import ConflictError, NotFoundError, Repository
from automation_model_evaluation.reports import ranked_rows
from automation_model_evaluation.schemas import AggregateDelta, NamedResource, VariantResource

app = FastAPI(title="Automation Model Evaluation")


def repository() -> Repository:
    """Provide each request with access to the canonical PostgreSQL store."""
    return Repository(Settings.from_environment().database_url)


def translate(action: object) -> object:
    """Present storage failures as stable HTTP errors for every API caller."""
    try:
        return action()  # type: ignore[operator]
    except NotFoundError as exc:
        raise HTTPException(404, "resource not found") from exc
    except ConflictError as exc:
        raise HTTPException(409, "resource conflicts with existing data") from exc


@app.get("/health", tags=["operations"])
def health() -> dict[str, str]:
    """Return a lightweight process health response."""
    return {"status": "ok"}


@app.get("/controls")
def list_controls(store: Repository = Depends(repository)) -> list[dict]:
    """List the controls that own all other evaluation dimensions."""
    return store.list_resources("controls")


@app.post("/controls/{control_id}", status_code=201)
def create_control(control_id: str, body: NamedResource, store: Repository = Depends(repository)) -> dict:
    """Register a control as the root of an evaluation namespace."""
    return translate(lambda: store.create_resource("controls", control_id, None, body.name))  # type: ignore[return-value]


@app.get("/controls/{control_id}")
def get_control(control_id: str, store: Repository = Depends(repository)) -> dict:
    """Return one control by its caller-assigned identifier."""
    return translate(lambda: store.get_resource("controls", control_id))  # type: ignore[return-value]


@app.put("/controls/{control_id}")
def update_control(control_id: str, body: NamedResource, store: Repository = Depends(repository)) -> dict:
    """Replace the human-readable metadata for a control."""
    return translate(lambda: store.update_resource("controls", control_id, None, body.name))  # type: ignore[return-value]


@app.delete("/controls/{control_id}", status_code=204)
def delete_control(control_id: str, store: Repository = Depends(repository)) -> Response:
    """Remove a control and all evaluation data owned by it."""
    translate(lambda: store.delete_resource("controls", control_id))
    return Response(status_code=204)


def child_routes(table: str, path: str, parameter: str, is_variant: bool = False) -> None:
    """Give each control-owned dimension the same CRUD API contract."""
    body_type = VariantResource if is_variant else NamedResource

    def list_child(control_id: str, store: Repository = Depends(repository)) -> list[dict]:
        """List one kind of evaluation dimension owned by a control."""
        return store.list_resources(table, control_id)

    def create_child(control_id: str, resource_id: str, body: body_type, store: Repository = Depends(repository)) -> dict:  # type: ignore[valid-type]
        """Register a model, condition, or evaluation variant for a control."""
        return translate(lambda: store.create_resource(table, control_id, resource_id, body.name, getattr(body, "description", "")))  # type: ignore[return-value]

    def get_child(control_id: str, resource_id: str, store: Repository = Depends(repository)) -> dict:
        """Return one control-owned evaluation dimension."""
        return translate(lambda: store.get_resource(table, control_id, resource_id))  # type: ignore[return-value]

    def update_child(control_id: str, resource_id: str, body: body_type, store: Repository = Depends(repository)) -> dict:  # type: ignore[valid-type]
        """Replace the human-readable metadata for an evaluation dimension."""
        return translate(lambda: store.update_resource(table, control_id, resource_id, body.name, getattr(body, "description", "")))  # type: ignore[return-value]

    def delete_child(control_id: str, resource_id: str, store: Repository = Depends(repository)) -> Response:
        """Remove a dimension and aggregate data that depends on it."""
        translate(lambda: store.delete_resource(table, control_id, resource_id))
        return Response(status_code=204)

    app.add_api_route(path, list_child, methods=["GET"])
    target = path + "/{" + parameter + "}"
    app.add_api_route(target, create_child, methods=["POST"], status_code=201)
    app.add_api_route(target, get_child, methods=["GET"])
    app.add_api_route(target, update_child, methods=["PUT"])
    app.add_api_route(target, delete_child, methods=["DELETE"], status_code=204)


# Models, conditions, and variants are independent siblings under a control.
child_routes("models", "/controls/{control_id}/models", "resource_id")
child_routes("conditions", "/controls/{control_id}/conditions", "resource_id")
child_routes("evaluation_variants", "/controls/{control_id}/evaluation-variants", "resource_id", True)


@app.post("/controls/{control_id}/models/{model_id}/conditions/{condition_id}/evaluation-variants/{variant_id}/aggregate")
def add_delta(control_id: str, model_id: str, condition_id: str, variant_id: str, body: AggregateDelta, idempotency_key: str = Header(...), store: Repository = Depends(repository)) -> dict:
    """Accumulate one retry-safe binary observation for a valid combination."""
    if not idempotency_key.strip():
        raise HTTPException(422, "Idempotency-Key must not be empty")
    replay = translate(lambda: store.add_delta(control_id, model_id, condition_id, variant_id, body, idempotency_key))
    return {"idempotent_replay": replay}


@app.get("/controls/{control_id}/aggregates")
def aggregates(control_id: str, evaluation_variant_id: Optional[str] = None, ranked: bool = False, store: Repository = Depends(repository)) -> list[dict]:
    """Return observed combinations, optionally enriched with comparable ranks."""
    rows = store.list_aggregates(control_id, evaluation_variant_id)
    return ranked_rows(rows) if ranked else rows
