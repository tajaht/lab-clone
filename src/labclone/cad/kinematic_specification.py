"""Reviewed kinematic specifications prior to canonical Joint creation.

A reviewed kinematic specification records intended motion axes,
coordinate-frame conventions, and travel ranges.

It does not create RigidBody or Joint objects and does not claim that
an abstracted mechanism was present in the source CAD.
"""

from __future__ import annotations

from dataclasses import (
    asdict,
    dataclass,
)

import json

from pathlib import Path
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class ReviewedKinematicAxisSpecification:
    """Reviewed motion convention for one unresolved mechanical axis."""

    axis_identifier: str

    axis_vector_component_frame: tuple[
        float,
        float,
        float,
    ]

    lower_position_limit_meters: float
    upper_position_limit_meters: float

    total_travel_meters: float

    zero_position_convention: str

    positive_direction_description: str

    direction_evidence: tuple[
        str,
        ...,
    ]

    travel_evidence: tuple[
        str,
        ...,
    ]


@dataclass(frozen=True)
class ReviewedKinematicSpecification:
    """Pre-materialization kinematic specification for a mechanism."""

    component_identifier: str

    mechanism_identifier: str

    source_mechanism_part_identifier: str

    terminal_moving_part_identifier: str

    coordinate_frame: str

    specification_status: str

    abstraction_required: bool

    abstraction_reason: str

    axis_specifications: tuple[
        ReviewedKinematicAxisSpecification,
        ...,
    ]

    evidence_references: tuple[
        str,
        ...,
    ]

    review_notes: tuple[
        str,
        ...,
    ]


def _normalized_axis_vector(
    axis_vector: tuple[
        float,
        float,
        float,
    ],
) -> np.ndarray:
    """Return and validate one finite unit axis vector."""

    numeric_axis_vector = np.asarray(
        axis_vector,
        dtype=float,
    )

    if (
        numeric_axis_vector.shape
        != (3,)
    ):
        raise ValueError(
            "Kinematic axis vectors must "
            "contain exactly three values"
        )

    if not np.all(
        np.isfinite(
            numeric_axis_vector
        )
    ):
        raise ValueError(
            "Kinematic axis vectors must "
            "contain only finite values"
        )

    axis_vector_norm = np.linalg.norm(
        numeric_axis_vector
    )

    if not np.isclose(
        axis_vector_norm,
        1.0,
        atol=1.0e-9,
    ):
        raise ValueError(
            "Kinematic axis vectors must be "
            "unit vectors"
        )

    return numeric_axis_vector


def build_reviewed_kinematic_specification(
    *,
    component_identifier: str,
    mechanism_identifier: str,
    source_mechanism_part_identifier: str,
    terminal_moving_part_identifier: str,
    coordinate_frame: str,
    axis_specifications: Sequence[
        ReviewedKinematicAxisSpecification
    ],
    abstraction_required: bool,
    abstraction_reason: str,
    evidence_references: Sequence[str],
    review_notes: Sequence[str] = (),
    require_right_handed_orthonormal_basis: bool = (
        False
    ),
) -> ReviewedKinematicSpecification:
    """Validate a reviewed specification without materializing joints."""

    if not axis_specifications:
        raise ValueError(
            "A kinematic specification must "
            "contain at least one axis"
        )

    axis_identifiers = [
        axis_specification.axis_identifier

        for axis_specification
        in axis_specifications
    ]

    if (
        len(axis_identifiers)
        != len(set(axis_identifiers))
    ):
        raise ValueError(
            "Kinematic axis identifiers "
            "must be unique"
        )

    normalized_axis_vectors = []

    for axis_specification in (
        axis_specifications
    ):
        normalized_axis_vector = (
            _normalized_axis_vector(
                axis_specification
                .axis_vector_component_frame
            )
        )

        normalized_axis_vectors.append(
            normalized_axis_vector
        )

        if (
            axis_specification
            .lower_position_limit_meters
            >=
            axis_specification
            .upper_position_limit_meters
        ):
            raise ValueError(
                "Lower position limit must be "
                "less than upper position limit "
                "for axis "
                f"{axis_specification.axis_identifier!r}"
            )

        computed_total_travel_meters = (
            axis_specification
            .upper_position_limit_meters
            -
            axis_specification
            .lower_position_limit_meters
        )

        if not np.isclose(
            computed_total_travel_meters,
            axis_specification
            .total_travel_meters,
            rtol=0.0,
            atol=1.0e-12,
        ):
            raise ValueError(
                "Position limits do not match "
                "the declared total travel for "
                f"axis "
                f"{axis_specification.axis_identifier!r}"
            )

    if require_right_handed_orthonormal_basis:
        if len(
            normalized_axis_vectors
        ) != 3:
            raise ValueError(
                "A right-handed orthonormal "
                "basis requires exactly three axes"
            )

        first_axis_vector = (
            normalized_axis_vectors[0]
        )

        second_axis_vector = (
            normalized_axis_vectors[1]
        )

        third_axis_vector = (
            normalized_axis_vectors[2]
        )

        if not np.isclose(
            np.dot(
                first_axis_vector,
                second_axis_vector,
            ),
            0.0,
            atol=1.0e-9,
        ):
            raise ValueError(
                "First and second kinematic "
                "axes are not orthogonal"
            )

        if not np.isclose(
            np.dot(
                first_axis_vector,
                third_axis_vector,
            ),
            0.0,
            atol=1.0e-9,
        ):
            raise ValueError(
                "First and third kinematic "
                "axes are not orthogonal"
            )

        if not np.isclose(
            np.dot(
                second_axis_vector,
                third_axis_vector,
            ),
            0.0,
            atol=1.0e-9,
        ):
            raise ValueError(
                "Second and third kinematic "
                "axes are not orthogonal"
            )

        right_handed_third_axis_vector = (
            np.cross(
                first_axis_vector,
                second_axis_vector,
            )
        )

        if not np.allclose(
            right_handed_third_axis_vector,
            third_axis_vector,
            atol=1.0e-9,
        ):
            raise ValueError(
                "Kinematic basis is not "
                "right-handed in the supplied "
                "axis order"
            )

    return ReviewedKinematicSpecification(
        component_identifier=(
            component_identifier
        ),

        mechanism_identifier=(
            mechanism_identifier
        ),

        source_mechanism_part_identifier=(
            source_mechanism_part_identifier
        ),

        terminal_moving_part_identifier=(
            terminal_moving_part_identifier
        ),

        coordinate_frame=coordinate_frame,

        specification_status=(
            "reviewed_not_materialized"
        ),

        abstraction_required=(
            abstraction_required
        ),

        abstraction_reason=(
            abstraction_reason
        ),

        axis_specifications=tuple(
            axis_specifications
        ),

        evidence_references=tuple(
            evidence_references
        ),

        review_notes=tuple(
            review_notes
        ),
    )


