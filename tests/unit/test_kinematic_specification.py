import pytest

from labclone.cad.kinematic_specification import (
    ReviewedKinematicAxisSpecification,
    build_reviewed_kinematic_specification,
)


PIEZO_TOTAL_TRAVEL_METERS = (
    20.0e-6
)

CENTERED_PIEZO_HALF_TRAVEL_METERS = (
    PIEZO_TOTAL_TRAVEL_METERS
    / 2.0
)


def _build_axis_specification(
    *,
    axis_identifier: str,
    axis_vector_component_frame: tuple[
        float,
        float,
        float,
    ],
) -> ReviewedKinematicAxisSpecification:
    return ReviewedKinematicAxisSpecification(
        axis_identifier=(
            axis_identifier
        ),

        axis_vector_component_frame=(
            axis_vector_component_frame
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
            "test direction"
        ),

        direction_evidence=(
            "test evidence",
        ),

        travel_evidence=(
            "test travel evidence",
        ),
    )


def test_reviewed_xyz_basis_accepts_edu_afm_axis_mapping():
    reviewed_kinematic_specification = (
        build_reviewed_kinematic_specification(
            component_identifier=(
                "cmp_edu_afm_fixture"
            ),

            mechanism_identifier=(
                "max311d_internal_piezo_xyz"
            ),

            source_mechanism_part_identifier=(
                "part_stage"
            ),

            terminal_moving_part_identifier=(
                "part_sample_support"
            ),

            coordinate_frame=(
                "component"
            ),

            abstraction_required=True,

            abstraction_reason=(
                "Internal stage carriages "
                "are absent from source CAD"
            ),

            axis_specifications=[
                _build_axis_specification(
                    axis_identifier=(
                        "max311d_piezo_x"
                    ),

                    axis_vector_component_frame=(
                        1.0,
                        0.0,
                        0.0,
                    ),
                ),

                _build_axis_specification(
                    axis_identifier=(
                        "max311d_piezo_y"
                    ),

                    axis_vector_component_frame=(
                        0.0,
                        0.0,
                        -1.0,
                    ),
                ),

                _build_axis_specification(
                    axis_identifier=(
                        "max311d_piezo_z"
                    ),

                    axis_vector_component_frame=(
                        0.0,
                        1.0,
                        0.0,
                    ),
                ),
            ],

            evidence_references=(
                "test",
            ),

            require_right_handed_orthonormal_basis=True,
        )
    )

    assert (
        reviewed_kinematic_specification
        .specification_status
        == "reviewed_not_materialized"
    )

    assert (
        reviewed_kinematic_specification
        .axis_specifications[1]
        .axis_vector_component_frame
        == (
            0.0,
            0.0,
            -1.0,
        )
    )


def test_reviewed_xyz_basis_rejects_left_handed_mapping():
    with pytest.raises(
        ValueError,
        match="not right-handed",
    ):
        build_reviewed_kinematic_specification(
            component_identifier=(
                "cmp_edu_afm_fixture"
            ),

            mechanism_identifier=(
                "max311d_internal_piezo_xyz"
            ),

            source_mechanism_part_identifier=(
                "part_stage"
            ),

            terminal_moving_part_identifier=(
                "part_sample_support"
            ),

            coordinate_frame=(
                "component"
            ),

            abstraction_required=True,

            abstraction_reason=(
                "test"
            ),

            axis_specifications=[
                _build_axis_specification(
                    axis_identifier="x",

                    axis_vector_component_frame=(
                        1.0,
                        0.0,
                        0.0,
                    ),
                ),

                _build_axis_specification(
                    axis_identifier="y",

                    axis_vector_component_frame=(
                        0.0,
                        0.0,
                        1.0,
                    ),
                ),

                _build_axis_specification(
                    axis_identifier="z",

                    axis_vector_component_frame=(
                        0.0,
                        1.0,
                        0.0,
                    ),
                ),
            ],

            evidence_references=(
                "test",
            ),

            require_right_handed_orthonormal_basis=True,
        )