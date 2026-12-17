"""Train LabClone's supervised procedural articulation baseline."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import subprocess

import torch
from torch import nn
from torch.optim import AdamW
from torch.utils.data import DataLoader

from labclone.ml.articulation import (
    PartPairArticulationClassifier,
)
from labclone.ml.dataset import (
    JOINT_TYPE_NAME_BY_INDEX,
    ProceduralArticulationDataset,
)


@dataclass(frozen=True)
class ArticulationBaselineTrainingConfiguration:
    """Configuration for the first supervised LabClone ML baseline."""

    training_sample_count: int = 1200
    validation_sample_count: int = 300

    points_per_part: int = 512
    batch_size: int = 32

    epoch_count: int = 15

    learning_rate: float = 1.0e-3
    weight_decay: float = 1.0e-4

    training_random_seed: int = 1729
    validation_random_seed: int = 91729
    torch_random_seed: int = 1729

    best_checkpoint_path: str = (
        "checkpoints/"
        "articulation_baseline_symmetric_v002_best.pt"
    )

    latest_checkpoint_path: str = (
        "checkpoints/"
        "articulation_baseline_symmetric_v002_latest.pt"
    )

    training_history_path: str = (
        "workspace/ml_training/"
        "articulation_baseline_symmetric_v002/"
        "history.json"
    )


def parse_command_line_arguments() -> argparse.Namespace:
    command_line_parser = argparse.ArgumentParser(
        description=(
            "Train the procedural LabClone articulation "
            "classification baseline."
        )
    )

    command_line_parser.add_argument(
        "--epochs",
        type=int,
        default=15,
    )

    command_line_parser.add_argument(
        "--training-samples",
        type=int,
        default=1200,
    )

    command_line_parser.add_argument(
        "--validation-samples",
        type=int,
        default=300,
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


def determine_training_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")

    return torch.device("cpu")


def get_current_git_commit_hash() -> str:
    try:
        git_commit_process = subprocess.run(
            [
                "git",
                "rev-parse",
                "HEAD",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        return git_commit_process.stdout.strip()

    except (
        subprocess.CalledProcessError,
        FileNotFoundError,
    ):
        return "unknown"


def create_data_loader(
    articulation_dataset: ProceduralArticulationDataset,
    batch_size: int,
    should_shuffle: bool,
    should_pin_memory: bool,
) -> DataLoader:
    return DataLoader(
        articulation_dataset,
        batch_size=batch_size,
        shuffle=should_shuffle,
        num_workers=0,
        pin_memory=should_pin_memory,
    )


def train_one_epoch(
    articulation_classifier: PartPairArticulationClassifier,
    training_data_loader: DataLoader,
    optimizer: AdamW,
    classification_loss_function: nn.Module,
    training_device: torch.device,
) -> tuple[float, float]:
    articulation_classifier.train()

    total_training_loss = 0.0
    correctly_classified_sample_count = 0
    processed_sample_count = 0

    for articulation_batch in training_data_loader:
        parent_part_point_cloud_batch = articulation_batch[
            "parent_part_point_cloud"
        ].to(
            training_device,
            non_blocking=True,
        )

        child_part_point_cloud_batch = articulation_batch[
            "child_part_point_cloud"
        ].to(
            training_device,
            non_blocking=True,
        )

        ground_truth_joint_type_indices = articulation_batch[
            "ground_truth_joint_type_index"
        ].to(
            training_device,
            non_blocking=True,
        )

        optimizer.zero_grad(
            set_to_none=True
        )

        joint_type_logits = articulation_classifier(
            parent_part_point_cloud_batch,
            child_part_point_cloud_batch,
        )

        joint_type_classification_loss = (
            classification_loss_function(
                joint_type_logits,
                ground_truth_joint_type_indices,
            )
        )

        joint_type_classification_loss.backward()

        optimizer.step()

        current_batch_size = (
            ground_truth_joint_type_indices.shape[0]
        )

        total_training_loss += (
            joint_type_classification_loss.item()
            * current_batch_size
        )

        predicted_joint_type_indices = torch.argmax(
            joint_type_logits,
            dim=1,
        )

        correctly_classified_sample_count += int(
            (
                predicted_joint_type_indices
                == ground_truth_joint_type_indices
            )
            .sum()
            .item()
        )

        processed_sample_count += (
            current_batch_size
        )

    mean_training_loss = (
        total_training_loss
        / processed_sample_count
    )

    training_accuracy = (
        correctly_classified_sample_count
        / processed_sample_count
    )

    return (
        mean_training_loss,
        training_accuracy,
    )


def evaluate_classifier(
    articulation_classifier: PartPairArticulationClassifier,
    validation_data_loader: DataLoader,
    classification_loss_function: nn.Module,
    training_device: torch.device,
) -> tuple[
    float,
    float,
    list[list[int]],
]:
    articulation_classifier.eval()

    total_validation_loss = 0.0
    correctly_classified_sample_count = 0
    processed_sample_count = 0

    joint_type_class_count = 3

    confusion_matrix = [
        [
            0
            for _ in range(
                joint_type_class_count
            )
        ]
        for _ in range(
            joint_type_class_count
        )
    ]

    with torch.inference_mode():
        for articulation_batch in validation_data_loader:
            parent_part_point_cloud_batch = (
                articulation_batch[
                    "parent_part_point_cloud"
                ].to(
                    training_device,
                    non_blocking=True,
                )
            )

            child_part_point_cloud_batch = (
                articulation_batch[
                    "child_part_point_cloud"
                ].to(
                    training_device,
                    non_blocking=True,
                )
            )

            ground_truth_joint_type_indices = (
                articulation_batch[
                    "ground_truth_joint_type_index"
                ].to(
                    training_device,
                    non_blocking=True,
                )
            )

            joint_type_logits = articulation_classifier(
                parent_part_point_cloud_batch,
                child_part_point_cloud_batch,
            )

            joint_type_classification_loss = (
                classification_loss_function(
                    joint_type_logits,
                    ground_truth_joint_type_indices,
                )
            )

            current_batch_size = (
                ground_truth_joint_type_indices.shape[0]
            )

            total_validation_loss += (
                joint_type_classification_loss.item()
                * current_batch_size
            )

            predicted_joint_type_indices = (
                torch.argmax(
                    joint_type_logits,
                    dim=1,
                )
            )

            correctly_classified_sample_count += int(
                (
                    predicted_joint_type_indices
                    == ground_truth_joint_type_indices
                )
                .sum()
                .item()
            )

            processed_sample_count += (
                current_batch_size
            )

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

    mean_validation_loss = (
        total_validation_loss
        / processed_sample_count
    )

    validation_accuracy = (
        correctly_classified_sample_count
        / processed_sample_count
    )

    return (
        mean_validation_loss,
        validation_accuracy,
        confusion_matrix,
    )


def save_training_checkpoint(
    checkpoint_path: Path,
    articulation_classifier: (
        PartPairArticulationClassifier
    ),
    optimizer: AdamW,
    completed_epoch_number: int,
    validation_accuracy: float,
    training_configuration: (
        ArticulationBaselineTrainingConfiguration
    ),
    git_commit_hash: str,
) -> None:
    checkpoint_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    torch.save(
        {
            "model_name": (
                "articulation_baseline_symmetric_v002"
            ),
            "completed_epoch_number": (
                completed_epoch_number
            ),
            "validation_accuracy": (
                validation_accuracy
            ),
            "model_state_dict": (
                articulation_classifier.state_dict()
            ),
            "optimizer_state_dict": (
                optimizer.state_dict()
            ),
            "training_configuration": asdict(
                training_configuration
            ),
            "git_commit_hash": (
                git_commit_hash
            ),
            "joint_type_name_by_index": (
                JOINT_TYPE_NAME_BY_INDEX
            ),
        },
        checkpoint_path,
    )


def save_training_history(
    training_history_path: Path,
    training_history: list[dict[str, object]],
    training_configuration: (
        ArticulationBaselineTrainingConfiguration
    ),
    git_commit_hash: str,
) -> None:
    training_history_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    training_history_document = {
        "model_name": (
            "articulation_baseline_symmetric_v002"
        ),
        "git_commit_hash": git_commit_hash,
        "training_configuration": asdict(
            training_configuration
        ),
        "epochs": training_history,
    }

    training_history_path.write_text(
        json.dumps(
            training_history_document,
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> None:
    command_line_arguments = (
        parse_command_line_arguments()
    )

    training_configuration = (
        ArticulationBaselineTrainingConfiguration(
            training_sample_count=(
                command_line_arguments.training_samples
            ),
            validation_sample_count=(
                command_line_arguments.validation_samples
            ),
            points_per_part=(
                command_line_arguments.points_per_part
            ),
            batch_size=(
                command_line_arguments.batch_size
            ),
            epoch_count=(
                command_line_arguments.epochs
            ),
        )
    )

    torch.manual_seed(
        training_configuration.torch_random_seed
    )

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(
            training_configuration.torch_random_seed
        )

    training_device = determine_training_device()

    print(
        f"Training device: {training_device}"
    )

    if training_device.type == "cuda":
        print(
            "GPU:",
            torch.cuda.get_device_name(0),
        )

    training_dataset = (
        ProceduralArticulationDataset(
            sample_count=(
                training_configuration
                .training_sample_count
            ),
            points_per_part=(
                training_configuration
                .points_per_part
            ),
            random_seed=(
                training_configuration
                .training_random_seed
            ),
        )
    )

    validation_dataset = (
        ProceduralArticulationDataset(
            sample_count=(
                training_configuration
                .validation_sample_count
            ),
            points_per_part=(
                training_configuration
                .points_per_part
            ),
            random_seed=(
                training_configuration
                .validation_random_seed
            ),
        )
    )

    should_pin_memory = (
        training_device.type == "cuda"
    )

    training_data_loader = create_data_loader(
        articulation_dataset=training_dataset,
        batch_size=(
            training_configuration.batch_size
        ),
        should_shuffle=True,
        should_pin_memory=(
            should_pin_memory
        ),
    )

    validation_data_loader = create_data_loader(
        articulation_dataset=validation_dataset,
        batch_size=(
            training_configuration.batch_size
        ),
        should_shuffle=False,
        should_pin_memory=(
            should_pin_memory
        ),
    )

    articulation_classifier = (
        PartPairArticulationClassifier()
        .to(training_device)
    )

    classification_loss_function = (
        nn.CrossEntropyLoss()
    )

    optimizer = AdamW(
        articulation_classifier.parameters(),
        lr=(
            training_configuration
            .learning_rate
        ),
        weight_decay=(
            training_configuration
            .weight_decay
        ),
    )

    git_commit_hash = (
        get_current_git_commit_hash()
    )

    best_validation_accuracy = -1.0

    training_history: list[
        dict[str, object]
    ] = []

    for epoch_index in range(
        training_configuration.epoch_count
    ):
        completed_epoch_number = (
            epoch_index + 1
        )

        (
            mean_training_loss,
            training_accuracy,
        ) = train_one_epoch(
            articulation_classifier=(
                articulation_classifier
            ),
            training_data_loader=(
                training_data_loader
            ),
            optimizer=optimizer,
            classification_loss_function=(
                classification_loss_function
            ),
            training_device=training_device,
        )

        (
            mean_validation_loss,
            validation_accuracy,
            validation_confusion_matrix,
        ) = evaluate_classifier(
            articulation_classifier=(
                articulation_classifier
            ),
            validation_data_loader=(
                validation_data_loader
            ),
            classification_loss_function=(
                classification_loss_function
            ),
            training_device=training_device,
        )

        epoch_metrics = {
            "epoch": completed_epoch_number,
            "training_loss": (
                mean_training_loss
            ),
            "training_accuracy": (
                training_accuracy
            ),
            "validation_loss": (
                mean_validation_loss
            ),
            "validation_accuracy": (
                validation_accuracy
            ),
            "validation_confusion_matrix": (
                validation_confusion_matrix
            ),
        }

        training_history.append(
            epoch_metrics
        )

        print(
            f"Epoch "
            f"{completed_epoch_number:02d}/"
            f"{training_configuration.epoch_count:02d} "
            f"| train loss "
            f"{mean_training_loss:.4f} "
            f"| train acc "
            f"{training_accuracy:.3f} "
            f"| val loss "
            f"{mean_validation_loss:.4f} "
            f"| val acc "
            f"{validation_accuracy:.3f}"
        )

        latest_checkpoint_path = Path(
            training_configuration
            .latest_checkpoint_path
        )

        save_training_checkpoint(
            checkpoint_path=(
                latest_checkpoint_path
            ),
            articulation_classifier=(
                articulation_classifier
            ),
            optimizer=optimizer,
            completed_epoch_number=(
                completed_epoch_number
            ),
            validation_accuracy=(
                validation_accuracy
            ),
            training_configuration=(
                training_configuration
            ),
            git_commit_hash=(
                git_commit_hash
            ),
        )

        if (
            validation_accuracy
            > best_validation_accuracy
        ):
            best_validation_accuracy = (
                validation_accuracy
            )

            save_training_checkpoint(
                checkpoint_path=Path(
                    training_configuration
                    .best_checkpoint_path
                ),
                articulation_classifier=(
                    articulation_classifier
                ),
                optimizer=optimizer,
                completed_epoch_number=(
                    completed_epoch_number
                ),
                validation_accuracy=(
                    validation_accuracy
                ),
                training_configuration=(
                    training_configuration
                ),
                git_commit_hash=(
                    git_commit_hash
                ),
            )

        save_training_history(
            training_history_path=Path(
                training_configuration
                .training_history_path
            ),
            training_history=(
                training_history
            ),
            training_configuration=(
                training_configuration
            ),
            git_commit_hash=(
                git_commit_hash
            ),
        )

    print()
    print(
        "Best validation accuracy:",
        f"{best_validation_accuracy:.3f}",
    )

    print(
        "Best checkpoint:",
        training_configuration
        .best_checkpoint_path,
    )


if __name__ == "__main__":
    main()