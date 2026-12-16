from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class ExperimentConfig(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    component_id: str

    capability: str

    sample_id: str

    parameters: dict = Field(
        default_factory=dict
    )