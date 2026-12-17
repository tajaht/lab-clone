"""Area-weighted sampling of triangulated part surfaces."""

from pathlib import Path

import numpy as np

from .mesh import read_obj


def sample_surface(
    mesh_path: str | Path,
    n: int,
    *,
    seed: int = 0,
) -> np.ndarray:

    """
    Return n part-local surface points in meters.

    Output shape: (n, 3).
    """

    if n <= 0:

        raise ValueError(
            "Sample count must be positive"
        )

    mesh_vertices, mesh_faces = read_obj(
        mesh_path
    )

    if not len(mesh_faces):

        raise ValueError(
            "Mesh has no faces"
        )

    triangle_vertices = (
        mesh_vertices[mesh_faces]
    )

    first_edges = (
        triangle_vertices[:, 1]
        - triangle_vertices[:, 0]
    )

    second_edges = (
        triangle_vertices[:, 2]
        - triangle_vertices[:, 0]
    )

    triangle_areas = (
        np.linalg.norm(
            np.cross(
                first_edges,
                second_edges,
            ),
            axis=1,
        )
        / 2
    )

    total_surface_area = triangle_areas.sum()

    if total_surface_area <= 0:

        raise ValueError(
            "Mesh has no positive surface area"
        )

    random_generator = np.random.default_rng(
        seed
    )

    selected_triangle_indices = (
        random_generator.choice(
            len(triangle_vertices),
            size=n,

            p=(
                triangle_areas
                / total_surface_area
            ),
        )
    )

    selected_triangles = (
        triangle_vertices[
            selected_triangle_indices
        ]
    )

    first_random_values, second_random_values = (
        random_generator.random((2, n))
    )

    square_root_values = np.sqrt(
        first_random_values
    )

    first_weights = (
        1 - square_root_values
    )

    second_weights = (
        square_root_values
        * (1 - second_random_values)
    )

    third_weights = (
        square_root_values
        * second_random_values
    )

    return (
        first_weights[:, None]
        * selected_triangles[:, 0]

        + second_weights[:, None]
        * selected_triangles[:, 1]

        + third_weights[:, None]
        * selected_triangles[:, 2]
    )