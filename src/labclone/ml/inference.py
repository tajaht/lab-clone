"""Inference utilities for LabClone mechanical articulation prediction."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch

from labclone.ml.articulation import (
    PartPairArticulationClassifier,
)
from labclone.ml.contracts import (
    ArticulationPrediction,
    ArticulationPredictionSet,
    MLInputPackage,
)
from labclone.ml.dataset import (
    JOINT_TYPE_NAME_BY_INDEX,
)


@dataclass(frozen=True)
class LoadedArticulationClassifier:
    """Loaded articulation classifier with checkpoint provenance."""

    articulation_classifier: PartPairArticulationClassifier

    model_name: str
    checkpoint_path: Path

    completed_epoch_number: int
    checkpoint_validation_accuracy: float

    git_commit_hash: str


def determine_inference_device() -> torch.device:
    """Use the Jetson GPU when available, otherwise use the CPU."""

    if torch.cuda.is_available():
        return torch.device("cuda")

    return torch.device("cpu")


def load_articulation_classifier_checkpoint(
    checkpoint_path: str | Path,
    inference_device: torch.device | None = None,
) -> LoadedArticulationClassifier:
    """
    Load the supervised B2 articulation classifier.

    The current B2 checkpoint was trained using the default
    PartPairArticulationClassifier architecture.

    Only load checkpoints produced locally by LabClone. PyTorch
    checkpoint loading uses Python pickle for non-tensor metadata.
    """

    resolved_checkpoint_path = Path(
        checkpoint_path
    )

    if not resolved_checkpoint_path.exists():
        raise FileNotFoundError(
            "Articulation checkpoint does not exist: "
            f"{resolved_checkpoint_path}"
        )

    if inference_device is None:
        inference_device = (
            determine_inference_device()
        )

    checkpoint_document = torch.load(
        resolved_checkpoint_path,
        map_location=inference_device,
        weights_only=False,
    )

    if "model_state_dict" not in checkpoint_document:
        raise ValueError(
            "Checkpoint does not contain "
            "'model_state_dict'."
        )

    articulation_classifier = (
        PartPairArticulationClassifier()
    )

    articulation_classifier.load_state_dict(
        checkpoint_document[
            "model_state_dict"
        ]
    )

    articulation_classifier.to(
        inference_device
    )

    articulation_classifier.eval()

    return LoadedArticulationClassifier(
        articulation_classifier=(
            articulation_classifier
        ),
        model_name=str(
            checkpoint_document.get(
                "model_name",
                "articulation_baseline_v001",
            )
        ),
        checkpoint_path=(
            resolved_checkpoint_path
        ),
        completed_epoch_number=int(
            checkpoint_document.get(
                "completed_epoch_number",
                -1,
            )
        ),
        checkpoint_validation_accuracy=float(
            checkpoint_document.get(
                "validation_accuracy",
                float("nan"),
            )
        ),
        git_commit_hash=str(
            checkpoint_document.get(
                "git_commit_hash",
                "unknown",
            )
        ),
    )


def transform_part_local_points_to_component_coordinates(
    part_local_point_cloud: np.ndarray,
    part_local_to_component_transform: np.ndarray,
) -> np.ndarray:
    """
    Transform one Track A point cloud into component coordinates.

    Track A contract:

        points:
            part-local XYZ coordinates, meters

        transform:
            part-local -> component frame
    """

    part_local_point_cloud = np.asarray(
        part_local_point_cloud
    )

    part_local_to_component_transform = np.asarray(
        part_local_to_component_transform
    )

    if (
        part_local_point_cloud.ndim != 2
        or part_local_point_cloud.shape[1] != 3
    ):
        raise ValueError(
            "part_local_point_cloud must have shape "
            "[points_per_part, 3]."
        )

    if (
        part_local_to_component_transform.shape
        != (4, 4)
    ):
        raise ValueError(
            "part_local_to_component_transform must "
            "have shape [4, 4]."
        )

    part_rotation_component_frame = (
        part_local_to_component_transform[
            :3,
            :3,
        ]
    )

    part_translation_component_frame = (
        part_local_to_component_transform[
            :3,
            3,
        ]
    )

    component_frame_point_cloud = (
        part_rotation_component_frame
        @ part_local_point_cloud.T
    ).T

    component_frame_point_cloud += (
        part_translation_component_frame
    )

    return np.ascontiguousarray(
        component_frame_point_cloud,
        dtype=np.float32,
    )


def normalize_candidate_part_pair_point_clouds(
    first_part_point_cloud_component_frame: np.ndarray,
    second_part_point_cloud_component_frame: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Apply the same pair-level normalization used during B2 training.

    Both candidate parts are centered and scaled together so their
    relative position and orientation remain represented.
    """

    first_part_point_cloud_component_frame = (
        np.asarray(
            first_part_point_cloud_component_frame,
            dtype=np.float32,
        )
    )

    second_part_point_cloud_component_frame = (
        np.asarray(
            second_part_point_cloud_component_frame,
            dtype=np.float32,
        )
    )

    combined_part_point_cloud = np.concatenate(
        (
            first_part_point_cloud_component_frame,
            second_part_point_cloud_component_frame,
        ),
        axis=0,
    )

    combined_point_cloud_centroid = (
        combined_part_point_cloud.mean(
            axis=0,
            keepdims=True,
        )
    )

    centered_first_part_point_cloud = (
        first_part_point_cloud_component_frame
        - combined_point_cloud_centroid
    )

    centered_second_part_point_cloud = (
        second_part_point_cloud_component_frame
        - combined_point_cloud_centroid
    )

    centered_combined_part_point_cloud = (
        np.concatenate(
            (
                centered_first_part_point_cloud,
                centered_second_part_point_cloud,
            ),
            axis=0,
        )
    )

    maximum_point_radius = float(
        np.linalg.norm(
            centered_combined_part_point_cloud,
            axis=1,
        ).max()
    )

    if maximum_point_radius <= 1.0e-12:
        raise ValueError(
            "Cannot normalize a degenerate "
            "candidate part pair."
        )

    normalized_first_part_point_cloud = (
        centered_first_part_point_cloud
        / maximum_point_radius
    )

    normalized_second_part_point_cloud = (
        centered_second_part_point_cloud
        / maximum_point_radius
    )

    return (
        np.ascontiguousarray(
            normalized_first_part_point_cloud,
            dtype=np.float32,
        ),
        np.ascontiguousarray(
            normalized_second_part_point_cloud,
            dtype=np.float32,
        ),
    )


