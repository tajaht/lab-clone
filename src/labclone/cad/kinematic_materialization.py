"""Materialize reviewed kinematic abstractions into canonical LabClone objects.

This transformation operates after CAD-backed ScientificComponent
construction.

Virtual bodies created here are explicit LabClone mechanical
abstractions. They are not claimed to originate from source CAD.
"""

from __future__ import annotations

from copy import deepcopy

from dataclasses import dataclass

from labclone.cad.kinematic_specification import (
    ReviewedKinematicSpecification,
)

from labclone.core import (
    Joint,
    RigidBody,
    ScientificComponent,
    Transform,
)


class KinematicMaterializationError(
    RuntimeError
):
    """Raised when a reviewed abstraction cannot be materialized."""


@dataclass(frozen=True)
class KinematicMaterializationResult:
    """Canonical component plus identifiers created by materialization."""

    scientific_component: ScientificComponent

    virtual_body_identifiers: tuple[
        str,
        ...,
    ]

    materialized_joint_identifiers: tuple[
        str,
        ...,
    ]


def _virtual_body_identifier_for_axis(
    *,
    mechanism_identifier: str,
    axis_identifier: str,
) -> str:
    """Create a descriptive identifier for one abstract carriage."""

    return (
        "virtual_body_"
        f"{mechanism_identifier}_"
        f"{axis_identifier}_carriage"
    )


def _prismatic_joint_identifier_for_axis(
    *,
    mechanism_identifier: str,
    axis_identifier: str,
) -> str:
    """Create a descriptive canonical prismatic-joint identifier."""

    return (
        "joint_"
        f"{mechanism_identifier}_"
        f"{axis_identifier}"
    )


