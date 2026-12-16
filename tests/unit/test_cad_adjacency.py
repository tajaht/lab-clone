import numpy as np

from labclone.cad.adjacency import (
    build_candidate_adjacency,
)

from labclone.cad.assembly import (
    CADPart,
)

from labclone.core import Transform


def make_test_part(
    part_id: str,
    translation_x_m: float,
) -> CADPart:

    return CADPart(
        id=part_id,
        name=part_id,
        assembly_path=[part_id],

        source_transform=Transform(),

        normalized_transform=Transform(
            translation=(
                translation_x_m,
                0.0,
                0.0,
            )
        ),

        bounds_min=(
            -0.005,
            -0.005,
            -0.005,
        ),

        bounds_max=(
            0.005,
            0.005,
            0.005,
        ),

        visual_mesh=(
            f"meshes/{part_id}.obj"
        ),
    )


def test_touching_parts_are_adjacent():

    first_part = make_test_part(
        "first",
        0.0,
    )

    second_part = make_test_part(
        "second",
        0.010,
    )

    adjacency_matrix = (
        build_candidate_adjacency(
            [
                first_part,
                second_part,
            ],
            proximity_threshold_m=0.0,
        )
    )

    assert np.array_equal(
        adjacency_matrix,
        np.asarray(
            [
                [0, 1],
                [1, 0],
            ],
            dtype=np.uint8,
        ),
    )


def test_separated_parts_respect_threshold():

    first_part = make_test_part(
        "first",
        0.0,
    )

    second_part = make_test_part(
        "second",
        0.012,
    )

    disconnected_adjacency = (
        build_candidate_adjacency(
            [
                first_part,
                second_part,
            ],
            proximity_threshold_m=0.001,
        )
    )

    connected_adjacency = (
        build_candidate_adjacency(
            [
                first_part,
                second_part,
            ],
            proximity_threshold_m=0.002,
        )
    )

    assert disconnected_adjacency[
        0, 1
    ] == 0

    assert connected_adjacency[
        0, 1
    ] == 1


def test_adjacency_is_symmetric():

    parts = [
        make_test_part(
            "part_1",
            0.0,
        ),
        make_test_part(
            "part_2",
            0.010,
        ),
        make_test_part(
            "part_3",
            0.050,
        ),
    ]

    adjacency_matrix = (
        build_candidate_adjacency(
            parts,
            proximity_threshold_m=0.0,
        )
    )

    assert np.array_equal(
        adjacency_matrix,
        adjacency_matrix.T,
    )

    assert np.all(
        np.diag(adjacency_matrix) == 0
    )