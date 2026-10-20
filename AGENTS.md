# AGENTS.md

## Purpose

- Read `PROJECT.md` for the project's intent and domain boundary.
- Read `REQUIREMENTS.md` for binding requirements and implementation guidance.
- Read `docs/IMPLEMENTATION_PLAN.md` for milestone order.

## Source of truth

- `PROJECT.md` describes stable project intent.
- `REQUIREMENTS.md` is the implementation contract.
- `docs/IMPLEMENTATION_PLAN.md` is the execution sequence.
- When the files conflict, `REQUIREMENTS.md` wins for behavior and technical
  constraints.

## Requirement handling

- Hard requirements are binding and require explicit human approval to change.
- Soft requirements are defaults; update them when implementation reveals
  reusable guidance.
- Do not silently introduce domain semantics that belong to a control system.
- Before completing a behavior change, decide whether its durable rationale or
  invariant belongs in `REQUIREMENTS.md`.

## Implementation rules

- Keep the analytics boundary narrow: it receives binary
  acceptable/unacceptable aggregate information, never raw control or model
  states.
- Preserve the same-control invariant for every aggregate row.
- Treat models, conditions, and evaluation variants as independent dimensions
  owned by a control.
- Do not assume conditions are mutually exclusive.
- Keep the API as the contract between ingestion, the Typer CLI, and any future
  server-rendered pages.
- Implement one milestone at a time and do not build future UI features early.

## Definition of done

- Relevant tests pass.
- Public API behavior has contract tests.
- Database invariants have direct tests.
- `REQUIREMENTS.md` has been reviewed for reusable guidance.