def materialize_reviewed_serial_prismatic_abstraction(
    scientific_component: ScientificComponent,
    reviewed_kinematic_specification: (
        ReviewedKinematicSpecification
    ),
) -> KinematicMaterializationResult:
    """Materialize reviewed serial prismatic motion into canonical objects.

    The source mechanism CAD body remains unchanged.

    One meshless virtual RigidBody is created for each reviewed
    kinematic axis. The real terminal moving body is then attached
    to the final virtual carriage with a fixed canonical Joint.

    No mass or inertia is invented by this transformation.
    """

    if (
        reviewed_kinematic_specification
        .component_identifier
        != scientific_component.id
    ):
        raise KinematicMaterializationError(
            "Kinematic specification component "
            "does not match ScientificComponent: "
            f"{reviewed_kinematic_specification.component_identifier!r} "
            "!="
            f" {scientific_component.id!r}"
        )

    if (
        reviewed_kinematic_specification
        .specification_status
        != "reviewed_not_materialized"
    ):
        raise KinematicMaterializationError(
            "Kinematic specification must have "
            "status 'reviewed_not_materialized'"
        )

    if (
        reviewed_kinematic_specification
        .coordinate_frame
        != "component"
    ):
        raise KinematicMaterializationError(
            "Current materialization requires "
            "component-frame axis specifications"
        )

    if not (
        reviewed_kinematic_specification
        .axis_specifications
    ):
        raise KinematicMaterializationError(
            "Kinematic specification contains "
            "no axes to materialize"
        )

    existing_body_by_identifier = {
        rigid_body.id: rigid_body

        for rigid_body
        in scientific_component.bodies
    }

    source_mechanism_part_identifier = (
        reviewed_kinematic_specification
        .source_mechanism_part_identifier
    )

    terminal_moving_part_identifier = (
        reviewed_kinematic_specification
        .terminal_moving_part_identifier
    )

    if (
        source_mechanism_part_identifier
        not in existing_body_by_identifier
    ):
        raise KinematicMaterializationError(
            "Source mechanism body does not "
            "exist in ScientificComponent: "
            f"{source_mechanism_part_identifier!r}"
        )

    if (
        terminal_moving_part_identifier
        not in existing_body_by_identifier
    ):
        raise KinematicMaterializationError(
            "Terminal moving body does not "
            "exist in ScientificComponent: "
            f"{terminal_moving_part_identifier!r}"
        )

    existing_incoming_joint_by_child_identifier = {
        joint.child: joint

        for joint
        in scientific_component.joints
    }

    if (
        terminal_moving_part_identifier
        in existing_incoming_joint_by_child_identifier
    ):
        existing_incoming_joint = (
            existing_incoming_joint_by_child_identifier[
                terminal_moving_part_identifier
            ]
        )

        raise KinematicMaterializationError(
            "Terminal moving body already has "
            "an incoming canonical joint: "
            f"{existing_incoming_joint.id!r}"
        )

    terminal_moving_rigid_body = (
        existing_body_by_identifier[
            terminal_moving_part_identifier
        ]
    )

    # All virtual carriage rest poses coincide with the real terminal
    # moving body's component-frame rest pose. This makes intermediate
    # carriage-to-carriage rest transforms identity while preserving
    # the real HWM003 rest pose exactly.
    virtual_carriage_rest_transform = (
        terminal_moving_rigid_body
        .local_transform
    )

    mechanism_identifier = (
        reviewed_kinematic_specification
        .mechanism_identifier
    )

    virtual_rigid_bodies: list[
        RigidBody
    ] = []

    materialized_prismatic_joints: list[
        Joint
    ] = []

    current_parent_body_identifier = (
        source_mechanism_part_identifier
    )

    for axis_specification in (
        reviewed_kinematic_specification
        .axis_specifications
    ):
        virtual_body_identifier = (
            _virtual_body_identifier_for_axis(
                mechanism_identifier=(
                    mechanism_identifier
                ),

                axis_identifier=(
                    axis_specification
                    .axis_identifier
                ),
            )
        )

        if (
            virtual_body_identifier
            in existing_body_by_identifier
        ):
            raise KinematicMaterializationError(
                "Virtual body identifier already "
                "exists in ScientificComponent: "
                f"{virtual_body_identifier!r}"
            )

        virtual_rigid_bodies.append(
            RigidBody(
                id=virtual_body_identifier,

                visual_mesh=None,
                collision_mesh=None,

                local_transform=(
                    virtual_carriage_rest_transform
                ),

                mass=None,
                inertia=None,
            )
        )

        materialized_joint_identifier = (
            _prismatic_joint_identifier_for_axis(
                mechanism_identifier=(
                    mechanism_identifier
                ),

                axis_identifier=(
                    axis_specification
                    .axis_identifier
                ),
            )
        )

        materialized_prismatic_joints.append(
            Joint(
                id=(
                    materialized_joint_identifier
                ),

                parent=(
                    current_parent_body_identifier
                ),

                child=(
                    virtual_body_identifier
                ),

                joint_type="prismatic",

                axis=tuple(
                    axis_specification
                    .axis_vector_component_frame
                ),

                lower_limit=(
                    axis_specification
                    .lower_position_limit_meters
                ),

                upper_limit=(
                    axis_specification
                    .upper_position_limit_meters
                ),

                # The abstraction has been human-reviewed
                # from CAD geometry plus vendor evidence.
                # It is not being claimed as a CAD-native joint.
                source="manual",

                confidence=None,
            )
        )

        current_parent_body_identifier = (
            virtual_body_identifier
        )

    terminal_attachment_joint_identifier = (
        "joint_"
        f"{mechanism_identifier}_"
        "output_to_"
        f"{terminal_moving_part_identifier}"
    )

    terminal_attachment_joint = Joint(
        id=(
            terminal_attachment_joint_identifier
        ),

        parent=(
            current_parent_body_identifier
        ),

        child=(
            terminal_moving_part_identifier
        ),

        joint_type="fixed",

        # Fixed joints do not have a motion axis. The canonical Joint
        # schema currently requires the field, so the zero vector
        # explicitly represents "not applicable".
        axis=(
            0.0,
            0.0,
            0.0,
        ),

        lower_limit=None,
        upper_limit=None,

        source="manual",

        confidence=None,
    )

    materialized_joints = [
        *materialized_prismatic_joints,
        terminal_attachment_joint,
    ]

    existing_joint_identifiers = {
        joint.id
        for joint
        in scientific_component.joints
    }

    duplicate_materialized_joint_identifiers = (
        {
            joint.id
            for joint
            in materialized_joints
        }
        &
        existing_joint_identifiers
    )

    if duplicate_materialized_joint_identifiers:
        raise KinematicMaterializationError(
            "Materialized joint identifiers "
            "already exist in ScientificComponent: "
            f"{sorted(duplicate_materialized_joint_identifiers)}"
        )

    component_metadata = deepcopy(
        scientific_component.metadata
    )

    component_metadata[
        "kinematic_abstraction"
    ] = {
        "mechanism_identifier": (
            mechanism_identifier
        ),

        "source_mechanism_part_identifier": (
            source_mechanism_part_identifier
        ),

        "terminal_moving_part_identifier": (
            terminal_moving_part_identifier
        ),

        "source_specification_status": (
            reviewed_kinematic_specification
            .specification_status
        ),

        "materialization_status": (
            "canonical_materialized_"
            "not_simulation_ready"
        ),

        "virtual_body_identifiers": [
            rigid_body.id

            for rigid_body
            in virtual_rigid_bodies
        ],

        "materialized_joint_identifiers": [
            joint.id

            for joint
            in materialized_joints
        ],

        "axis_coordinate_frame": (
            reviewed_kinematic_specification
            .coordinate_frame
        ),

        "abstraction_required": (
            reviewed_kinematic_specification
            .abstraction_required
        ),

        "abstraction_reason": (
            reviewed_kinematic_specification
            .abstraction_reason
        ),

        "inertial_parameters_status": (
            "unassigned"
        ),

        "simulation_readiness": (
            "blocked_pending_inertial_representation"
        ),

        "provenance": (
            "reviewed_manual_abstraction_"
            "from_cad_and_vendor_evidence"
        ),
    }

    materialized_scientific_component = (
        ScientificComponent(
            id=scientific_component.id,

            manufacturer=(
                scientific_component
                .manufacturer
            ),

            model=(
                scientific_component.model
            ),

            component_type=(
                scientific_component
                .component_type
            ),

            bodies=[
                *scientific_component.bodies,
                *virtual_rigid_bodies,
            ],

            joints=[
                *scientific_component.joints,
                *materialized_joints,
            ],

            interfaces=list(
                scientific_component.interfaces
            ),

            capabilities=list(
                scientific_component.capabilities
            ),

            metadata=(
                component_metadata
            ),

            provenance=(
                scientific_component.provenance
            ),
        )
    )

    return KinematicMaterializationResult(
        scientific_component=(
            materialized_scientific_component
        ),

        virtual_body_identifiers=tuple(
            rigid_body.id

            for rigid_body
            in virtual_rigid_bodies
        ),

        materialized_joint_identifiers=tuple(
            joint.id

            for joint
            in materialized_joints
        ),
    )
