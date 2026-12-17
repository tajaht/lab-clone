from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
)

from .transforms import Transform


class Interface(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    id: str

    interface_type: str

    frame: Transform

    compatible_with: list[str] = Field(
        default_factory=list
    )