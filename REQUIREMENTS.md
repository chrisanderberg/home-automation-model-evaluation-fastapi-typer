# Requirements

## Purpose

This file defines the current implementation contract. Hard requirements may
change only with explicit human approval. Soft requirements are preferred
defaults that should evolve as implementation teaches durable lessons.

## Hard requirements

- The MVP shall use Python, FastAPI, PostgreSQL, and a Typer reporting CLI.
- The MVP shall expose CRUD and data APIs before building an interactive web
  interface.
- The Typer CLI shall obtain report inputs through the FastAPI API rather than
  reading the canonical database directly.
- The analytics service shall not persist raw control states, raw model states,
  raw user override states, or raw sensor-event histories.
- The control system shall own similarity/acceptability evaluation; analytics
  shall receive only binary `acceptable` or `unacceptable` observations.
- `controls`, `models`, `conditions`, and `evaluation_variants` shall be
  distinct entities.
- Models, conditions, and evaluation variants shall each belong directly to a
  control.
- Conditions shall not belong to models and may overlap.
- Every aggregate observation shall reference a model, condition, and
  evaluation variant belonging to the same control.
- The database shall enforce the same-control invariant.
- Aggregate observations shall record acceptable and unacceptable durations
  plus transitions in both directions.
- The primary comparison unit shall be `(model, condition)`, within a shared
  control and evaluation variant.
- Reports shall distinguish raw aggregate measures from derived performance
  measures and rankings.
- Reports shall rank eligible model-condition combinations by default using the
  acceptable state's stationary probability in the inferred two-state CTMC.
- A later server-rendered interface shall use Jinja; a Vite SPA is out of
  scope for this project.

## Soft requirements

- Prefer `acceptable` and `unacceptable` as internal data names; use
  aligned/misaligned only where it makes presentation clearer.
- Prefer aggregate delta-ingestion requests that are safe to retry through an
  explicit idempotency mechanism.
- Prefer composite foreign keys over application-only checks for the
  same-control invariant.
- Prefer reports to explain ranking inputs instead of presenting a bare score.
- Prefer explicit composite conditions only when their interaction is useful;
  do not generate every possible condition combination.
- Prefer parameterized report definitions while the performance formula is
  still being refined.
- Keep model-selection strategies, such as multi-armed bandits, outside the
  initial ingestion and aggregation scope.
- Keep session-rule analytics distinct from binary control-alignment analytics
  until common infrastructure is proven useful.
- Use Alembic migrations for PostgreSQL schema changes.
- Test API contracts and database invariants directly.

## Open questions

- How should reports define and communicate a materially stable ranking across
  evaluation variants?
- Will duration and transition data be submitted in one atomic observation
  request, separate requests, or both?
- What idempotency-key format and retention period should aggregate ingestion
  use?
- Which report output formats are required first: terminal tables, CSV, JSON,
  or charts?
- What configuration metadata beyond IDs and names should be stored for models,
  conditions, and evaluation variants?

## Maintenance rules

- Add or change hard requirements only with explicit human approval.
- Record reusable implementation guidance here rather than in transient task
  notes.
- Remove superseded guidance rather than preserving contradictory history.
