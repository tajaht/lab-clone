from pathlib import Path

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from .body import RigidBody
from .joint import Joint
from .interface import Interface
from .capability import CapabilityReference
from .provenance import Provenance


class ScientificComponent(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    id: str = Field(min_length=1)

    manufacturer: str | None = None
    model: str | None = None
    component_type: str | None = None

    bodies: list[RigidBody] = Field(
        min_length=1
    )

    joints: list[Joint] = Field(
        default_factory=list
    )

    interfaces: list[Interface] = Field(
        default_factory=list
    )

    capabilities: list[CapabilityReference] = Field(
        default_factory=list
    )

    metadata: dict = Field(
        default_factory=dict
    )

    provenance: Provenance = Field(
        default_factory=Provenance
    )

    @model_validator(mode="after")
    def validate_graph(self):

        # Prevent duplicate identifiers.
        for group in (
            self.bodies,
            self.joints,
            self.interfaces,
        ):

            ids = [x.id for x in group]

            if len(ids) != len(set(ids)):

                raise ValueError(
                    "duplicate object ID"
                )

        bodies = {
            body.id for body in self.bodies
        }

        parents = {}

        # Validate joint references.
        for joint in self.joints:

            if (
                joint.parent not in bodies
                or joint.child not in bodies
            ):

                raise ValueError(
                    f"unknown body in joint {joint.id}"
                )

            if joint.child in parents:

                raise ValueError(
                    f"multiple incoming joints "
                    f"for {joint.child}"
                )

            parents[joint.child] = joint.parent

        # Detect cyclic body relationships.
        for body in bodies:

            seen = set()

            while body in parents:

                if body in seen:

                    raise ValueError(
                        "cycle in joint graph"
                    )

                seen.add(body)
                body = parents[body]

        return self

    def save(self, path):

        path = Path(path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_text(
            self.model_dump_json(indent=2),
            encoding="utf-8",
        )

        return path

    @classmethod
    def load(cls, path):

        return cls.model_validate_json(
            Path(path).read_text(
                encoding="utf-8"
            )
        )