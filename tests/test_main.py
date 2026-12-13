"""Contract coverage for API behavior that does not require PostgreSQL."""

from fastapi.testclient import TestClient

from automation_model_evaluation.main import app


def test_health() -> None:
    """The process health endpoint remains usable without touching storage."""
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
