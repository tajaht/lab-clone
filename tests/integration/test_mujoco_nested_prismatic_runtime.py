import numpy as np

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.demo import (
    create_nested_xyz_stage_scientific_component,
)

from labclone.simulation import (
    MuJoCoSimulationRuntime,
)


def test_nested_prismatic_compilation_preserves_three_joint_chain(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_nested_xyz_stage_scientific_component(
            component_artifact_directory
        )
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,
        )
    )

    mujoco_model = (
        compiled_mujoco_component
        .mujoco_model
    )

    # World body + four LabClone bodies.
    assert mujoco_model.nbody == 5

    assert mujoco_model.njnt == 3

    expected_labclone_joint_identifiers = {
        "stage_x_translation_joint",
        "stage_y_translation_joint",
        "stage_z_translation_joint",
    }

    compiled_labclone_joint_identifiers = set(
        compiled_mujoco_component
        .mujoco_joint_identifier_by_labclone_joint_identifier
    )

    assert (
        compiled_labclone_joint_identifiers
        == expected_labclone_joint_identifiers
    )


def test_nested_prismatic_rest_pose_preserves_component_relative_positions(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_nested_xyz_stage_scientific_component(
            component_artifact_directory
        )
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,
        )
    )

    simulation_runtime = (
        MuJoCoSimulationRuntime(
            compiled_mujoco_component
        )
    )

    expected_stage_base_world_position_meters = (
        0.0,
        0.0,
        0.0,
    )

    expected_stage_x_carriage_world_position_meters = (
        0.0,
        0.0,
        0.020,
    )

    expected_stage_y_carriage_world_position_meters = (
        0.0,
        0.030,
        0.040,
    )

    expected_stage_z_carriage_world_position_meters = (
        0.0,
        0.030,
        0.060,
    )

    assert np.allclose(
        simulation_runtime
        .get_body_world_position_meters(
            "stage_base"
        ),
        expected_stage_base_world_position_meters,
        atol=1e-9,
    )

    assert np.allclose(
        simulation_runtime
        .get_body_world_position_meters(
            "stage_x_carriage"
        ),
        expected_stage_x_carriage_world_position_meters,
        atol=1e-9,
    )

    assert np.allclose(
        simulation_runtime
        .get_body_world_position_meters(
            "stage_y_carriage"
        ),
        expected_stage_y_carriage_world_position_meters,
        atol=1e-9,
    )

    assert np.allclose(
        simulation_runtime
        .get_body_world_position_meters(
            "stage_z_carriage"
        ),
        expected_stage_z_carriage_world_position_meters,
        atol=1e-9,
    )

def test_nested_prismatic_joint_axes_are_converted_to_child_body_frames(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_nested_xyz_stage_scientific_component(
            component_artifact_directory
        )
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,
        )
    )

    mujoco_model = (
        compiled_mujoco_component
        .mujoco_model
    )

    x_joint_mujoco_identifier = (
        compiled_mujoco_component
        .mujoco_joint_identifier_by_labclone_joint_identifier[
            "stage_x_translation_joint"
        ]
    )

    y_joint_mujoco_identifier = (
        compiled_mujoco_component
        .mujoco_joint_identifier_by_labclone_joint_identifier[
            "stage_y_translation_joint"
        ]
    )

    z_joint_mujoco_identifier = (
        compiled_mujoco_component
        .mujoco_joint_identifier_by_labclone_joint_identifier[
            "stage_z_translation_joint"
        ]
    )

    compiled_x_joint_axis_child_body_frame = (
        mujoco_model.jnt_axis[
            x_joint_mujoco_identifier
        ]
    )

    compiled_y_joint_axis_child_body_frame = (
        mujoco_model.jnt_axis[
            y_joint_mujoco_identifier
        ]
    )

    compiled_z_joint_axis_child_body_frame = (
        mujoco_model.jnt_axis[
            z_joint_mujoco_identifier
        ]
    )

    expected_x_joint_axis_child_body_frame = (
        0.0,
        -1.0,
        0.0,
    )

    expected_y_joint_axis_child_body_frame = (
        1.0,
        0.0,
        0.0,
    )

    expected_z_joint_axis_child_body_frame = (
        0.0,
        0.0,
        1.0,
    )

    assert np.allclose(
        compiled_x_joint_axis_child_body_frame,
        expected_x_joint_axis_child_body_frame,
        atol=1e-7,
    )

    assert np.allclose(
        compiled_y_joint_axis_child_body_frame,
        expected_y_joint_axis_child_body_frame,
        atol=1e-7,
    )

    assert np.allclose(
        compiled_z_joint_axis_child_body_frame,
        expected_z_joint_axis_child_body_frame,
        atol=1e-7,
    )

