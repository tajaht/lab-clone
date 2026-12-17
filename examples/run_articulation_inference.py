"""Run LabClone articulation inference on an exported MLInputPackage."""

from __future__ import annotations

import argparse
from pathlib import Path

from labclone.ml.contracts import (
    MLInputPackage,
)
from labclone.ml.inference import (
    load_articulation_classifier_checkpoint,
    predict_articulation_from_ml_input_package,
)


def parse_command_line_arguments() -> argparse.Namespace:
    command_line_parser = argparse.ArgumentParser(
        description=(
            "Predict mechanical articulation from "
            "a Track A MLInputPackage."
        )
    )

    command_line_parser.add_argument(
        "ml_input_package_directory",
        type=Path,
    )

    command_line_parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path(
            "checkpoints/"
            "articulation_baseline_symmetric_v002_best.pt"
        ),
    )

    command_line_parser.add_argument(
        "--output",
        type=Path,
        default=None,
    )

    return command_line_parser.parse_args()


def main() -> None:
    command_line_arguments = (
        parse_command_line_arguments()
    )

    ml_input_package = MLInputPackage.load(
        command_line_arguments
        .ml_input_package_directory
    )

    loaded_articulation_classifier = (
        load_articulation_classifier_checkpoint(
            checkpoint_path=(
                command_line_arguments.checkpoint
            )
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

    if (
        command_line_arguments.output
        is None
    ):
        articulation_prediction_output_path = (
            Path("workspace")
            / "ml_predictions"
            / articulation_prediction_set.component_id
            / "articulation.json"
        )
    else:
        articulation_prediction_output_path = (
            command_line_arguments.output
        )

    articulation_prediction_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    articulation_prediction_output_path.write_text(
        articulation_prediction_set.model_dump_json(
            indent=2
        ),
        encoding="utf-8",
    )

    print(
        "Component:",
        articulation_prediction_set.component_id,
    )

    print(
        "Candidate relationship count:",
        len(
            articulation_prediction_set.predictions
        ),
    )

    print(
        "Prediction output:",
        articulation_prediction_output_path,
    )

    print()
    print(
        "B3 LIMITATION: parent_part and child_part "
        "use deterministic manifest ordering. "
        "Mechanical hierarchy is not inferred."
    )

    print()

    for articulation_prediction in (
        articulation_prediction_set.predictions
    ):
        print(
            articulation_prediction.parent_part,
            "->",
            articulation_prediction.child_part,
            "|",
            articulation_prediction.joint_type,
            "| confidence:",
            f"{articulation_prediction.confidence:.3f}",
            "| axis:",
            articulation_prediction.axis,
        )


if __name__ == "__main__":
    main()