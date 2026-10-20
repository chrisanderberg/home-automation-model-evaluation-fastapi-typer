"""FastAPI application entry point."""

from fastapi import FastAPI

app = FastAPI(title="Automation Model Evaluation")


@app.get("/health", tags=["operations"])
def health() -> dict[str, str]:
    """Return a lightweight process health response."""
    return {"status": "ok"}
