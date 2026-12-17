"""Derive and save the reviewed EDU-AFM scan kinematic specification.

This script derives the intended MAX311D fine-piezo XYZ basis from
the already-reviewed EDU-AFM geometry and manual evidence.

It does not create Joint or RigidBody objects.
"""

from __future__ import annotations

import json

from pathlib import Path

import numpy as np

from labclone.cad import (
    ReviewedKinematicAxisSpecification,
    build_reviewed_kinematic_specification,
    save_reviewed_kinematic_specification,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)

BREADBOARD_PART_IDENTIFIER = (
    "part_0032"
)

MAX311D_PART_IDENTIFIER = (
    "part_0034"
)

HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER = (
    "part_0036"
)

CANTILEVER_PART_IDENTIFIER = (
    "part_0043"
)

PIEZO_TOTAL_TRAVEL_METERS = (
    20.0e-6
)

CENTERED_PIEZO_HALF_TRAVEL_METERS = (
    PIEZO_TOTAL_TRAVEL_METERS
    / 2.0
)


def _find_part_review_record(
    mechanical_review_report: dict,
    *,
    part_identifier: str,
) -> dict:
    """Return one CAD mechanical-review record by identifier."""

    for part_review_record in (
        mechanical_review_report["parts"]
    ):
        if (
            part_review_record[
                "part_identifier"
            ]
            == part_identifier
        ):
            return part_review_record

    raise RuntimeError(
        "Mechanical review does not contain "
        f"required part {part_identifier!r}"
    )


def _component_dimensions_meters(
    part_review_record: dict,
) -> np.ndarray:
    """Return component-frame AABB dimensions for one CAD part."""

    component_bounds_minimum_meters = (
        np.asarray(
            part_review_record[
                "component_bounds_minimum_meters"
            ],
            dtype=float,
        )
    )

    component_bounds_maximum_meters = (
        np.asarray(
            part_review_record[
                "component_bounds_maximum_meters"
            ],
            dtype=float,
        )
    )

    return (
        component_bounds_maximum_meters
        - component_bounds_minimum_meters
    )


def _unit_component_axis(
    *,
    component_axis_index: int,
    direction_sign: float,
) -> np.ndarray:
    """Construct one signed component-frame Cartesian unit vector."""

    component_axis_vector = np.zeros(
        3,
        dtype=float,
    )

    component_axis_vector[
        component_axis_index
    ] = direction_sign

    return component_axis_vector


