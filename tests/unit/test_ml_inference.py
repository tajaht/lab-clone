from pathlib import Path

import numpy as np
import pytest
import torch

from labclone.ml.articulation import (
    PartPairArticulationClassifier,
)
from labclone.ml.contracts import (
    MLInputManifest,
    MLInputPackage,
)
from labclone.ml.inference import (
    LoadedArticulationClassifier,
    enumerate_candidate_part_index_pairs,
    normalize_candidate_part_pair_point_clouds,
    predict_articulation_from_ml_input_package,
    transform_part_local_points_to_component_coordinates,
)


def create_two_part_ml_input_package(
    adjacency_matrix: np.ndarray | None = None,
) -> MLInputPackage:
    """Create a small contract-valid MLInputPackage."""

    points_per_part = 64

    random_generator = np.random.default_rng(
        1234
    )

    part_point_clouds = random_generator.normal(
        size=(
            2,
            points_per_part,
            3,
        )
    ).astype(
        np.float32
    )

    part_transforms = np.repeat(
        np.eye(
            4,
            dtype=np.float32,
        )[None, :, :],
        repeats=2,
        axis=0,
    )

    part_transforms[
        1,
        :3,
        3,
    ] = np.asarray(
        [
            0.5,
            0.0,
            0.0,
        ],
        dtype=np.float32,
    )

    if adjacency_matrix is None:
        adjacency_matrix = np.asarray(
            [
                [0, 1],
                [1, 0],
            ],
            dtype=np.uint8,
        )

    ml_input_manifest = MLInputManifest(
        component_id="cmp_test_001",
        part_ids=[
            "base",
            "carriage",
        ],
        point_count_per_part=(
            points_per_part
        ),
        adjacency_threshold_m=0.1,
        sampling_seed=1234,
    )

    return MLInputPackage(
        root_directory=Path("."),
        manifest=ml_input_manifest,
        points=part_point_clouds,
        transforms=part_transforms,
        adjacency=adjacency_matrix,
    )


def test_part_local_points_transform_to_component_coordinates():
    part_local_point_cloud = np.asarray(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float32,
    )

    part_local_to_component_transform = (
        np.asarray(
            [
                [0.0, -1.0, 0.0, 2.0],
                [1.0, 0.0, 0.0, 3.0],
                [0.0, 0.0, 1.0, 4.0],
                [0.0, 0.0, 0.0, 1.0],
            ],
            dtype=np.float32,
        )
    )

    component_frame_point_cloud = (
        transform_part_local_points_to_component_coordinates(
            part_local_point_cloud=(
                part_local_point_cloud
            ),
            part_local_to_component_transform=(
                part_local_to_component_transform
            ),
        )
    )

    expected_component_frame_point_cloud = (
        np.asarray(
            [
                [2.0, 4.0, 4.0],
                [1.0, 3.0, 4.0],
            ],
            dtype=np.float32,
        )
    )

    assert np.allclose(
        component_frame_point_cloud,
        expected_component_frame_point_cloud,
    )


def test_candidate_part_pair_normalization_centers_and_scales_pair():
    first_part_point_cloud = np.asarray(
        [
            [-2.0, 0.0, 0.0],
            [-1.0, 0.0, 0.0],
        ],
        dtype=np.float32,
    )

    second_part_point_cloud = np.asarray(
        [
            [1.0, 0.0, 0.0],
            [2.0, 0.0, 0.0],
        ],
        dtype=np.float32,
    )

    (
        normalized_first_part_point_cloud,
        normalized_second_part_point_cloud,
    ) = normalize_candidate_part_pair_point_clouds(
        first_part_point_cloud_component_frame=(
            first_part_point_cloud
        ),
        second_part_point_cloud_component_frame=(
            second_part_point_cloud
        ),
    )

    normalized_combined_part_point_cloud = (
        np.concatenate(
            (
                normalized_first_part_point_cloud,
                normalized_second_part_point_cloud,
            ),
            axis=0,
        )
    )

    assert np.allclose(
        normalized_combined_part_point_cloud.mean(
            axis=0
        ),
        np.zeros(3),
        atol=1.0e-6,
    )

    assert np.isclose(
        np.linalg.norm(
            normalized_combined_part_point_cloud,
            axis=1,
        ).max(),
        1.0,
        atol=1.0e-6,
    )


def test_candidate_pair_enumeration_does_not_duplicate_symmetric_edge():
    ml_input_package = (
        create_two_part_ml_input_package()
    )

    candidate_part_index_pairs = (
        enumerate_candidate_part_index_pairs(
            ml_input_package
        )
    )

    assert candidate_part_index_pairs == [
        (0, 1)
    ]


def test_candidate_pair_enumeration_requires_adjacency():
    ml_input_package = (
        create_two_part_ml_input_package()
    )

    ml_input_package.adjacency = None

    with pytest.raises(
        ValueError,
        match="does not contain adjacency",
    ):
        enumerate_candidate_part_index_pairs(
            ml_input_package
        )


def test_ml_input_package_produces_articulation_prediction_set():
    ml_input_package = (
        create_two_part_ml_input_package()
    )

    articulation_classifier = (
        PartPairArticulationClassifier()
    )

    for trainable_parameter in (
        articulation_classifier.parameters()
    ):
        torch.nn.init.zeros_(
            trainable_parameter
        )

    final_classification_layer = (
        articulation_classifier
        .joint_type_classification_head[-1]
    )

    final_classification_layer.bias.data[
        1
    ] = 10.0

    articulation_classifier.eval()

    loaded_articulation_classifier = (
        LoadedArticulationClassifier(
            articulation_classifier=(
                articulation_classifier
            ),
            model_name=(
                "test_articulation_classifier"
            ),
            checkpoint_path=Path(
                "test_checkpoint.pt"
            ),
            completed_epoch_number=1,
            checkpoint_validation_accuracy=1.0,
            git_commit_hash="test_git_commit",
        )
    )

    articulation_prediction_set = (
        predict_articulation_from_ml_input_package(
            ml_input_package=(
                ml_input_package
            ),
            loaded_articulation_classifier=(
                loaded_articulation_classifier
            ),
        )
    )

    assert (
        articulation_prediction_set.component_id
        == "cmp_test_001"
    )

    assert (
        len(
            articulation_prediction_set.predictions
        )
        == 1
    )

    articulation_prediction = (
        articulation_prediction_set.predictions[
            0
        ]
    )

    assert (
        articulation_prediction.parent_part
        == "base"
    )

    assert (
        articulation_prediction.child_part
        == "carriage"
    )

    assert (
        articulation_prediction.joint_type
        == "prismatic"
    )

    assert articulation_prediction.axis is None

    assert (
        articulation_prediction.confidence
        > 0.99
    )

    assert (
        articulation_prediction.model_name
        == "test_articulation_classifier"
    )

    assert (
        articulation_prediction.checkpoint
        == "test_checkpoint.pt"
    )