# Automation Model Evaluation

## Overview

Automation Model Evaluation is a privacy-preserving analytics service for
comparing how well home-automation models perform in observed conditions. It
does not store raw device states, model states, or sensor histories. Instead,
the control system determines whether a model's current state is sufficiently
similar to the control's current state and sends only binary aggregate
observations to this service.

The project evaluates model-condition combinations, not models in isolation.
Its core output is a relative ranking of observed combinations and an account
of whether that ranking remains stable under reasonable evaluation variants.

## Goals

- Store and report privacy-preserving acceptable/unacceptable durations and
  transitions.
- Compare observed `(model, condition)` combinations for a control.
- Support overlapping conditions such as `cold` and `night`.
- Support multiple evaluation variants, such as different similarity
  thresholds, without embedding their semantics in analytics.
- Provide a small FastAPI data API and a Typer reporting CLI for the MVP.
- Leave a clean path to a server-rendered Jinja interface later.

## Non-goals

- Defining raw control-state formats or model-state formats.
- Computing state similarity or acceptability inside analytics.
- Recording options, option sets, user override states, or raw event streams.
- Starting with a dashboard, SPA, or interactive web UI.
- Declaring one absolute performance metric to be the definitive model score.

## Domain model

- A **control** owns independent **models**, **conditions**, and **evaluation
  variants**.
- A **condition** is an overlapping context label, not a mutually exclusive
  bucket and not a child of a model.
- An **evaluation variant** is a control-system-defined measurement choice that
  determines whether the model and control are acceptably similar.
- An aggregate observation is scoped to one
  `(control, model, condition, evaluation variant)` combination and records
  binary acceptable/unacceptable durations and transitions.
- The control system supplies the binary classification; analytics stores,
  analyzes, and compares it.

## Architecture

- **FastAPI + PostgreSQL:** canonical configuration, aggregate storage, and
  HTTP data API.
- **Typer CLI:** fetches data through the API and renders reports, comparisons,
  and ranking-stability analysis.
- **Later:** FastAPI/Jinja pages with modern CSS and optional htmx
  interactions, using the same API contract.

## Success criteria

An external control system can register its dimensions, submit binary aggregate
data for applicable combinations, and receive a report that ranks observed
model-condition combinations under an evaluation variant. A report can also
show whether those rankings change materially across variants.

