"""Define the limited data the analytics boundary accepts over HTTP."""

from pydantic import BaseModel, Field, model_validator


class NamedResource(BaseModel):
    """Human-readable metadata shared by controls, models, and conditions."""

    name: str = Field(min_length=1, max_length=200)


class VariantResource(NamedResource):
    """Metadata for a control-system-defined acceptability measurement choice."""

    description: str = Field(default="", max_length=2000)


class AggregateDelta(BaseModel):
    """Binary aggregate evidence supplied without exposing any raw state history."""

    acceptable_duration_ms: int = Field(default=0, ge=0)
    unacceptable_duration_ms: int = Field(default=0, ge=0)
    acceptable_to_unacceptable_transition_count: int = Field(default=0, ge=0)
    unacceptable_to_acceptable_transition_count: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def has_change(self) -> "AggregateDelta":
        """Reject no-op requests so every accepted ingestion changes evidence."""
        if not any(self.model_dump().values()):
            raise ValueError("at least one aggregate value must be positive")
        return self
