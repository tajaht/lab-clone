from pathlib import Path

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.demo import (
    create_nested_xyz_stage_scientific_component,
)

from labclone.simulation import (
    MuJoCoSimulationRuntime,
)


def main() -> None:
    component_artifact_directory = Path(
        "workspace/mujoco_nested_xyz_demo/component"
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

    initial_stage_z_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_z_carriage"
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

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_y_translation_joint",
        commanded_stage_y_position_meters,
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        "stage_z_translation_joint",
        commanded_stage_z_position_meters,
    )

    final_stage_z_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "stage_z_carriage"
        )
    )

    print(
        "Initial Z-carriage world position:",
        initial_stage_z_carriage_world_position_meters,
    )

    print(
        "Commanded X-stage position:",
        commanded_stage_x_position_meters,
        "m",
    )

    print(
        "Commanded Y-stage position:",
        commanded_stage_y_position_meters,
        "m",
    )

    print(
        "Commanded Z-stage position:",
        commanded_stage_z_position_meters,
        "m",
    )

    print(
        "Final Z-carriage world position:",
        final_stage_z_carriage_world_position_meters,
    )


if __name__ == "__main__":
    main()