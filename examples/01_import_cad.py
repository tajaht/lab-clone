import argparse
import logging

from pathlib import Path

from labclone.cad.importer import import_cad

from labclone.cad.pointcloud import (
    sample_surface,
)


def main() -> None:

    argument_parser = argparse.ArgumentParser(
        description=(
            "Import scientific CAD into LabClone"
        )
    )

    argument_parser.add_argument(
        "step",
        type=Path,
    )

    argument_parser.add_argument(
        "--component-id",
        required=True,
    )

    argument_parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )

    argument_parser.add_argument(
        "--tolerance-mm",
        type=float,
        default=0.1,
    )

    argument_parser.add_argument(
        "--step-import-mode",
        choices=(
            "standard",
            "geometry_only",
        ),
        default="standard",
        help=(
            "STEP assembly loading strategy. "
            "'geometry_only' preserves assembly "
            "hierarchy, names, transforms, and geometry "
            "while skipping expensive face-level metadata."
        ),
    )

    arguments = argument_parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
    )

    cad_manifest = import_cad(
        arguments.step,
        arguments.output,

        component_id=arguments.component_id,

        tolerance_mm=arguments.tolerance_mm,
        step_assembly_import_mode=(
            arguments.step_import_mode
        ),
    )

    print(
        cad_manifest.model_dump_json(
            indent=2
        )
    )

    for cad_part in cad_manifest.parts:

        surface_points = sample_surface(
            arguments.output
            / cad_part.visual_mesh,

            2048,
            seed=42,
        )

        print(
            f"{cad_part.id} "
            f"({cad_part.name}): "
            f"{surface_points.shape}"
        )

    print(
        f"Manifest saved to "
        f"{arguments.output / 'cad_manifest.json'}"
    )


if __name__ == "__main__":
    main()