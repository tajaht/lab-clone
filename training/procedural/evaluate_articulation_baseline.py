"""Evaluate B2/B3 articulation classification on unseen procedural samples."""

from __future__ import annotations

import argparse

import torch
from torch.utils.data import DataLoader

from labclone.ml.dataset import (
    ProceduralArticulationDataset,
)
from labclone.ml.inference import (
    load_articulation_classifier_checkpoint,
)


HELD_OUT_RANDOM_SEED = 191729
JOINT_TYPE_CLASS_COUNT = 3


def parse_command_line_arguments() -> argparse.Namespace:
    command_line_parser = argparse.ArgumentParser(
        description=(
            "Evaluate ordered B2 and bidirectional "
            "B3 articulation inference."
        )
    )

    command_line_parser.add_argument(
        "--checkpoint",
        default=(
            "checkpoints/"
            "articulation_baseline_symmetric_v002_best.pt"
        ),
    )

    command_line_parser.add_argument(
        "--samples",
        type=int,
        default=600,
    )

    command_line_parser.add_argument(
        "--points-per-part",
        type=int,
        default=512,
    )

    command_line_parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
    )

    return command_line_parser.parse_args()


def create_empty_confusion_matrix() -> list[list[int]]:
    return [
        [
            0
            for _ in range(
                JOINT_TYPE_CLASS_COUNT
            )
        ]
        for _ in range(
            JOINT_TYPE_CLASS_COUNT
        )
    ]


def update_confusion_matrix(
    confusion_matrix: list[list[int]],
    ground_truth_joint_type_indices: torch.Tensor,
    predicted_joint_type_indices: torch.Tensor,
) -> None:
    for (
        ground_truth_joint_type_index,
        predicted_joint_type_index,
    ) in zip(
        ground_truth_joint_type_indices.tolist(),
        predicted_joint_type_indices.tolist(),
    ):
        confusion_matrix[
            ground_truth_joint_type_index
        ][
            predicted_joint_type_index
        ] += 1


def main() -> None:
    command_line_arguments = (
        parse_command_line_arguments()
    )

    loaded_articulation_classifier = (
        load_articulation_classifier_checkpoint(
            checkpoint_path=(
                command_line_arguments.checkpoint
            )
        )
    )

    articulation_classifier = (
        loaded_articulation_classifier
        .articulation_classifier
    )

    inference_device = next(
        articulation_classifier.parameters()
    ).device

    held_out_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=(
                command_line_arguments.samples
            ),
            points_per_part=(
                command_line_arguments
                .points_per_part
            ),
            random_seed=(
                HELD_OUT_RANDOM_SEED
            ),
        )
    )

    held_out_data_loader = DataLoader(
        held_out_articulation_dataset,
        batch_size=(
            command_line_arguments.batch_size
        ),
        shuffle=False,
        num_workers=0,
        pin_memory=(
            inference_device.type == "cuda"
        ),
    )

    ordered_correct_prediction_count = 0
    bidirectional_correct_prediction_count = 0
    processed_sample_count = 0

    ordered_confusion_matrix = (
        create_empty_confusion_matrix()
    )

    bidirectional_confusion_matrix = (
        create_empty_confusion_matrix()
    )

    articulation_classifier.eval()

    with torch.inference_mode():
        for articulation_batch in (
            held_out_data_loader
        ):
            parent_part_point_cloud_batch = (
                articulation_batch[
                    "parent_part_point_cloud"
                ].to(
                    inference_device,
                    non_blocking=True,
                )
            )

            child_part_point_cloud_batch = (
                articulation_batch[
                    "child_part_point_cloud"
                ].to(
                    inference_device,
                    non_blocking=True,
                )
            )

            ground_truth_joint_type_indices = (
                articulation_batch[
                    "ground_truth_joint_type_index"
                ].to(
                    inference_device,
                    non_blocking=True,
                )
            )

            ordered_joint_type_logits = (
                articulation_classifier(
                    parent_part_point_cloud_batch,
                    child_part_point_cloud_batch,
                )
            )

            reversed_joint_type_logits = (
                articulation_classifier(
                    child_part_point_cloud_batch,
                    parent_part_point_cloud_batch,
                )
            )

            ordered_joint_type_probabilities = (
                torch.softmax(
                    ordered_joint_type_logits,
                    dim=1,
                )
            )

            reversed_joint_type_probabilities = (
                torch.softmax(
                    reversed_joint_type_logits,
                    dim=1,
                )
            )

            bidirectional_joint_type_probabilities = (
                (
                    ordered_joint_type_probabilities
                    + reversed_joint_type_probabilities
                )
                / 2.0
            )

            ordered_predicted_joint_type_indices = (
                torch.argmax(
                    ordered_joint_type_probabilities,
                    dim=1,
                )
            )

            bidirectional_predicted_joint_type_indices = (
                torch.argmax(
                    bidirectional_joint_type_probabilities,
                    dim=1,
                )
            )

            ordered_correct_prediction_count += int(
                (
                    ordered_predicted_joint_type_indices
                    == ground_truth_joint_type_indices
                )
                .sum()
                .item()
            )

            bidirectional_correct_prediction_count += int(
                (
                    bidirectional_predicted_joint_type_indices
                    == ground_truth_joint_type_indices
                )
                .sum()
                .item()
            )

            current_batch_size = int(
                ground_truth_joint_type_indices.shape[
                    0
                ]
            )

            processed_sample_count += (
                current_batch_size
            )

            update_confusion_matrix(
                confusion_matrix=(
                    ordered_confusion_matrix
                ),
                ground_truth_joint_type_indices=(
                    ground_truth_joint_type_indices
                ),
                predicted_joint_type_indices=(
                    ordered_predicted_joint_type_indices
                ),
            )

            update_confusion_matrix(
                confusion_matrix=(
                    bidirectional_confusion_matrix
                ),
                ground_truth_joint_type_indices=(
                    ground_truth_joint_type_indices
                ),
                predicted_joint_type_indices=(
                    bidirectional_predicted_joint_type_indices
                ),
            )

    ordered_held_out_accuracy = (
        ordered_correct_prediction_count
        / processed_sample_count
    )

    bidirectional_held_out_accuracy = (
        bidirectional_correct_prediction_count
        / processed_sample_count
    )

    print(
        "Checkpoint:",
        loaded_articulation_classifier
        .checkpoint_path,
    )

    print(
        "Checkpoint training commit:",
        loaded_articulation_classifier
        .git_commit_hash,
    )

    print(
        "Checkpoint validation accuracy:",
        f"{loaded_articulation_classifier.checkpoint_validation_accuracy:.4f}",
    )

    print(
        "Held-out sample count:",
        processed_sample_count,
    )

    print()

    print(
        "Ordered B2 held-out accuracy:",
        f"{ordered_held_out_accuracy:.4f}",
    )

    print(
        "Bidirectional B3 held-out accuracy:",
        f"{bidirectional_held_out_accuracy:.4f}",
    )

    print()

    print("Ordered B2 confusion matrix:")

    for confusion_matrix_row in (
        ordered_confusion_matrix
    ):
        print(confusion_matrix_row)

    print()

    print(
        "Bidirectional B3 confusion matrix:"
    )

    for confusion_matrix_row in (
        bidirectional_confusion_matrix
    ):
        print(confusion_matrix_row)


if __name__ == "__main__":
    main()