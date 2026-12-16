import argparse

from pathlib import Path

from labclone.cad import (
    CADManifest,
    build_scientific_component,
)

from labclone.core import Joint


def main() -> None:

    argument_parser = (
        argparse.ArgumentParser(
            description=(
                "Build a ScientificComponent "
                "using manually reviewed "
                "articulation"
            )
        )
    )

    argument_parser.add_argument(
        "component_directory",
        type=Path,
    )

    arguments = (
        argument_parser.parse_args()
    )

    cad_manifest = CADManifest.load(
        arguments.component_directory
        / "cad_manifest.json"
    )

    parts_by_name = {
        cad_part.name: cad_part

        for cad_part
        in cad_manifest.parts
    }

    if (
        "base" not in parts_by_name
        or "carriage"
        not in parts_by_name
    ):
        raise RuntimeError(
            "This example expects the "
            "generated test-stage fixture "
            "with base and carriage parts"
        )

    manual_stage_joint = Joint(
        id="stage_x",

        parent=(
            parts_by_name[
                "base"
            ].id
        ),

        child=(
            parts_by_name[
                "carriage"
            ].id
        ),

        joint_type="prismatic",

        axis=(
            1.0,
            0.0,
            0.0,
        ),

        lower_limit=-0.05,
        upper_limit=0.05,

        source="manual",
    )

    scientific_component = (
        build_scientific_component(
            cad_manifest,

            reviewed_joints=[
                manual_stage_joint
            ],

            component_type=(
                "linear_stage"
            ),
        )
    )

    component_file_path = (
        arguments.component_directory
        / "component.json"
    )

    scientific_component.save(
        component_file_path
    )

    print(
        scientific_component
        .model_dump_json(
            indent=2
        )
    )

    print(
        f"Saved ScientificComponent "
        f"to {component_file_path}"
    )


if __name__ == "__main__":
    main()