def save_reviewed_kinematic_specification(
    reviewed_kinematic_specification: (
        ReviewedKinematicSpecification
    ),
    output_file_path: str | Path,
) -> Path:
    """Persist the reviewed pre-joint specification as JSON."""

    output_file_path = Path(
        output_file_path
    )

    output_file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file_path.write_text(
        json.dumps(
            asdict(
                reviewed_kinematic_specification
            ),
            indent=2,
        ),
        encoding="utf-8",
    )

    return output_file_path

def load_reviewed_kinematic_specification(
    input_file_path: str | Path,
) -> ReviewedKinematicSpecification:
    """Load a reviewed pre-joint kinematic specification from JSON."""

    input_file_path = Path(
        input_file_path
    )

    serialized_specification = json.loads(
        input_file_path.read_text(
            encoding="utf-8"
        )
    )

    axis_specifications = tuple(
        ReviewedKinematicAxisSpecification(
            axis_identifier=(
                serialized_axis_specification[
                    "axis_identifier"
                ]
            ),

            axis_vector_component_frame=tuple(
                serialized_axis_specification[
                    "axis_vector_component_frame"
                ]
            ),

            lower_position_limit_meters=(
                serialized_axis_specification[
                    "lower_position_limit_meters"
                ]
            ),

            upper_position_limit_meters=(
                serialized_axis_specification[
                    "upper_position_limit_meters"
                ]
            ),

            total_travel_meters=(
                serialized_axis_specification[
                    "total_travel_meters"
                ]
            ),

            zero_position_convention=(
                serialized_axis_specification[
                    "zero_position_convention"
                ]
            ),

            positive_direction_description=(
                serialized_axis_specification[
                    "positive_direction_description"
                ]
            ),

            direction_evidence=tuple(
                serialized_axis_specification[
                    "direction_evidence"
                ]
            ),

            travel_evidence=tuple(
                serialized_axis_specification[
                    "travel_evidence"
                ]
            ),
        )

        for serialized_axis_specification
        in serialized_specification[
            "axis_specifications"
        ]
    )

    return ReviewedKinematicSpecification(
        component_identifier=(
            serialized_specification[
                "component_identifier"
            ]
        ),

        mechanism_identifier=(
            serialized_specification[
                "mechanism_identifier"
            ]
        ),

        source_mechanism_part_identifier=(
            serialized_specification[
                "source_mechanism_part_identifier"
            ]
        ),

        terminal_moving_part_identifier=(
            serialized_specification[
                "terminal_moving_part_identifier"
            ]
        ),

        coordinate_frame=(
            serialized_specification[
                "coordinate_frame"
            ]
        ),

        specification_status=(
            serialized_specification[
                "specification_status"
            ]
        ),

        abstraction_required=(
            serialized_specification[
                "abstraction_required"
            ]
        ),

        abstraction_reason=(
            serialized_specification[
                "abstraction_reason"
            ]
        ),

        axis_specifications=(
            axis_specifications
        ),

        evidence_references=tuple(
            serialized_specification[
                "evidence_references"
            ]
        ),

        review_notes=tuple(
            serialized_specification[
                "review_notes"
            ]
        ),
    )