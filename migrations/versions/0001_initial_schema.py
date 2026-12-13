"""Create the canonical evaluation schema."""

from alembic import op

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create configuration siblings, aggregate evidence, and retry tracking."""
    op.execute("""
    -- A control owns three independent dimensions used to identify report rows.
    CREATE TABLE controls (control_id TEXT PRIMARY KEY, name TEXT NOT NULL);
    CREATE TABLE models (control_id TEXT NOT NULL REFERENCES controls(control_id) ON DELETE CASCADE, model_id TEXT NOT NULL, name TEXT NOT NULL, PRIMARY KEY (control_id, model_id));
    CREATE TABLE conditions (control_id TEXT NOT NULL REFERENCES controls(control_id) ON DELETE CASCADE, condition_id TEXT NOT NULL, name TEXT NOT NULL, PRIMARY KEY (control_id, condition_id));
    CREATE TABLE evaluation_variants (control_id TEXT NOT NULL REFERENCES controls(control_id) ON DELETE CASCADE, evaluation_variant_id TEXT NOT NULL, name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', PRIMARY KEY (control_id, evaluation_variant_id));
    -- Composite foreign keys make cross-control aggregate combinations impossible.
    CREATE TABLE aggregates (
      control_id TEXT NOT NULL, model_id TEXT NOT NULL, condition_id TEXT NOT NULL, evaluation_variant_id TEXT NOT NULL,
      acceptable_duration_ms BIGINT NOT NULL DEFAULT 0 CHECK (acceptable_duration_ms >= 0),
      unacceptable_duration_ms BIGINT NOT NULL DEFAULT 0 CHECK (unacceptable_duration_ms >= 0),
      acceptable_to_unacceptable_transition_count BIGINT NOT NULL DEFAULT 0 CHECK (acceptable_to_unacceptable_transition_count >= 0),
      unacceptable_to_acceptable_transition_count BIGINT NOT NULL DEFAULT 0 CHECK (unacceptable_to_acceptable_transition_count >= 0),
      PRIMARY KEY (control_id, model_id, condition_id, evaluation_variant_id),
      FOREIGN KEY (control_id, model_id) REFERENCES models(control_id, model_id) ON DELETE CASCADE,
      FOREIGN KEY (control_id, condition_id) REFERENCES conditions(control_id, condition_id) ON DELETE CASCADE,
      FOREIGN KEY (control_id, evaluation_variant_id) REFERENCES evaluation_variants(control_id, evaluation_variant_id) ON DELETE CASCADE
    );
    -- Request fingerprints make aggregate delta ingestion safe to retry.
    CREATE TABLE ingestion_requests (request_id TEXT PRIMARY KEY, payload_fingerprint TEXT NOT NULL);
    """)


def downgrade() -> None:
    """Remove the evaluation schema in reverse dependency order."""
    op.execute("DROP TABLE ingestion_requests; DROP TABLE aggregates; DROP TABLE evaluation_variants; DROP TABLE conditions; DROP TABLE models; DROP TABLE controls;")
