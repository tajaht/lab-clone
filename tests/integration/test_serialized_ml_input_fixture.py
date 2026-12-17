"""Regression test for the committed Track A → Track B ML fixture."""

from pathlib import Path

import numpy as np

from labclone.ml import (
    MLInputPackage,
)


LINEAR_SLIDER_ML_FIXTURE_DIRECTORY = Path(
    "tests/fixtures/"
    "ml_input_package/"
    "linear_slider"
)


def test_serialized_linear_slider_ml_input_fixture_loads():
    """Load the committed fixture through the shared ML contract."""

    ml_input_package = (
        MLInputPackage.load(
            LINEAR_SLIDER_ML_FIXTURE_DIRECTORY
        )
    )

    ml_input_manifest = (
        ml_input_package.manifest
    )

    assert (
        ml_input_manifest.component_id
        ==
        "cmp_ml_linear_slider_fixture"
    )

    assert (
        ml_input_manifest.part_ids
        ==
        [
            "part_0000",
            "part_0001",
        ]
    )

    assert (
        ml_input_manifest.point_count_per_part
        ==
        64
    )

    assert (
        ml_input_manifest.coordinate_frame
        ==
        "part_local"
    )

    assert (
        ml_input_manifest.transform_convention
        ==
        "part_local_to_component"
    )

    assert (
        ml_input_manifest.units
        ==
        "m"
    )

    assert (
        ml_input_manifest.sampling_seed
        ==
        42
    )

    assert (
        ml_input_package.points.shape
        ==
        (
            2,
            64,
            3,
        )
    )

    assert (
        ml_input_package.transforms.shape
        ==
        (
            2,
            4,
            4,
        )
    )

    assert (
        ml_input_package.adjacency.shape
        ==
        (
            2,
            2,
        )
    )

    assert (
        ml_input_package.points.dtype
        ==
        np.float32
    )

    assert (
        ml_input_package.transforms.dtype
        ==
        np.float32
    )

    assert (
        ml_input_package.adjacency.dtype
        ==
        np.uint8
    )

    expected_candidate_adjacency_matrix = (
        np.array(
            [
                [0, 1],
                [1, 0],
            ],
            dtype=np.uint8,
        )
    )

    np.testing.assert_array_equal(
        ml_input_package.adjacency,
        expected_candidate_adjacency_matrix,
    )

    np.testing.assert_array_equal(
        ml_input_package.adjacency,
        ml_input_package.adjacency.T,
    )

    np.testing.assert_array_equal(
        np.diag(
            ml_input_package.adjacency
        ),
        np.zeros(
            2,
            dtype=np.uint8,
        ),
    )


def test_serialized_linear_slider_fixture_preserves_index_mapping():
    """Verify manifest ordering matches points, transforms, and adjacency."""

    ml_input_package = (
        MLInputPackage.load(
            LINEAR_SLIDER_ML_FIXTURE_DIRECTORY
        )
    )

    assert (
        ml_input_package.manifest.part_ids[
            0
        ]
        ==
        "part_0000"
    )

    assert (
        ml_input_package.manifest.part_ids[
            1
        ]
        ==
        "part_0001"
    )

    np.testing.assert_allclose(
        ml_input_package.transforms[
            0
        ],
        np.eye(
            4,
            dtype=np.float32,
        ),
    )

    np.testing.assert_allclose(
        ml_input_package.transforms[
            1
        ][
            :3,
            3,
        ],
        np.array(
            [
                0.010,
                0.0,
                0.0,
            ],
            dtype=np.float32,
        ),
    )

    # Both point clouds remain in part-local coordinates.
    # The +10 mm carriage component translation therefore appears
    # only in transforms[1], not in points[1].
    assert np.max(
        np.abs(
            ml_input_package.points
        )
    ) <= 0.005001