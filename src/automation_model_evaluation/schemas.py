"""HTTP request schemas."""

from pydantic import BaseModel, Field, model_validator


class NamedResource(BaseModel):
    name: str = Field(min_length=1, max_length=200)


class VariantResource(NamedResource):
    description: str = Field(default="", max_length=2000)


class AggregateDelta(BaseModel):
    acceptable_duration_ms: int = Field(default=0, ge=0)
    unacceptable_duration_ms: int = Field(default=0, ge=0)
    acceptable_to_unacceptable_transition_count: int = Field(default=0, ge=0)
    unacceptable_to_acceptable_transition_count: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def has_change(self) -> "AggregateDelta":
        if not any(self.model_dump().values()):
            raise ValueError("at least one aggregate value must be positive")
        return self
