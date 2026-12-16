"""Canonical LabClone coordinate transformations.

Translations use SI meters.
Quaternions use wxyz ordering.

T_A^B maps coordinates in frame B into frame A.
"""

from __future__ import annotations

import numpy as np

from pydantic import BaseModel, ConfigDict, field_validator


Vec3 = tuple[float, float, float]
Quat = tuple[float, float, float, float]


def qmul(a, b):
    """Multiply two quaternions in wxyz ordering."""

    w, x, y, z = a
    s, i, j, k = b

    return (
        w*s - x*i - y*j - z*k,
        w*i + x*s + y*k - z*j,
        w*j - x*k + y*s + z*i,
        w*k + x*j - y*i + z*s,
    )


class Transform(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        allow_inf_nan=False,
    )

    translation: Vec3 = (0.0, 0.0, 0.0)
    quaternion: Quat = (1.0, 0.0, 0.0, 0.0)

    @field_validator("quaternion")
    @classmethod
    def unit_quaternion(cls, q):

        norm = np.linalg.norm(q)

        if not np.isclose(
            norm,
            1.0,
            atol=1e-6,
            rtol=0,
        ):
            raise ValueError(
                "quaternion must have unit norm"
            )

        return tuple(float(v / norm) for v in q)

    def rotate(self, v):

        w, x, y, z = self.quaternion

        u = np.array([x, y, z])
        v = np.asarray(v, dtype=float)

        return (
            v
            + 2 * w * np.cross(u, v)
            + 2 * np.cross(u, np.cross(u, v))
        )

    def apply(self, points):

        return (
            self.rotate(points)
            + np.array(self.translation)
        )

    def compose(self, other: Transform) -> Transform:

        return Transform(
            translation=tuple(
                self.apply(other.translation)
            ),
            quaternion=qmul(
                self.quaternion,
                other.quaternion,
            ),
        )

    def inverse(self) -> Transform:

        w, x, y, z = self.quaternion

        rot = Transform(
            quaternion=(w, -x, -y, -z)
        )

        return Transform(
            translation=tuple(
                rot.rotate(
                    -np.array(self.translation)
                )
            ),
            quaternion=rot.quaternion,
        )

    def matrix(self):

        m = np.eye(4)

        m[:3, :3] = self.rotate(np.eye(3)).T
        m[:3, 3] = self.translation

        return m