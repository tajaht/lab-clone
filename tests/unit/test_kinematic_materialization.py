from labclone.cad.kinematic_materialization import (
    materialize_reviewed_serial_prismatic_abstraction,
)

from labclone.cad.kinematic_specification import (
    ReviewedKinematicAxisSpecification,
    build_reviewed_kinematic_specification,
)

from labclone.core import (
    RigidBody,
    ScientificComponent,
    Transform,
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
            -10.0e-6
        ),

        upper_position_limit_meters=(
            10.0e-6
        ),

        total_travel_meters=(
            20.0e-6
        ),

        zero_position_convention=(
            "nominal_centered_scan_position"
        ),

        positive_direction_description=(
            "test direction"
        ),

        direction_evidence=(
            "test direction evidence",
        ),

        travel_evidence=(
            "test travel evidence",
        ),
    )


def _build_materialization_fixture_component() -> (
    ScientificComponent
):
    return ScientificComponent(
        id="cmp_materialization_fixture",

        bodies=[
            RigidBody(
                id="part_stage",

                local_transform=Transform(
                    translation=(
                        0.0,
                        0.0,
                        0.0,
                    )
                ),
            ),

            RigidBody(
                id="part_sample_support",

                visual_mesh=(
                    "meshes/sample_support.obj"
                ),

                collision_mesh=(
                    "collision/sample_support.obj"
                ),

                local_transform=Transform(
                    translation=(
                        0.10,
                        0.20,
                        0.30,
                    ),

                    quaternion=(
                        1.0,
                        0.0,
                        0.0,
                        0.0,
                    ),
                ),
            ),

            RigidBody(
                id="part_other_fixed_hardware",

                local_transform=Transform(
                    translation=(
                        0.50,
                        0.0,
                        0.0,
                    )
                ),
            ),
        ],
    )


def _build_reviewed_xyz_specification():
    return build_reviewed_kinematic_specification(
        component_identifier=(
            "cmp_materialization_fixture"
        ),

        mechanism_identifier=(
            "test_xyz_mechanism"
        ),

        source_mechanism_part_identifier=(
            "part_stage"
        ),

        terminal_moving_part_identifier=(
            "part_sample_support"
        ),

        coordinate_frame="component",

        abstraction_required=True,

        abstraction_reason=(
            "Internal carriages are absent "
            "from source CAD"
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
                    -1.0,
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


def test_materialization_creates_three_virtual_bodies_and_four_joints():
    source_scientific_component = (
        _build_materialization_fixture_component()
    )

    reviewed_kinematic_specification = (
        _build_reviewed_xyz_specification()
    )

    materialization_result = (
        materialize_reviewed_serial_prismatic_abstraction(
            source_scientific_component,
            reviewed_kinematic_specification,
        )
    )

    materialized_scientific_component = (
        materialization_result
        .scientific_component
    )

    assert (
        len(
            materialized_scientific_component.bodies
        )
        == 6
    )

    assert (
        len(
            materialized_scientific_component.joints
        )
        == 4
    )

    assert (
        len(
            materialization_result
            .virtual_body_identifiers
        )
        == 3
    )

    assert (
        len(
            materialization_result
            .materialized_joint_identifiers
        )
        == 4
    )


def test_materialization_preserves_real_sample_support_rest_pose():
    source_scientific_component = (
        _build_materialization_fixture_component()
    )

    original_sample_support = next(
        rigid_body

        for rigid_body
        in source_scientific_component.bodies

        if rigid_body.id
        == "part_sample_support"
    )

    materialization_result = (
        materialize_reviewed_serial_prismatic_abstraction(
            source_scientific_component,
            _build_reviewed_xyz_specification(),
        )
    )

    materialized_scientific_component = (
        materialization_result
        .scientific_component
    )

    materialized_sample_support = next(
        rigid_body

        for rigid_body
        in materialized_scientific_component.bodies

        if rigid_body.id
        == "part_sample_support"
    )

    assert (
        materialized_sample_support.local_transform
        == original_sample_support.local_transform
    )

    for virtual_body_identifier in (
        materialization_result
        .virtual_body_identifiers
    ):
        virtual_rigid_body = next(
            rigid_body

            for rigid_body
            in materialized_scientific_component.bodies

            if rigid_body.id
            == virtual_body_identifier
        )

        assert (
            virtual_rigid_body.local_transform
            == original_sample_support.local_transform
        )

        assert (
            virtual_rigid_body.visual_mesh
            is None
        )

        assert (
            virtual_rigid_body.collision_mesh
            is None
        )

        assert (
            virtual_rigid_body.mass
            is None
        )

        assert (
            virtual_rigid_body.inertia
            is None
        )


def test_materialization_preserves_reviewed_joint_order_axes_and_limits():
    materialization_result = (
        materialize_reviewed_serial_prismatic_abstraction(
            _build_materialization_fixture_component(),
            _build_reviewed_xyz_specification(),
        )
    )

    materialized_joints = (
        materialization_result
        .scientific_component
        .joints
    )

    x_joint = materialized_joints[0]
    y_joint = materialized_joints[1]
    z_joint = materialized_joints[2]
    terminal_attachment_joint = (
        materialized_joints[3]
    )

    assert (
        x_joint.parent
        == "part_stage"
    )

    assert (
        x_joint.axis
        == (
            1.0,
            0.0,
            0.0,
        )
    )

    assert (
        y_joint.parent
        == x_joint.child
    )

    assert (
        y_joint.axis
        == (
            0.0,
            0.0,
            -1.0,
        )
    )

    assert (
        z_joint.parent
        == y_joint.child
    )

    assert (
        z_joint.axis
        == (
            0.0,
            1.0,
            0.0,
        )
    )

    for moving_joint in (
        x_joint,
        y_joint,
        z_joint,
    ):
        assert (
            moving_joint.joint_type
            == "prismatic"
        )

        assert (
            moving_joint.lower_limit
            == -10.0e-6
        )

        assert (
            moving_joint.upper_limit
            == 10.0e-6
        )

        assert (
            moving_joint.source
            == "manual"
        )

    assert (
        terminal_attachment_joint.parent
        == z_joint.child
    )

    assert (
        terminal_attachment_joint.child
        == "part_sample_support"
    )

    assert (
        terminal_attachment_joint.joint_type
        == "fixed"
    )

    assert (
        terminal_attachment_joint.axis
        == (
            0.0,
            0.0,
            0.0,
        )
    )


def test_materialization_marks_component_as_not_simulation_ready():
    materialization_result = (
        materialize_reviewed_serial_prismatic_abstraction(
            _build_materialization_fixture_component(),
            _build_reviewed_xyz_specification(),
        )
    )

    kinematic_abstraction_metadata = (
        materialization_result
        .scientific_component
        .metadata[
            "kinematic_abstraction"
        ]
    )

    assert (
        kinematic_abstraction_metadata[
            "materialization_status"
        ]
        ==
        "canonical_materialized_"
        "not_simulation_ready"
    )

    assert (
        kinematic_abstraction_metadata[
            "inertial_parameters_status"
        ]
        == "unassigned"
    )

    assert (
        kinematic_abstraction_metadata[
            "simulation_readiness"
        ]
        ==
        "blocked_pending_inertial_representation"
    )