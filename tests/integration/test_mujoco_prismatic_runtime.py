import numpy as np
import pytest
import mujoco

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.simulation import (
    JointPositionLimitError,
    MuJoCoSimulationRuntime,
)

# from tests.fixtures.mujoco_component_fixtures import (
#     create_prismatic_slider_scientific_component,
# )

from labclone.demo import (
    create_prismatic_slider_scientific_component,
)


def test_prismatic_joint_compilation_preserves_axis_and_limits(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_prismatic_slider_scientific_component(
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

    mujoco_joint_identifier = (
        compiled_mujoco_component
        .mujoco_joint_identifier_by_labclone_joint_identifier[
            "slider_x_joint"
        ]
    )

    assert (
        int(
            mujoco_model.jnt_type[
                mujoco_joint_identifier
            ]
        )
        == int(
            mujoco
            .mjtJoint
            .mjJNT_SLIDE
        )
    )

    assert np.allclose(
        mujoco_model.jnt_axis[
            mujoco_joint_identifier
        ],
        (
            1.0,
            0.0,
            0.0,
        ),
    )

    assert np.allclose(
        mujoco_model.jnt_range[
            mujoco_joint_identifier
        ],
        (
            -0.05,
            0.05,
        ),
    )


def test_prismatic_joint_position_changes_body_position(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_prismatic_slider_scientific_component(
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

    initial_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "slider_carriage"
        )
    )

    commanded_joint_position_meters = (
        0.020
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "slider_x_joint",
        commanded_joint_position_meters,
    )

    resulting_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "slider_carriage"
        )
    )

    assert np.isclose(
        simulation_runtime
        .get_prismatic_joint_position_meters(
            "slider_x_joint"
        ),
        commanded_joint_position_meters,
    )

    assert np.isclose(
        (
            resulting_carriage_world_position_meters[
                0
            ]
            - initial_carriage_world_position_meters[
                0
            ]
        ),
        commanded_joint_position_meters,
    )


def test_prismatic_joint_position_rejects_out_of_range_target(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_prismatic_slider_scientific_component(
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

    with pytest.raises(
        JointPositionLimitError,
        match="outside joint limits",
    ):
        simulation_runtime.set_prismatic_joint_position_meters(
            "slider_x_joint",
            0.051,
        )


def test_prismatic_component_steps_without_invalid_state(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_prismatic_slider_scientific_component(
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
        "slider_x_joint",
        0.020,
    )

    simulation_runtime.step_simulation(
        number_of_steps=10
    )

    assert (
        simulation_runtime
        .is_simulation_state_finite()
    )