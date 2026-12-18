"""Construct canonical ScientificComponent objects from CAD."""

from __future__ import annotations

from labclone.cad.assembly import (
    CADManifest,
)

from labclone.core import (
    CapabilityReference,
    Joint,
    Provenance,
    RigidBody,
    ScientificComponent,
)


class ComponentBuildError(
    RuntimeError
):
    pass


def build_scientific_component(
    cad_manifest: CADManifest,
    *,
    reviewed_joints: list[Joint] | None = None,
    manufacturer: str | None = None,
    model: str | None = None,
    component_type: str | None = None,
    capabilities: (
        list[CapabilityReference] | None
    ) = None,
    metadata: dict | None = None,
    collision_mesh_reference_by_part_identifier: (
    dict[str, str] | None
) = None,
) -> ScientificComponent:
    """Create the canonical hardware representation.

    CAD supplies geometry and rest poses.
    Reviewed joints supply mechanical interpretation.

    Scientific instrument behavior is not implemented here.
    """

    reviewed_joints = (
        reviewed_joints
        if reviewed_joints is not None
        else []
    )

    capabilities = (
        capabilities
        if capabilities is not None
        else []
    )

    collision_mesh_reference_by_part_identifier = (
    collision_mesh_reference_by_part_identifier
    if collision_mesh_reference_by_part_identifier is not None
    else {}
    )

    body_ids = {
        cad_part.id
        for cad_part
        in cad_manifest.parts
    }


    unknown_collision_mesh_part_identifiers = (
        set(
            collision_mesh_reference_by_part_identifier
        )
        - body_ids
    )

    if unknown_collision_mesh_part_identifiers:
        raise ComponentBuildError(
            "Collision geometry references unknown "
            "CAD part identifiers: "
            f"{sorted(unknown_collision_mesh_part_identifiers)}"
    )

    for reviewed_joint in reviewed_joints:

        if (
            reviewed_joint.parent
            not in body_ids
        ):
            raise ComponentBuildError(
                f"Joint "
                f"{reviewed_joint.id} "
                f"references unknown parent "
                f"{reviewed_joint.parent}"
            )

        if (
            reviewed_joint.child
            not in body_ids
        ):
            raise ComponentBuildError(
                f"Joint "
                f"{reviewed_joint.id} "
                f"references unknown child "
                f"{reviewed_joint.child}"
            )

        if (
            reviewed_joint.joint_type
            == "revolute"
        ):
            raise ComponentBuildError(
                "Revolute component construction "
                "is deferred until the canonical "
                "joint pivot contract is defined"
            )

    rigid_bodies = [
        RigidBody(
            id=cad_part.id,

            visual_mesh=(
                cad_part.visual_mesh
            ),

            collision_mesh=(
                collision_mesh_reference_by_part_identifier.get(
                    cad_part.id
                )
            ),

            local_transform=(
                cad_part
                .normalized_transform
            ),

            mass=None,
            inertia=None,
        )

        for cad_part
        in cad_manifest.parts
    ]

    component_metadata = {
        "cad_assembly_root": (
            cad_manifest.assembly_root
        ),

        "cad_part_names": {
            cad_part.id: cad_part.name

            for cad_part
            in cad_manifest.parts
        },

        "joint_axis_coordinate_frame": (
            "component"
        ),
    }

    if metadata is not None:

        component_metadata.update(
            metadata
        )

    return ScientificComponent(
        id=cad_manifest.component_id,

        manufacturer=manufacturer,
        model=model,

        component_type=component_type,

        bodies=rigid_bodies,

        joints=reviewed_joints,

        interfaces=[],

        capabilities=capabilities,

        metadata=component_metadata,

        provenance=Provenance(
            source_file=(
                cad_manifest.source_file
            ),

            source_sha256=(
                cad_manifest.source_sha256
            ),

            metadata={
                "source_representation": (
                    "CADManifest"
                )
            },
        ),
    )
