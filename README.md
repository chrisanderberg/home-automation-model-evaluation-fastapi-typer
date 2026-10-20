# Automation Model Evaluation

An in-progress FastAPI, PostgreSQL, and Typer project for privacy-preserving
evaluation of home-automation behavior.

The service receives binary acceptable/unacceptable aggregate observations from
control systems. It compares model-condition combinations under configurable
evaluation variants without storing raw device or sensor histories.

## Current status

The project is in planning and bootstrap preparation. Application code has not
yet been created.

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

