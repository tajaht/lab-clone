import pytest

from labclone.integration.afm_stage import (
    AFMStageJointIdentifiers,
    AFMStageTravelLimitError,
    TrackAAFMStageAdapter,
)


def test_stage_adapter_writes_logical_afm_positions_without_second_y_inversion() -> None:
    written_joint_positions: dict[str, float] = {}

    def write_joint_positions_by_identifier(
        requested_joint_positions: dict[str, float],
    ) -> None:
        written_joint_positions.update(
            requested_joint_positions
        )

    stage_adapter = TrackAAFMStageAdapter(
        stage_joint_identifiers=AFMStageJointIdentifiers(
            x_joint_identifier="joint_x",
            y_joint_identifier="joint_y",
            z_joint_identifier="joint_z",
        ),
        write_joint_positions_by_identifier=(
            write_joint_positions_by_identifier
        ),
    )

    stage_adapter.set_position(
        x_position_meters=4.0e-6,
        y_position_meters=-3.0e-6,
        z_position_meters=2.0e-6,
    )

    assert written_joint_positions == {
        "joint_x": 4.0e-6,
        "joint_y": -3.0e-6,
        "joint_z": 2.0e-6,
    }


def test_stage_adapter_rejects_position_outside_edu_afm_fine_scan_range() -> None:
    stage_adapter = TrackAAFMStageAdapter(
        stage_joint_identifiers=AFMStageJointIdentifiers(
            x_joint_identifier="joint_x",
            y_joint_identifier="joint_y",
            z_joint_identifier="joint_z",
        ),
        write_joint_positions_by_identifier=lambda _: None,
    )

    with pytest.raises(
        AFMStageTravelLimitError,
        match="outside",
    ):
        stage_adapter.set_position(
            x_position_meters=11.0e-6,
            y_position_meters=0.0,
            z_position_meters=0.0,
        )


def test_stage_adapter_returns_hwm003_world_position_when_reader_is_available() -> None:
    stage_adapter = TrackAAFMStageAdapter(
        stage_joint_identifiers=AFMStageJointIdentifiers(
            x_joint_identifier="joint_x",
            y_joint_identifier="joint_y",
            z_joint_identifier="joint_z",
        ),
        write_joint_positions_by_identifier=lambda _: None,
        read_body_world_position_meters=(
            lambda body_identifier: (
                4.0e-6,
                2.0e-6,
                3.0e-6,
            )
            if body_identifier == "part_0036"
            else (0.0, 0.0, 0.0)
        ),
    )

    stage_pose = stage_adapter.set_position(
        x_position_meters=4.0e-6,
        y_position_meters=-3.0e-6,
        z_position_meters=2.0e-6,
    )

    assert (
        stage_pose.hwm003_world_position_meters
        == (
            4.0e-6,
            2.0e-6,
            3.0e-6,
        )
    )

    stage_pose = stage_adapter.set_position(
        x_position_meters=4.0e-6,
        y_position_meters=-3.0e-6,
        z_position_meters=2.0e-6,
    )

    assert (
        stage_pose.hwm003_world_position_meters
        == (
            4.0e-6,
            2.0e-6,
            3.0e-6,
        )
    )


def test_afm_to_component_coordinate_mapping_matches_reviewed_track_a_basis() -> None:
    component_translation = (
        TrackAAFMStageAdapter
        .afm_logical_position_to_component_translation(
            x_position_meters=4.0e-6,
            y_position_meters=-3.0e-6,
            z_position_meters=2.0e-6,
        )
    )

    assert component_translation == (
        4.0e-6,
        2.0e-6,
        3.0e-6,
    )