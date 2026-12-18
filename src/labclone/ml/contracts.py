"""Shared laptop/Jetson data contracts.

This module must remain independent of CadQuery, MuJoCo,
PyTorch, and instrument-specific scientific capabilities.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import numpy as np

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class MLInputManifest(BaseModel):
    """Manifest describing one exported ML geometry package."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    format_version: Literal["1.0"] = "1.0"

    component_id: str

    part_ids: list[str]

    points_file: str = "points.npz"
    points_array_key: str = "points"

    transforms_file: str = "transforms.npy"

    adjacency_file: str | None = (
        "adjacency.npy"
    )

    point_count_per_part: int = Field(
        gt=0
    )

    coordinate_frame: Literal[
        "part_local"
    ] = "part_local"

    transform_convention: Literal[
        "part_local_to_component"
    ] = "part_local_to_component"

    units: Literal["m"] = "m"

    adjacency_semantics: Literal[
        "component_space_aabb_proximity"
    ] = "component_space_aabb_proximity"

    adjacency_threshold_m: float = Field(
        ge=0
    )

    sampling_seed: int


class MLInputPackage:
    """Loaded numeric representation of an ML input package."""

    def __init__(
        self,
        *,
        root_directory: Path,
        manifest: MLInputManifest,
        points: np.ndarray,
        transforms: np.ndarray,
        adjacency: np.ndarray | None,
    ) -> None:
        self.root_directory = Path(
            root_directory
        )

        self.manifest = manifest
        self.points = points
        self.transforms = transforms
        self.adjacency = adjacency

        self.validate()

    def validate(self) -> None:
        """Validate array shapes against the manifest."""

        number_of_parts = len(
            self.manifest.part_ids
        )

        expected_points_shape = (
            number_of_parts,
            self.manifest.point_count_per_part,
            3,
        )

        if self.points.shape != (
            expected_points_shape
        ):
            raise ValueError(
                "points shape mismatch: "
                f"expected {expected_points_shape}, "
                f"received {self.points.shape}"
            )

        expected_transform_shape = (
            number_of_parts,
            4,
            4,
        )

        if self.transforms.shape != (
            expected_transform_shape
        ):
            raise ValueError(
                "transform shape mismatch: "
                f"expected "
                f"{expected_transform_shape}, "
                f"received "
                f"{self.transforms.shape}"
            )

        if self.adjacency is not None:

            expected_adjacency_shape = (
                number_of_parts,
                number_of_parts,
            )

            if self.adjacency.shape != (
                expected_adjacency_shape
            ):
                raise ValueError(
                    "adjacency shape mismatch: "
                    f"expected "
                    f"{expected_adjacency_shape}, "
                    f"received "
                    f"{self.adjacency.shape}"
                )

            if not np.array_equal(
                self.adjacency,
                self.adjacency.T,
            ):
                raise ValueError(
                    "adjacency matrix must be "
                    "symmetric"
                )

            if np.any(
                np.diag(self.adjacency)
            ):
                raise ValueError(
                    "adjacency matrix diagonal "
                    "must be zero"
                )

    @classmethod
    def load(
        cls,
        package_directory: str | Path,
    ) -> "MLInputPackage":
        """Load an MLInputPackage from disk."""

        package_directory = Path(
            package_directory
        )

        manifest = (
            MLInputManifest.model_validate_json(
                (
                    package_directory
                    / "manifest.json"
                ).read_text(
                    encoding="utf-8"
                )
            )
        )

        with np.load(
            package_directory
            / manifest.points_file
        ) as point_archive:

            points = np.asarray(
                point_archive[
                    manifest.points_array_key
                ],
                dtype=np.float32,
            )

        transforms = np.asarray(
            np.load(
                package_directory
                / manifest.transforms_file
            ),
            dtype=np.float32,
        )

        adjacency = None

        if manifest.adjacency_file is not None:

            adjacency = np.asarray(
                np.load(
                    package_directory
                    / manifest.adjacency_file
                ),
                dtype=np.uint8,
            )

        return cls(
            root_directory=package_directory,
            manifest=manifest,
            points=points,
            transforms=transforms,
            adjacency=adjacency,
        )


class ArticulationPrediction(BaseModel):
    """Simulator-independent mechanical prediction."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    parent_part: str
    child_part: str

    joint_type: Literal[
        "fixed",
        "prismatic",
        "revolute",
    ]

    axis: (
        tuple[float, float, float]
        | None
    ) = None

    axis_coordinate_frame: (
        Literal["component"] | None
    ) = None

    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )

    model_name: str
    checkpoint: str

    @model_validator(mode="after")
    def validate_prediction(
        self,
    ) -> "ArticulationPrediction":

        if (
            self.parent_part
            == self.child_part
        ):
            raise ValueError(
                "articulation prediction cannot "
                "connect a part to itself"
            )

        if self.axis is None:

            if (
                self.axis_coordinate_frame
                is not None
            ):
                raise ValueError(
                    "axis_coordinate_frame must "
                    "be null when axis is null"
                )

            return self

        if self.joint_type == "fixed":

            raise ValueError(
                "fixed joints must not provide "
                "an articulation axis"
            )

        axis_norm = float(
            np.linalg.norm(self.axis)
        )

        if not np.isclose(
            axis_norm,
            1.0,
            atol=1e-6,
            rtol=0.0,
        ):
            raise ValueError(
                "predicted articulation axis "
                "must have unit norm"
            )

        if (
            self.axis_coordinate_frame
            != "component"
        ):
            raise ValueError(
                "predicted axes must be "
                "expressed in the component frame"
            )

        return self


class ArticulationPredictionSet(BaseModel):
    """Predictions returned for one component."""

    model_config = ConfigDict(
        extra="forbid"
    )

    component_id: str

    predictions: list[
        ArticulationPrediction
    ]

    def save(
        self,
        prediction_file_path: str | Path,
    ) -> Path:

        prediction_file_path = Path(
            prediction_file_path
        )

        prediction_file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        prediction_file_path.write_text(
            self.model_dump_json(indent=2),
            encoding="utf-8",
        )

        return prediction_file_path

    @classmethod
    def load(
        cls,
        prediction_file_path: str | Path,
    ) -> "ArticulationPredictionSet":

        return cls.model_validate_json(
            Path(
                prediction_file_path
            ).read_text(
                encoding="utf-8"
            )
        )