# Automation Model Evaluation

An in-progress FastAPI, PostgreSQL, and Typer project for privacy-preserving
evaluation of home-automation behavior.

The service receives binary acceptable/unacceptable aggregate observations from
control systems. It compares model-condition combinations under configurable
evaluation variants without storing raw device or sensor histories.

## Current status

The project is in planning and bootstrap preparation. Application code has not
been hardened for production, but the one-shot MVP is implemented.

## Read first

- `PROJECT.md` explains the problem and project boundary.
- `REQUIREMENTS.md` defines current implementation constraints.
- `docs/IMPLEMENTATION_PLAN.md` defines the planned milestone sequence.

## Intended MVP

- FastAPI CRUD and data API
- PostgreSQL canonical datastore
- Typer CLI that fetches results through the API and displays reports

An interactive interface is deferred. The later direction is Jinja templates,
modern CSS, and optional htmx rather than a Vite SPA.

## Run locally

```bash
cp .env.example .env
docker compose up -d --wait db
export AME_DATABASE_URL=postgresql://ame:ame@127.0.0.1:54329/ame
uv sync --all-groups
uv run alembic upgrade head
uv run uvicorn automation_model_evaluation.main:app --reload
```

In another terminal:

```bash
uv run ame report CONTROL_ID VARIANT_ID
```

Run PostgreSQL integration coverage after starting Compose:

```bash
AME_DATABASE_URL=postgresql://ame:ame@127.0.0.1:54329/ame \
AME_RUN_INTEGRATION=1 \
uv run pytest
```
