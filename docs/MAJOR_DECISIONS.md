# Major Decisions

## One-shot implementation decisions

### Aggregate delta API

The control system posts nonnegative deltas for binary durations and directional
transition counts. A required `Idempotency-Key` makes identical retries a
no-op; reusing a key for a different payload is a conflict.

### Default ranking definition

The MVP ranks observed model-condition combinations by the stationary
probability of the acceptable state in a two-state CTMC. The directional rates
are transition count divided by the duration of the state being left, and the
acceptable stationary probability is `rate(unacceptable -> acceptable) / (rate
(acceptable -> unacceptable) + rate(unacceptable -> acceptable))`.

Acceptable-time fraction remains visible as occupancy evidence, but it is not
the default ranking metric. Rows without duration in both states or without any
observed directional rate are unranked rather than silently falling back to
occupancy.

### Variant stability convention

The report compares only model-condition combinations observed under both
variants. A change of two or more ranking positions is considered material in
this one-shot prototype.

### Cross-control integrity

The aggregate table uses composite foreign keys back to control-owned models,
conditions, and variants. PostgreSQL therefore rejects cross-control rows even
if application validation is bypassed.