def enumerate_candidate_part_index_pairs(
    ml_input_package: MLInputPackage,
) -> list[tuple[int, int]]:
    """
    Enumerate each symmetric Track A adjacency edge once.

    Adjacency means only that two parts are candidate geometric
    neighbors. It does not imply an accepted joint or direction.
    """

    if ml_input_package.adjacency is None:
        raise ValueError(
            "MLInputPackage does not contain adjacency. "
            "Candidate relationships cannot be enumerated."
        )

    part_count = len(
        ml_input_package.manifest.part_ids
    )

    candidate_part_index_pairs: list[
        tuple[int, int]
    ] = []

    for first_part_index in range(
        part_count
    ):
        for second_part_index in range(
            first_part_index + 1,
            part_count,
        ):
            is_candidate_relationship = bool(
                ml_input_package.adjacency[
                    first_part_index,
                    second_part_index,
                ]
            )

            if is_candidate_relationship:
                candidate_part_index_pairs.append(
                    (
                        first_part_index,
                        second_part_index,
                    )
                )

    return candidate_part_index_pairs


def calculate_bidirectional_joint_type_probabilities(
    articulation_classifier: (
        PartPairArticulationClassifier
    ),
    first_part_point_cloud: np.ndarray,
    second_part_point_cloud: np.ndarray,
) -> torch.Tensor:
    """
    Classify an unordered candidate pair.

    B2 was trained with ordered parent/child inputs, while Track A
    adjacency provides no mechanical direction. Therefore inference
    is run in both orders and probabilities are averaged.

    Returned shape:
        [joint_type_class_count]
    """

    inference_device = next(
        articulation_classifier.parameters()
    ).device

    first_part_point_cloud_batch = (
        torch.from_numpy(
            first_part_point_cloud
        )
        .unsqueeze(0)
        .to(
            inference_device,
            dtype=torch.float32,
        )
    )

    second_part_point_cloud_batch = (
        torch.from_numpy(
            second_part_point_cloud
        )
        .unsqueeze(0)
        .to(
            inference_device,
            dtype=torch.float32,
        )
    )

    articulation_classifier.eval()

    with torch.inference_mode():
        first_to_second_joint_type_logits = (
            articulation_classifier(
                first_part_point_cloud_batch,
                second_part_point_cloud_batch,
            )
        )

        second_to_first_joint_type_logits = (
            articulation_classifier(
                second_part_point_cloud_batch,
                first_part_point_cloud_batch,
            )
        )

        first_to_second_joint_type_probabilities = (
            torch.softmax(
                first_to_second_joint_type_logits,
                dim=1,
            )
        )

        second_to_first_joint_type_probabilities = (
            torch.softmax(
                second_to_first_joint_type_logits,
                dim=1,
            )
        )

        averaged_joint_type_probabilities = (
            (
                first_to_second_joint_type_probabilities
                + second_to_first_joint_type_probabilities
            )
            / 2.0
        )

    return (
        averaged_joint_type_probabilities[
            0
        ]
        .detach()
        .cpu()
    )


