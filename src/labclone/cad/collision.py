"""Generate simplified collision geometry from normalized CAD metadata."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from labclone.cad.assembly import CADManifest
from labclone.cad.mesh import write_obj


class CollisionGeometryGenerationError(RuntimeError):
    """Raised when simplified collision geometry cannot be generated."""


def _create_axis_aligned_box_mesh_from_bounds(
    bounds_minimum_meters: tuple[float, float, float],
    bounds_maximum_meters: tuple[float, float, float],
) -> tuple[np.ndarray, np.ndarray]:
    """Create a triangulated box matching part-local CAD bounds."""

    bounds_minimum_array_meters = np.asarray(
        bounds_minimum_meters,
        dtype=float,
    )

    bounds_maximum_array_meters = np.asarray(
        bounds_maximum_meters,
        dtype=float,
    )

    box_dimensions_meters = (
        bounds_maximum_array_meters
        - bounds_minimum_array_meters
    )

    if np.any(box_dimensions_meters <= 0.0):
        raise CollisionGeometryGenerationError(
            "Collision box requires positive extent "
            "along every coordinate axis"
        )

    minimum_x_meters, minimum_y_meters, minimum_z_meters = (
        bounds_minimum_array_meters
    )

    maximum_x_meters, maximum_y_meters, maximum_z_meters = (
        bounds_maximum_array_meters
    )

    collision_mesh_vertex_coordinates_meters = np.asarray(
        [
            [
                minimum_x_meters,
                minimum_y_meters,
                minimum_z_meters,
            ],
            [
                maximum_x_meters,
                minimum_y_meters,
                minimum_z_meters,
            ],
            [
                maximum_x_meters,
                maximum_y_meters,
                minimum_z_meters,
            ],
            [
                minimum_x_meters,
                maximum_y_meters,
                minimum_z_meters,
            ],
            [
                minimum_x_meters,
                minimum_y_meters,
                maximum_z_meters,
            ],
            [
                maximum_x_meters,
                minimum_y_meters,
                maximum_z_meters,
            ],
            [
                maximum_x_meters,
                maximum_y_meters,
                maximum_z_meters,
            ],
            [
                minimum_x_meters,
                maximum_y_meters,
                maximum_z_meters,
            ],
        ],
        dtype=float,
    )

    collision_mesh_triangle_vertex_indices = np.asarray(
        [
            [0, 1, 2],
            [0, 2, 3],
            [4, 6, 5],
            [4, 7, 6],
            [0, 4, 5],
            [0, 5, 1],
            [1, 5, 6],
            [1, 6, 2],
            [2, 6, 7],
            [2, 7, 3],
            [3, 7, 4],
            [3, 4, 0],
        ],
        dtype=int,
    )

    return (
        collision_mesh_vertex_coordinates_meters,
        collision_mesh_triangle_vertex_indices,
    )


def generate_axis_aligned_box_collision_meshes(
    cad_manifest: CADManifest,
    component_artifact_directory: str | Path,
) -> dict[str, str]:
    """Generate one part-local box collision mesh for every CAD part.

    Returns a mapping from LabClone CAD part identifier to the
    component-relative collision-mesh reference.
    """

    component_artifact_directory = Path(
        component_artifact_directory
    )

    collision_mesh_directory = (
        component_artifact_directory
        / "collision_meshes"
    )

    if (
        collision_mesh_directory.exists()
        and any(collision_mesh_directory.iterdir())
    ):
        raise CollisionGeometryGenerationError(
            "Collision mesh directory must be empty "
            "before generation"
        )

    collision_mesh_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    collision_mesh_reference_by_part_identifier: dict[
        str,
        str,
    ] = {}

    for cad_part_record in cad_manifest.parts:
        (
            collision_mesh_vertex_coordinates_meters,
            collision_mesh_triangle_vertex_indices,
        ) = _create_axis_aligned_box_mesh_from_bounds(
            cad_part_record.bounds_min,
            cad_part_record.bounds_max,
        )

        collision_mesh_relative_path = (
            Path("collision_meshes")
            / f"{cad_part_record.id}_collision.obj"
        )

        collision_mesh_absolute_path = (
            component_artifact_directory
            / collision_mesh_relative_path
        )

        write_obj(
            collision_mesh_absolute_path,
            collision_mesh_vertex_coordinates_meters,
            collision_mesh_triangle_vertex_indices,
        )

        collision_mesh_reference_by_part_identifier[
            cad_part_record.id
        ] = collision_mesh_relative_path.as_posix()

    return collision_mesh_reference_by_part_identifier