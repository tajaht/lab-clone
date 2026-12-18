from typing import Protocol, Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class CapabilityReference(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    name: str

    metadata: dict = Field(
        default_factory=dict
    )


class Capability(Protocol):

    name: str

    def configure(
        self,
        **kwargs: Any,
    ) -> Any:
        ...

    def execute(
        self,
        experiment: Any,
    ) -> Any:
        ...

    def measurement(self) -> Any:
        ...