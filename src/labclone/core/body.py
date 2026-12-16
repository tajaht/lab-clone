from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from .transforms import Transform


class RigidBody(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    id: str = Field(min_length=1)

    visual_mesh: str | None = None
    collision_mesh: str | None = None

    # Provisional convention:
    # Rest pose relative to the component frame.
    local_transform: Transform = Field(
        default_factory=Transform
    )

    mass: float | None = Field(
        default=None,
        gt=0,
    )

    inertia: list[float] | None = None

    @model_validator(mode="after")
    def valid_inertia(self):

        if self.inertia is not None:

            if len(self.inertia) not in (3, 6):

                raise ValueError(
                    "inertia must have 3 or 6 entries"
                )

        return self