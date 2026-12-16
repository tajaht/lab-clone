import argparse

from pathlib import Path

from labclone.cad import (
    CADManifest,
    generate_axis_aligned_box_collision_meshes,
)


def main() -> None:
    argument_parser = argparse.ArgumentParser(
        description=(
            "Generate simplified part-local "
            "collision meshes for imported CAD"
        )
    )

    argument_parser.add_argument(
        "component_artifact_directory",
        type=Path,
    )

    arguments = argument_parser.parse_args()

    component_artifact_directory = (
        arguments.component_artifact_directory
    )

    cad_manifest = CADManifest.load(
        component_artifact_directory
        / "cad_manifest.json"
    )

    collision_mesh_reference_by_part_identifier = (
        generate_axis_aligned_box_collision_meshes(
            cad_manifest,
            component_artifact_directory,
        )
    )

    print(
        "Generated collision meshes for "
        f"{len(collision_mesh_reference_by_part_identifier)} "
        "CAD parts"
    )

    for (
        part_identifier,
        collision_mesh_reference,
    ) in (
        collision_mesh_reference_by_part_identifier
        .items()
    ):
        print(
            f"{part_identifier}: "
            f"{collision_mesh_reference}"
        )


if __name__ == "__main__":
    main()