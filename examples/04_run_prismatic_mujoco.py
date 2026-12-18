from pathlib import Path

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.simulation import (
    MuJoCoSimulationRuntime,
)

# from tests.fixtures.mujoco_component_fixtures import (
#     create_prismatic_slider_scientific_component,
# )

from labclone.demo import (
    create_prismatic_slider_scientific_component,
)


def main() -> None:
    component_artifact_directory = Path(
        "workspace/mujoco_demo/component"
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

    target_slider_position_meters = 0.020

    simulation_runtime.set_prismatic_joint_position_meters(
        "slider_x_joint",
        target_slider_position_meters,
    )

    updated_carriage_world_position_meters = (
        simulation_runtime
        .get_body_world_position_meters(
            "slider_carriage"
        )
    )

    print(
        "Initial carriage world position:",
        initial_carriage_world_position_meters,
    )

    print(
        "Target slider position:",
        target_slider_position_meters,
        "m",
    )

    print(
        "Updated carriage world position:",
        updated_carriage_world_position_meters,
    )

    print(
        "Current MuJoCo joint position:",
        simulation_runtime
        .get_prismatic_joint_position_meters(
            "slider_x_joint"
        ),
        "m",
    )


if __name__ == "__main__":
    main()