def _as_float_tuple(
    numeric_vector: np.ndarray,
) -> tuple[
    float,
    float,
    float,
]:
    return tuple(
        float(coordinate_value)
        for coordinate_value
        in numeric_vector
    )


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    mechanical_review_file_path = (
        component_artifact_directory
        / "mechanical_interpretation"
        / "mechanical_review.json"
    )

    mechanical_grouping_file_path = (
        component_artifact_directory
        / "mechanical_interpretation"
        / "mechanical_groups.json"
    )

    reviewed_kinematic_specification_file_path = (
        component_artifact_directory
        / "mechanical_interpretation"
        / "reviewed_kinematic_specification.json"
    )

    mechanical_review_report = json.loads(
        mechanical_review_file_path.read_text(
            encoding="utf-8"
        )
    )

    mechanical_grouping_report = json.loads(
        mechanical_grouping_file_path.read_text(
            encoding="utf-8"
        )
    )

    if (
        mechanical_review_report[
            "component_identifier"
        ]
        != EDU_AFM_COMPONENT_IDENTIFIER
    ):
        raise RuntimeError(
            "Mechanical review belongs to the "
            "wrong component"
        )

    if (
        mechanical_grouping_report[
            "component_identifier"
        ]
        != EDU_AFM_COMPONENT_IDENTIFIER
    ):
        raise RuntimeError(
            "Mechanical grouping belongs to the "
            "wrong component"
        )

    breadboard_review_record = (
        _find_part_review_record(
            mechanical_review_report,

            part_identifier=(
                BREADBOARD_PART_IDENTIFIER
            ),
        )
    )

    sample_support_review_record = (
        _find_part_review_record(
            mechanical_review_report,

            part_identifier=(
                HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER
            ),
        )
    )

    cantilever_review_record = (
        _find_part_review_record(
            mechanical_review_report,

            part_identifier=(
                CANTILEVER_PART_IDENTIFIER
            ),
        )
    )

    breadboard_component_dimensions_meters = (
        _component_dimensions_meters(
            breadboard_review_record
        )
    )

    sample_support_component_dimensions_meters = (
        _component_dimensions_meters(
            sample_support_review_record
        )
    )

    cantilever_component_dimensions_meters = (
        _component_dimensions_meters(
            cantilever_review_record
        )
    )

    breadboard_normal_component_axis_index = int(
        np.argmin(
            breadboard_component_dimensions_meters
        )
    )

    sample_support_normal_component_axis_index = int(
        np.argmin(
            sample_support_component_dimensions_meters
        )
    )

    cantilever_long_component_axis_index = int(
        np.argmax(
            cantilever_component_dimensions_meters
        )
    )

    if (
        breadboard_normal_component_axis_index
        != 1
    ):
        raise RuntimeError(
            "Expected EDU-AFM breadboard normal "
            "to align with component Y"
        )

    if (
        sample_support_normal_component_axis_index
        != 1
    ):
        raise RuntimeError(
            "Expected HWM003 sample-support "
            "normal to align with component Y"
        )

    if (
        cantilever_long_component_axis_index
        != 0
    ):
        raise RuntimeError(
            "Expected cantilever long direction "
            "to align primarily with component X"
        )

    breadboard_upper_component_y_meters = (
        breadboard_review_record[
            "component_bounds_maximum_meters"
        ][1]
    )

    sample_support_centroid_component_y_meters = (
        sample_support_review_record[
            "component_centroid_meters"
        ][1]
    )

    if (
        sample_support_centroid_component_y_meters
        <=
        breadboard_upper_component_y_meters
    ):
        raise RuntimeError(
            "Component +Y does not point from "
            "the breadboard toward the sample "
            "support as expected"
        )

    # Stage +Z is defined as positive sample-height motion:
    # away from the breadboard and toward the probe.
    stage_z_axis_component_frame = (
        _unit_component_axis(
            component_axis_index=1,
            direction_sign=1.0,
        )
    )

    # For sign selection, use +component-X as the reviewed
    # positive reference along the cantilever's long axis.
    cantilever_reference_axis_component_frame = (
        _unit_component_axis(
            component_axis_index=0,
            direction_sign=1.0,
        )
    )

    # The EDU-AFM manual defines stage Y as the fast scan
    # direction perpendicular to the cantilever axis.
    #
    # cross(+stage_Z, +cantilever_reference)
    # gives -component_Z. This fixes the otherwise arbitrary
    # sign using a right-handed LabClone stage convention.
    stage_y_axis_component_frame = np.cross(
        stage_z_axis_component_frame,
        cantilever_reference_axis_component_frame,
    )

    stage_y_axis_component_frame /= (
        np.linalg.norm(
            stage_y_axis_component_frame
        )
    )

    # Close the right-handed basis:
    # stage_X × stage_Y = stage_Z.
    stage_x_axis_component_frame = np.cross(
        stage_y_axis_component_frame,
        stage_z_axis_component_frame,
    )

    stage_x_axis_component_frame /= (
        np.linalg.norm(
            stage_x_axis_component_frame
        )
    )

    reviewed_kinematic_specification = (
        build_reviewed_kinematic_specification(
            component_identifier=(
                EDU_AFM_COMPONENT_IDENTIFIER
            ),

            mechanism_identifier=(
                "max311d_internal_piezo_xyz"
            ),

            source_mechanism_part_identifier=(
                MAX311D_PART_IDENTIFIER
            ),

            terminal_moving_part_identifier=(
                HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER
            ),

            coordinate_frame=(
                "component"
            ),

            abstraction_required=True,

            abstraction_reason=(
                "The imported MAX311D vendor CAD "
                "is one occurrence and does not "
                "expose its internal X, Y, and Z "
                "piezo carriages as separate bodies."
            ),

            axis_specifications=[
                ReviewedKinematicAxisSpecification(
                    axis_identifier=(
                        "max311d_piezo_x"
                    ),

                    axis_vector_component_frame=(
                        _as_float_tuple(
                            stage_x_axis_component_frame
                        )
                    ),

                    lower_position_limit_meters=(
                        -CENTERED_PIEZO_HALF_TRAVEL_METERS
                    ),

                    upper_position_limit_meters=(
                        CENTERED_PIEZO_HALF_TRAVEL_METERS
                    ),

                    total_travel_meters=(
                        PIEZO_TOTAL_TRAVEL_METERS
                    ),

                    zero_position_convention=(
                        "nominal_centered_scan_position"
                    ),

                    positive_direction_description=(
                        "Right-handed stage X direction; "
                        "parallel to component +X and "
                        "approximately parallel to the "
                        "cantilever long-axis line."
                    ),

                    direction_evidence=(
                        "Cantilever component-space "
                        "bounding box has its dominant "
                        "extent along component X.",

                        "Stage X is selected by "
                        "right-handed closure after "
                        "reviewing stage Y and stage Z.",
                    ),

                    travel_evidence=(
                        "Thorlabs specifies 20 micrometers "
                        "of internal MAX311D piezo travel "
                        "in the X direction.",

                        "LabClone centers the vendor total "
                        "travel around nominal scan zero.",
                    ),
                ),

                ReviewedKinematicAxisSpecification(
                    axis_identifier=(
                        "max311d_piezo_y"
                    ),

                    axis_vector_component_frame=(
                        _as_float_tuple(
                            stage_y_axis_component_frame
                        )
                    ),

                    lower_position_limit_meters=(
                        -CENTERED_PIEZO_HALF_TRAVEL_METERS
                    ),

                    upper_position_limit_meters=(
                        CENTERED_PIEZO_HALF_TRAVEL_METERS
                    ),

                    total_travel_meters=(
                        PIEZO_TOTAL_TRAVEL_METERS
                    ),

                    zero_position_convention=(
                        "nominal_centered_scan_position"
                    ),

                    positive_direction_description=(
                        "EDU-AFM fast-scan Y direction; "
                        "component -Z under the reviewed "
                        "right-handed sign convention."
                    ),

                    direction_evidence=(
                        "EDU-AFM manual identifies stage Y "
                        "as the fast scan axis.",

                        "EDU-AFM manual states that fast "
                        "scan Y is perpendicular to the "
                        "cantilever axis.",

                        "Cantilever geometry is primarily "
                        "aligned with component X.",

                        "Stage Z is component +Y, leaving "
                        "component Z as the second sample-"
                        "plane direction.",

                        "The negative component-Z sign is "
                        "selected to maintain a right-handed "
                        "stage coordinate system.",
                    ),

                    travel_evidence=(
                        "Thorlabs specifies 20 micrometers "
                        "of internal MAX311D piezo travel "
                        "in the Y direction.",

                        "LabClone centers the vendor total "
                        "travel around nominal scan zero.",
                    ),
                ),

                ReviewedKinematicAxisSpecification(
                    axis_identifier=(
                        "max311d_piezo_z"
                    ),

                    axis_vector_component_frame=(
                        _as_float_tuple(
                            stage_z_axis_component_frame
                        )
                    ),

                    lower_position_limit_meters=(
                        -CENTERED_PIEZO_HALF_TRAVEL_METERS
                    ),

                    upper_position_limit_meters=(
                        CENTERED_PIEZO_HALF_TRAVEL_METERS
                    ),

                    total_travel_meters=(
                        PIEZO_TOTAL_TRAVEL_METERS
                    ),

                    zero_position_convention=(
                        "nominal_centered_scan_position"
                    ),

                    positive_direction_description=(
                        "Positive sample-height direction; "
                        "component +Y from the breadboard "
                        "toward the probe."
                    ),

                    direction_evidence=(
                        "B4560A breadboard thickness is "
                        "along component Y.",

                        "HWM003 sample-support thickness is "
                        "also primarily along component Y.",

                        "HWM003 lies above the breadboard in "
                        "positive component Y.",

                        "Therefore positive stage Z is "
                        "reviewed as component +Y.",
                    ),

                    travel_evidence=(
                        "Thorlabs specifies 20 micrometers "
                        "of internal MAX311D piezo travel "
                        "in the Z direction.",

                        "LabClone centers the vendor total "
                        "travel around nominal scan zero.",
                    ),
                ),
            ],

            evidence_references=(
                "EDU-AFM1/M User Guide Rev D, "
                "Section 7.4",

                "Thorlabs MAX311D NanoMax "
                "piezo specifications",

                "LabClone mechanical_review.json",

                "LabClone mechanical_groups.json",
            ),

            review_notes=(
                "This specification represents fine "
                "internal piezo scan motion, not the "
                "4 mm manual stage travel.",

                "The 20 micrometer vendor travel is "
                "represented as a LabClone-centered "
                "range of -10 to +10 micrometers.",

                "The centered zero is a simulation "
                "coordinate convention, not a claim "
                "that the vendor actuator mechanically "
                "defines zero at mid-travel.",

                "No Joint or virtual RigidBody objects "
                "have been created at this stage.",
            ),

            require_right_handed_orthonormal_basis=True,
        )
    )

    saved_file_path = (
        save_reviewed_kinematic_specification(
            reviewed_kinematic_specification,
            reviewed_kinematic_specification_file_path,
        )
    )

    print(
        "[KINEMATIC SPECIFICATION] component:",
        reviewed_kinematic_specification
        .component_identifier,
    )

    print(
        "[KINEMATIC SPECIFICATION] mechanism:",
        reviewed_kinematic_specification
        .mechanism_identifier,
    )

    print(
        "[KINEMATIC SPECIFICATION] status:",
        reviewed_kinematic_specification
        .specification_status,
    )

    print()

    for axis_specification in (
        reviewed_kinematic_specification
        .axis_specifications
    ):
        print(
            axis_specification.axis_identifier,
        )

        print(
            "  component-frame axis:",
            axis_specification
            .axis_vector_component_frame,
        )

        print(
            "  limits [m]:",
            (
                axis_specification
                .lower_position_limit_meters,
                axis_specification
                .upper_position_limit_meters,
            ),
        )

        print(
            "  total travel [m]:",
            axis_specification
            .total_travel_meters,
        )

    print()

    print(
        "[KINEMATIC SPECIFICATION] saved:",
        saved_file_path,
    )

    print(
        "[KINEMATIC SPECIFICATION] "
        "Joint objects created: 0"
    )

    print(
        "[KINEMATIC SPECIFICATION] "
        "virtual RigidBody objects created: 0"
    )


if __name__ == "__main__":
    main()