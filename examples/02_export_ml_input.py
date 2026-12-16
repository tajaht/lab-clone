import argparse

from pathlib import Path

from labclone.cad.assembly import (
    CADManifest,
)

from labclone.cad.export_ml import (
    export_ml_input_package,
)


def main() -> None:

    argument_parser = (
        argparse.ArgumentParser(
            description=(
                "Export normalized LabClone "
                "CAD geometry for ML"
            )
        )
    )

    argument_parser.add_argument(
        "component_directory",
        type=Path,
    )

    argument_parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )

    argument_parser.add_argument(
        "--points-per-part",
        type=int,
        default=2048,
    )

    argument_parser.add_argument(
        "--seed",
        type=int,
        default=0,
    )

    argument_parser.add_argument(
        "--adjacency-threshold-m",
        type=float,
        default=1e-3,
    )

    arguments = (
        argument_parser.parse_args()
    )

    cad_manifest = CADManifest.load(
        arguments.component_directory
        / "cad_manifest.json"
    )

    ml_input_package = (
        export_ml_input_package(
            cad_manifest,
            arguments.component_directory,
            arguments.output,

            point_count_per_part=(
                arguments.points_per_part
            ),

            sampling_seed=(
                arguments.seed
            ),

            adjacency_threshold_m=(
                arguments
                .adjacency_threshold_m
            ),
        )
    )

    print(
        "Component:",
        ml_input_package
        .manifest
        .component_id,
    )

    print(
        "Part IDs:",
        ml_input_package
        .manifest
        .part_ids,
    )

    print(
        "Points:",
        ml_input_package.points.shape,
    )

    print(
        "Transforms:",
        ml_input_package
        .transforms
        .shape,
    )

    print(
        "Adjacency:",
        ml_input_package
        .adjacency
        .shape,
    )


if __name__ == "__main__":
    main()