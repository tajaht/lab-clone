"""Candidate geometric adjacency for LabClone CAD assemblies.

Adjacency represents possible part relationships for downstream
mechanical interpretation. It does not represent known joints.
"""

from __future__ import annotations

import numpy as np

from labclone.cad.assembly import CADPart


def _bounding_box_corners(
    bounds_minimum: tuple[float, float, float],
    bounds_maximum: tuple[float, float, float],
) -> np.ndarray:
    """Return the eight corners of an axis-aligned bounding box."""

    minimum_x, minimum_y, minimum_z = bounds_minimum
    maximum_x, maximum_y, maximum_z = bounds_maximum

    return np.asarray(
        [
            [minimum_x, minimum_y, minimum_z],
            [minimum_x, minimum_y, maximum_z],
            [minimum_x, maximum_y, minimum_z],
            [minimum_x, maximum_y, maximum_z],
            [maximum_x, minimum_y, minimum_z],
            [maximum_x, minimum_y, maximum_z],
            [maximum_x, maximum_y, minimum_z],
            [maximum_x, maximum_y, maximum_z],
        ],
        dtype=float,
    )


def component_space_bounds(
    cad_part: CADPart,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute a component-frame AABB for one CAD part."""

    part_local_corners = _bounding_box_corners(
        cad_part.bounds_min,
        cad_part.bounds_max,
    )

    component_space_corners = (
        cad_part.normalized_transform.apply(
            part_local_corners
        )
    )

    return (
        component_space_corners.min(axis=0),
        component_space_corners.max(axis=0),
    )


def axis_aligned_bounding_box_distance(
    first_minimum: np.ndarray,
    first_maximum: np.ndarray,
    second_minimum: np.ndarray,
    second_maximum: np.ndarray,
) -> float:
    """Return the minimum Euclidean gap between two AABBs."""

    separation_by_axis = np.maximum(
        0.0,
        np.maximum(
            first_minimum - second_maximum,
            second_minimum - first_maximum,
        ),
    )

    return float(
        np.linalg.norm(separation_by_axis)
    )


def build_candidate_adjacency(
    cad_parts: list[CADPart],
    *,
    proximity_threshold_m: float = 1e-3,
) -> np.ndarray:
    """Build an undirected candidate part-relation graph.

    Two parts are connected when the minimum distance between
    their component-space axis-aligned bounding boxes is no
    greater than ``proximity_threshold_m``.

    The diagonal is always zero.

    This graph is intended to identify candidate mechanical
    relationships. It must not be interpreted as ground-truth
    articulation.
    """

    if proximity_threshold_m < 0:
        raise ValueError(
            "proximity_threshold_m cannot be negative"
        )

    number_of_parts = len(cad_parts)

    adjacency_matrix = np.zeros(
        (number_of_parts, number_of_parts),
        dtype=np.uint8,
    )

    component_bounds = [
        component_space_bounds(cad_part)
        for cad_part in cad_parts
    ]

    for first_part_index in range(number_of_parts):

        first_minimum, first_maximum = (
            component_bounds[first_part_index]
        )

        for second_part_index in range(
            first_part_index + 1,
            number_of_parts,
        ):

            second_minimum, second_maximum = (
                component_bounds[
                    second_part_index
                ]
            )

            bounding_box_distance = (
                axis_aligned_bounding_box_distance(
                    first_minimum,
                    first_maximum,
                    second_minimum,
                    second_maximum,
                )
            )

            if (
                bounding_box_distance
                <= proximity_threshold_m
            ):
                adjacency_matrix[
                    first_part_index,
                    second_part_index,
                ] = 1

                adjacency_matrix[
                    second_part_index,
                    first_part_index,
                ] = 1

    return adjacency_matrix