def test_nested_xyz_stage_motion_propagates_through_descendants(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_nested_xyz_stage_scientific_component(
            component_artifact_directory
        )
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,
        )
    )

    simulation_runtime = (
        MuJoCoSimulationRuntime(
            compiled_mujoco_component
        )
    )

    commanded_stage_x_position_meters = (
        0.010
    )

    commanded_stage_y_position_meters = (
        0.005
    )

    commanded_stage_z_position_meters = (
        0.003
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_x_translation_joint",
        commanded_stage_x_position_meters,
    )

    stage_x_carriage_position_after_x_motion_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_x_carriage"
        )
    )

    stage_y_carriage_position_after_x_motion_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_y_carriage"
        )
    )

    stage_z_carriage_position_after_x_motion_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_z_carriage"
        )
    )

    assert np.allclose(
        stage_x_carriage_position_after_x_motion_meters,
        (
            0.010,
            0.0,
            0.020,
        ),
        atol=1e-9,
    )

    assert np.allclose(
        stage_y_carriage_position_after_x_motion_meters,
        (
            0.010,
            0.030,
            0.040,
        ),
        atol=1e-9,
    )

    assert np.allclose(
        stage_z_carriage_position_after_x_motion_meters,
        (
            0.010,
            0.030,
            0.060,
        ),
        atol=1e-9,
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_y_translation_joint",
        commanded_stage_y_position_meters,
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_z_translation_joint",
        commanded_stage_z_position_meters,
    )

    final_stage_x_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_x_carriage"
        )
    )

    final_stage_y_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_y_carriage"
        )
    )

    final_stage_z_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_z_carriage"
        )
    )

    assert np.allclose(
        final_stage_x_carriage_world_position_meters,
        (
            0.010,
            0.0,
            0.020,
        ),
        atol=1e-9,
    )

    assert np.allclose(
        final_stage_y_carriage_world_position_meters,
        (
            0.010,
            0.035,
            0.040,
        ),
        atol=1e-9,
    )

    assert np.allclose(
        final_stage_z_carriage_world_position_meters,
        (
            0.010,
            0.035,
            0.063,
        ),
        atol=1e-9,
    )

def test_nested_xyz_stage_reset_restores_zero_joint_state(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_nested_xyz_stage_scientific_component(
            component_artifact_directory
        )
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,
        )
    )

    simulation_runtime = (
        MuJoCoSimulationRuntime(
            compiled_mujoco_component
        )
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_x_translation_joint",
        0.010,
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_y_translation_joint",
        0.005,
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_z_translation_joint",
        0.003,
    )

    simulation_runtime.reset_simulation()

    assert np.isclose(
        simulation_runtime
        .get_prismatic_joint_position_meters(
            "stage_x_translation_joint"
        ),
        0.0,
    )

    assert np.isclose(
        simulation_runtime
        .get_prismatic_joint_position_meters(
            "stage_y_translation_joint"
        ),
        0.0,
    )

    assert np.isclose(
        simulation_runtime
        .get_prismatic_joint_position_meters(
            "stage_z_translation_joint"
        ),
        0.0,
    )

    reset_stage_z_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_z_carriage"
        )
    )

    assert np.allclose(
        reset_stage_z_carriage_world_position_meters,
        (
            0.0,
            0.030,
            0.060,
        ),
        atol=1e-9,
    )