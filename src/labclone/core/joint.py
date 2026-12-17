from typing import Literal

import numpy as np

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from .transforms import Vec3


class Joint(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    id: str = Field(min_length=1)

    parent: str
    child: str

    joint_type: Literal[
        "fixed",
        "prismatic",
        "revolute",
    ]

    axis: Vec3

    lower_limit: float | None = None
    upper_limit: float | None = None

    source: Literal[
        "vendor",
        "manual",
        "ml",
    ]

    confidence: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )

    @model_validator(mode="after")
    def check_joint(self):

        if self.parent == self.child:

            raise ValueError(
                "joint cannot connect a body to itself"
            )

        if self.joint_type != "fixed":

            if not np.isclose(
                np.linalg.norm(self.axis),
                1,
                atol=1e-6,
                rtol=0,
            ):

                raise ValueError(
                    "moving joint axis must have unit norm"
                )

        if (
            (self.lower_limit is None)
            !=
            (self.upper_limit is None)
        ):

            raise ValueError(
                "specify both limits or neither"
            )

        if (
            self.lower_limit is not None
            and self.lower_limit >= self.upper_limit
        ):

            raise ValueError(
                "lower_limit must be less than upper_limit"
            )

        return self