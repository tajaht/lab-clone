"""Export normalized CAD as a Jetson-ready MLInputPackage."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from labclone.cad.adjacency import (
    build_candidate_adjacency,
)

from labclone.cad.assembly import (
    CADManifest,
)

from labclone.cad.pointcloud import (
    sample_surface,
)

from labclone.ml.contracts import (
    MLInputManifest,
    MLInputPackage,
)


class MLInputExportError(
    RuntimeError
):
    pass


def export_ml_input_package(
    cad_manifest: CADManifest,
    cad_component_directory: str | Path,
    output_directory: str | Path,
    *,
    point_count_per_part: int = 2048,
    sampling_seed: int = 0,
    adjacency_threshold_m: float = 1e-3,
) -> MLInputPackage:
    """Export CAD geometry without requiring STEP on the Jetson."""

    if point_count_per_part <= 0:

        raise ValueError(
            "point_count_per_part "
            "must be positive"
        )

    cad_component_directory = Path(
        cad_component_directory
    )

    output_directory = Path(
        output_directory
    )

    if (
        output_directory.exists()
        and any(output_directory.iterdir())
    ):
        raise MLInputExportError(
            "ML package output directory "
            "must be empty"
        )

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    part_point_clouds = []

    for (
        part_index,
        cad_part,
    ) in enumerate(cad_manifest.parts):

        mesh_file_path = (
            cad_component_directory
            / cad_part.visual_mesh
        )

        if not mesh_file_path.is_file():

            raise MLInputExportError(
                f"Mesh not found for "
                f"{cad_part.id}: "
                f"{mesh_file_path}"
            )

        part_surface_points = (
            sample_surface(
                mesh_file_path,
                point_count_per_part,
                seed=(
                    sampling_seed
                    + part_index
                ),
            )
        )

        part_point_clouds.append(
            part_surface_points
        )

    points_array = np.stack(
        part_point_clouds,
        axis=0,
    ).astype(
        np.float32
    )

    part_transform_matrices = (
        np.stack(
            [
                cad_part
                .normalized_transform
                .matrix()

                for cad_part
                in cad_manifest.parts
            ],
            axis=0,
        )
        .astype(np.float32)
    )

    adjacency_matrix = (
        build_candidate_adjacency(
            cad_manifest.parts,

            proximity_threshold_m=(
                adjacency_threshold_m
            ),
        )
    )

    points_file_path = (
        output_directory
        / "points.npz"
    )

    transforms_file_path = (
        output_directory
        / "transforms.npy"
    )

    adjacency_file_path = (
        output_directory
        / "adjacency.npy"
    )

    np.savez_compressed(
        points_file_path,
        points=points_array,
    )

    np.save(
        transforms_file_path,
        part_transform_matrices,
    )

    np.save(
        adjacency_file_path,
        adjacency_matrix,
    )

    ml_input_manifest = (
        MLInputManifest(
            component_id=(
                cad_manifest.component_id
            ),

            part_ids=[
                cad_part.id
                for cad_part
                in cad_manifest.parts
            ],

            point_count_per_part=(
                point_count_per_part
            ),

            adjacency_threshold_m=(
                adjacency_threshold_m
            ),

            sampling_seed=(
                sampling_seed
            ),
        )
    )

    (
        output_directory
        / "manifest.json"
    ).write_text(
        ml_input_manifest.model_dump_json(
            indent=2
        ),
        encoding="utf-8",
    )

    return MLInputPackage.load(
        output_directory
    )