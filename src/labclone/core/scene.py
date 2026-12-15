from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from .transforms import Transform


class ComponentInstance(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    id: str

    component_id: str

    transform: Transform = Field(
        default_factory=Transform
    )


class Connection(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    instance_a: str
    interface_a: str

    instance_b: str
    interface_b: str


class Workspace(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    frame: str = "world"
    units: str = "m"


class LabScene(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    id: str

    components: list[ComponentInstance] = Field(
        default_factory=list
    )

    connections: list[Connection] = Field(
        default_factory=list
    )

    workspace: Workspace = Field(
        default_factory=Workspace
    )

    @model_validator(mode="after")
    def references(self):

        ids = {
            component.id
            for component in self.components
        }

        if len(ids) != len(self.components):

            raise ValueError(
                "duplicate instance ID"
            )

        for connection in self.connections:

            if (
                connection.instance_a not in ids
                or connection.instance_b not in ids
            ):

                raise ValueError(
                    "connection references missing instance"
                )

        return self