def predict_candidate_part_pair_joint_type(
    articulation_classifier: (
        PartPairArticulationClassifier
    ),
    first_part_point_cloud: np.ndarray,
    second_part_point_cloud: np.ndarray,
) -> tuple[str, float]:
    """Return predicted joint type and classifier confidence."""

    averaged_joint_type_probabilities = (
        calculate_bidirectional_joint_type_probabilities(
            articulation_classifier=(
                articulation_classifier
            ),
            first_part_point_cloud=(
                first_part_point_cloud
            ),
            second_part_point_cloud=(
                second_part_point_cloud
            ),
        )
    )

    predicted_joint_type_index = int(
        torch.argmax(
            averaged_joint_type_probabilities
        ).item()
    )

    prediction_confidence = float(
        averaged_joint_type_probabilities[
            predicted_joint_type_index
        ].item()
    )

    predicted_joint_type = (
        JOINT_TYPE_NAME_BY_INDEX[
            predicted_joint_type_index
        ]
    )

    return (
        predicted_joint_type,
        prediction_confidence,
    )


def predict_articulation_from_ml_input_package(
    ml_input_package: MLInputPackage,
    loaded_articulation_classifier: (
        LoadedArticulationClassifier
    ),
) -> ArticulationPredictionSet:
    """
    Predict articulation for every Track A candidate relationship.

    Important B3 limitation:
        Track A adjacency is unordered.

        Therefore the current parent_part and child_part fields use
        deterministic manifest ordering only. They must NOT be
        interpreted as inferred mechanical hierarchy.

    Joint axis remains None during B3.
    """

    candidate_part_index_pairs = (
        enumerate_candidate_part_index_pairs(
            ml_input_package
        )
    )

    articulation_predictions: list[
        ArticulationPrediction
    ] = []

    for (
        first_part_index,
        second_part_index,
    ) in candidate_part_index_pairs:
        first_part_identifier = (
            ml_input_package.manifest.part_ids[
                first_part_index
            ]
        )

        second_part_identifier = (
            ml_input_package.manifest.part_ids[
                second_part_index
            ]
        )

        first_part_point_cloud_component_frame = (
            transform_part_local_points_to_component_coordinates(
                part_local_point_cloud=(
                    ml_input_package.points[
                        first_part_index
                    ]
                ),
                part_local_to_component_transform=(
                    ml_input_package.transforms[
                        first_part_index
                    ]
                ),
            )
        )

        second_part_point_cloud_component_frame = (
            transform_part_local_points_to_component_coordinates(
                part_local_point_cloud=(
                    ml_input_package.points[
                        second_part_index
                    ]
                ),
                part_local_to_component_transform=(
                    ml_input_package.transforms[
                        second_part_index
                    ]
                ),
            )
        )

        (
            normalized_first_part_point_cloud,
            normalized_second_part_point_cloud,
        ) = normalize_candidate_part_pair_point_clouds(
            first_part_point_cloud_component_frame=(
                first_part_point_cloud_component_frame
            ),
            second_part_point_cloud_component_frame=(
                second_part_point_cloud_component_frame
            ),
        )

        (
            predicted_joint_type,
            prediction_confidence,
        ) = predict_candidate_part_pair_joint_type(
            articulation_classifier=(
                loaded_articulation_classifier
                .articulation_classifier
            ),
            first_part_point_cloud=(
                normalized_first_part_point_cloud
            ),
            second_part_point_cloud=(
                normalized_second_part_point_cloud
            ),
        )

        articulation_predictions.append(
            ArticulationPrediction(
                parent_part=(
                    first_part_identifier
                ),
                child_part=(
                    second_part_identifier
                ),
                joint_type=(
                    predicted_joint_type
                ),
                axis=None,
                confidence=(
                    prediction_confidence
                ),
                model_name=(
                    loaded_articulation_classifier
                    .model_name
                ),
                checkpoint=(
                    loaded_articulation_classifier
                    .checkpoint_path.name
                ),
            )
        )

    return ArticulationPredictionSet(
        component_id=(
            ml_input_package.manifest.component_id
        ),
        predictions=(
            articulation_predictions
        ),
    )