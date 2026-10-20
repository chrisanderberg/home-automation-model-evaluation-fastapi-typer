# Major Decisions

## One-shot implementation decisions

### Aggregate delta API

The control system posts nonnegative deltas for binary durations and directional
transition counts. A required `Idempotency-Key` makes identical retries a
no-op; reusing a key for a different payload is a conflict.

### First ranking definition

The MVP ranks observed model-condition combinations by acceptable-time
fraction: `acceptable_duration / (acceptable_duration + unacceptable_duration)`.
Transition counts remain evidence but do not alter this first ranking formula.
Rows with zero observed duration are unranked.

### Variant stability convention

The report compares only model-condition combinations observed under both
variants. A change of two or more ranking positions is considered material in
this one-shot prototype.

### Cross-control integrity

The aggregate table uses composite foreign keys back to control-owned models,
conditions, and variants. PostgreSQL therefore rejects cross-control rows even
if application validation is bypassed.
