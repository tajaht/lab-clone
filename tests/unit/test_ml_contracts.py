import pytest

from pydantic import ValidationError

from labclone.ml import (
    ArticulationPrediction,
)


def test_classification_prediction_can_omit_axis():

    prediction = (
        ArticulationPrediction(
            parent_part="base",
            child_part="carriage",
            joint_type="prismatic",
            axis=None,
            axis_coordinate_frame=None,
            confidence=0.91,
            model_name="baseline",
            checkpoint=(
                "articulation_baseline_v001.pt"
            ),
        )
    )

    assert prediction.axis is None


def test_axis_prediction_uses_component_frame():

    prediction = (
        ArticulationPrediction(
            parent_part="base",
            child_part="carriage",
            joint_type="prismatic",
            axis=(1.0, 0.0, 0.0),
            axis_coordinate_frame="component",
            confidence=0.93,
            model_name="cad-jepa-v1",
            checkpoint=(
                "cad_jepa_articulation_v001.pt"
            ),
        )
    )

    assert prediction.axis == (
        1.0,
        0.0,
        0.0,
    )


def test_non_unit_axis_is_rejected():

    with pytest.raises(
        ValidationError,
        match="unit norm",
    ):

        ArticulationPrediction(
            parent_part="base",
            child_part="carriage",
            joint_type="prismatic",
            axis=(2.0, 0.0, 0.0),
            axis_coordinate_frame="component",
            confidence=0.93,
            model_name="test",
            checkpoint="test.pt",
        )


def test_fixed_prediction_rejects_axis():

    with pytest.raises(
        ValidationError,
        match="fixed joints",
    ):

        ArticulationPrediction(
            parent_part="base",
            child_part="cover",
            joint_type="fixed",
            axis=(1.0, 0.0, 0.0),
            axis_coordinate_frame="component",
            confidence=0.99,
            model_name="test",
            checkpoint="test.pt",
        )