"""Build the canonical ScientificComponent for the imported EDU-AFM."""

from __future__ import annotations

from pathlib import Path

from labclone.cad import (
    CADManifest,
    build_scientific_component,
    generate_axis_aligned_box_collision_meshes,
)


EDU_AFM_COMPONENT_IDENTIFIER = "cmp_edu_afm_001"

EDU_AFM_MANUFACTURER = "Thorlabs"

EDU_AFM_MODEL = "EDU-AFM1/M"

EXPECTED_EDU_AFM_PART_COUNT = 85


def _load_or_generate_collision_mesh_references(
    cad_manifest: CADManifest,
    component_artifact_directory: Path,
) -> dict[str, str]:
    """Return complete simplified collision geometry for the AFM."""

    expected_collision_mesh_reference_by_part_identifier = {
        cad_part_record.id: (
            f"collision_meshes/"
            f"{cad_part_record.id}_collision.obj"
        )
        for cad_part_record
        in cad_manifest.parts
    }

    existing_collision_mesh_references_are_complete = all(
        (
            component_artifact_directory
            / collision_mesh_reference
        ).is_file()
        for collision_mesh_reference
        in (
            expected_collision_mesh_reference_by_part_identifier
            .values()
        )
    )

    if existing_collision_mesh_references_are_complete:
        print(
            "[COMPONENT] reusing existing simplified "
            "collision meshes",
            flush=True,
        )

        return (
            expected_collision_mesh_reference_by_part_identifier
        )

    collision_mesh_directory = (
        component_artifact_directory
        / "collision_meshes"
    )

    if (
        collision_mesh_directory.exists()
        and any(
            collision_mesh_directory.iterdir()
        )
    ):
        raise RuntimeError(
            "Collision mesh directory contains a "
            "partial collision-geometry set. "
            "Inspect it before rebuilding."
        )

    print(
        "[COMPONENT] generating simplified "
        "collision meshes",
        flush=True,
    )

    return generate_axis_aligned_box_collision_meshes(
        cad_manifest,
        component_artifact_directory,
    )


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    cad_manifest_file_path = (
        component_artifact_directory
        / "cad_manifest.json"
    )

    component_file_path = (
        component_artifact_directory
        / "component.json"
    )

    if not cad_manifest_file_path.is_file():
        raise FileNotFoundError(
            "Cached EDU-AFM CAD manifest was not found: "
            f"{cad_manifest_file_path}"
        )

    cad_manifest = CADManifest.load(
        cad_manifest_file_path
    )

    imported_part_count = len(
        cad_manifest.parts
    )

    if (
        imported_part_count
        != EXPECTED_EDU_AFM_PART_COUNT
    ):
        raise RuntimeError(
            "Expected "
            f"{EXPECTED_EDU_AFM_PART_COUNT} "
            "EDU-AFM CAD parts but found "
            f"{imported_part_count}"
        )

    print(
        "[COMPONENT] loaded cached EDU-AFM "
        f"manifest with {imported_part_count} parts",
        flush=True,
    )

    collision_mesh_reference_by_part_identifier = (
        _load_or_generate_collision_mesh_references(
            cad_manifest,
            component_artifact_directory,
        )
    )

    scientific_component = (
        build_scientific_component(
            cad_manifest,

            reviewed_joints=[],

            manufacturer=(
                EDU_AFM_MANUFACTURER
            ),

            model=(
                EDU_AFM_MODEL
            ),

            component_type=(
                "atomic_force_microscope"
            ),

            collision_mesh_reference_by_part_identifier=(
                collision_mesh_reference_by_part_identifier
            ),

            metadata={
                "real_vendor_cad": True,

                "mechanical_interpretation_status": (
                    "fixed_pending_reviewed_articulation"
                ),

                "source_hardware_representation": (
                    "full_edu_afm_assembly"
                ),

                "visual_geometry_source": (
                    "vendor_step_tessellation"
                ),

                "collision_geometry_source": (
                    "part_local_axis_aligned_bounding_boxes"
                ),
            },
        )
    )

    scientific_component.save(
        component_file_path
    )

    bodies_with_visual_geometry_count = sum(
        rigid_body.visual_mesh
        is not None

        for rigid_body
        in scientific_component.bodies
    )

    bodies_with_collision_geometry_count = sum(
        rigid_body.collision_mesh
        is not None

        for rigid_body
        in scientific_component.bodies
    )

    print(
        "[COMPONENT] ScientificComponent saved:",
        component_file_path,
    )

    print(
        "[COMPONENT] body count:",
        len(scientific_component.bodies),
    )

    print(
        "[COMPONENT] joint count:",
        len(scientific_component.joints),
    )

    print(
        "[COMPONENT] bodies with visual geometry:",
        bodies_with_visual_geometry_count,
    )

    print(
        "[COMPONENT] bodies with collision geometry:",
        bodies_with_collision_geometry_count,
    )


if __name__ == "__main__":
    main()