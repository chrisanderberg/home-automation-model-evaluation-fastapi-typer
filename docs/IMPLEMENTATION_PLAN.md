# Implementation Plan

## Purpose

This plan prepares the first build of Automation Model Evaluation. Each
milestone produces a testable boundary before later analysis or presentation is
added. Do not implement future milestones without an explicit request.

## Guiding decisions

- The control system evaluates raw state similarity; analytics receives only
  binary results.
- Conditions are overlapping, independently applicable labels.
- Models, conditions, and evaluation variants are siblings under a control.
- The important comparison is an observed `(model, condition)` combination
  under one control and evaluation variant.
- The API is the integration boundary for control systems, the reporting CLI,
  and future web pages.

## Milestone 0: Repository bootstrap

### Goal

Create a locally runnable Python project with FastAPI, PostgreSQL integration,
Alembic, pytest, and a Typer command skeleton.

### Deliverables

- `pyproject.toml` and a locked dependency workflow
- application package and FastAPI health endpoint
- configuration validation for database connection settings
- Alembic configured for PostgreSQL migrations
- pytest and basic quality commands
- Typer command entry point

### Acceptance criteria

- A developer can install dependencies and run tests with documented commands.
- The API health check runs against configured local infrastructure.
- The CLI help command runs.

## Milestone 1: Control-scoped configuration CRUD

### Goal

Store controls, models, conditions, and evaluation variants as independent
entities with simple CRUD APIs.

### Deliverables

- PostgreSQL schema and Alembic migration for four configuration tables
- create, read, update, and delete endpoints
- validation of identifiers, names, and ownership references
- API tests for normal and invalid requests

### Acceptance criteria

- A control can own multiple models, conditions, and variants.
- A condition can exist without an associated model.
- No endpoint implies a model owns or enumerates its conditions.

## Milestone 2: Aggregate schema and same-control integrity

### Goal

Create the aggregate table and make invalid cross-control combinations
impossible to persist.

### Deliverables

- aggregate schema for acceptable/unacceptable durations and directional
  transition counts
- primary key across control, model, condition, and evaluation variant
- composite-key or equally strong database constraints tying every referenced
  dimension to the aggregate row's control
- migration and database-level invariant tests

### Acceptance criteria

- Valid sibling dimensions from one control can form an aggregate row.
- A model, condition, or evaluation variant from another control is rejected at
  the database boundary.
- Absence of an aggregate row remains valid for any otherwise valid
  combination.

## Milestone 3: Aggregate-ingestion API

### Goal

Allow control systems to submit privacy-preserving binary aggregate updates.

### Deliverables

- strict request schemas for duration and transition updates
- atomic aggregate updates
- positive-duration and nonnegative-count validation
- retry/idempotency design and tests
- clear error responses for unknown IDs and invalid ownership combinations

### Acceptance criteria

- Clients can add acceptable or unacceptable duration to a valid combination.
- Clients can add either directional transition count.
- Raw control/model states cannot appear in accepted payloads.
- Retrying an identified request does not double-count data.

## Milestone 4: Aggregate read and export API

### Goal

Provide a read-only, queryable API surface for reports.

### Deliverables

- query endpoints for configuration and aggregate observations
- filters for control, model, condition, and evaluation variant
- stable pagination and ordering rules where collections require them
- export-friendly response or CSV endpoint
- API contract tests

### Acceptance criteria

- A caller can retrieve all observed combinations for a control and variant.
- Overlapping conditions remain separate rows and are never treated as a time
  partition.
- The response makes zero-data combinations distinguishable from omitted or
  unknown configuration.

## Milestone 5: Typer aggregate report

### Goal

Build the first human-readable reporting workflow using only the HTTP API.

### Deliverables

- configured API client with clear network and validation errors
- terminal table for raw acceptable/unacceptable durations and transitions
- filters matching the aggregate read API
- optional machine-readable export when selected during implementation
- CLI tests using an HTTP test double

### Acceptance criteria

- The CLI does not import database or storage code.
- A report can display every observed model-condition combination for one
  control and evaluation variant.

## Milestone 6: Derived performance and ranking

### Goal

Introduce a transparent first ranking definition for model-condition
combinations.

### Deliverables

- explicit, documented ranking definition selected with human approval
- derived-measure calculations and edge-case policy for sparse or zero data
- deterministic sorting and tie behavior
- report output showing evidence and rank together
- unit and CLI contract tests

### Acceptance criteria

- Rankings are scoped to a control and evaluation variant.
- Rankings compare `(model, condition)` rows, never models globally.
- Reports identify the formula/version used to create the ranking.

## Milestone 7: Evaluation-variant stability report

### Goal

Compare rankings across variants and make sensitivity visible.

### Deliverables

- cross-variant comparison for one control
- explicit treatment of combinations absent from a variant's observed data
- rank-change and stability presentation
- documented definition of material rank change, selected with human approval
- fixture-driven tests

### Acceptance criteria

- A report can show stable and unstable model-condition comparisons.
- It does not imply that absolute acceptable duration is directly comparable
  across variants without qualification.

## Milestone 8: Operational hardening

### Goal

Make the MVP dependable for local use and future integration.

### Deliverables

- Docker Compose or documented local PostgreSQL workflow
- migration, backup, and restore guidance
- structured logs and health/readiness endpoints
- validation of API documentation and error contracts
- end-to-end tests spanning API ingestion and Typer reporting

## Deferred: Server-rendered web interface

After the API and CLI workflow is useful, add FastAPI/Jinja pages for
configuration and report viewing. Use modern CSS transitions where they improve
feedback and consider htmx only for interactions that genuinely benefit from
partial updates. These pages must consume or share the same application
contracts as the API; they are not a reason to introduce a separate frontend
stack.

## Deferred: Session-rule analytics

Session-rule analytics may later compare durations between repeated trigger
events, such as competing light timeout models. It is intentionally outside
the first binary-alignment MVP and requires its own specification before
implementation.

