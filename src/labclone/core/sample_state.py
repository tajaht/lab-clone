from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class SampleState(BaseModel):

    """Minimal generic scientific sample reference."""

    model_config = ConfigDict(
        extra="forbid"
    )

    id: str

    metadata: dict = Field(
        default_factory=dict
    )