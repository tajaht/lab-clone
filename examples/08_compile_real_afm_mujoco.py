"""Compile the cached full EDU-AFM ScientificComponent into MuJoCo."""

from __future__ import annotations

import time

from pathlib import Path

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.core import (
    ScientificComponent,
)

from labclone.simulation import (
    MuJoCoSimulationRuntime,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    component_file_path = (
        component_artifact_directory
        / "component.json"
    )

    compiled_mujoco_artifact_directory = (
        component_artifact_directory
        / "mujoco_fixed"
    )

    if not component_file_path.is_file():
        raise FileNotFoundError(
            "EDU-AFM ScientificComponent does "
            "not exist. Run "
            "examples/07_build_real_afm_component.py "
            "first."
        )

    scientific_component = (
        ScientificComponent.load(
            component_file_path
        )
    )

    print(
        "[MUJOCO] loaded ScientificComponent "
        f"{scientific_component.id} "
        f"with "
        f"{len(scientific_component.bodies)} bodies",
        flush=True,
    )


    print(
        "[MUJOCO] vendor visual meshes remain in "
        "ScientificComponent and are excluded from "
        "the MuJoCo runtime representation",
        flush=True,
    )
    
    print(
        "[MUJOCO] compiling full fixed EDU-AFM",
        flush=True,
    )

    compilation_start_time_seconds = (
        time.perf_counter()
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,

            include_visual_geometry_in_mujoco=False,
        )
    )

    compilation_elapsed_time_seconds = (
        time.perf_counter()
        - compilation_start_time_seconds
    )

    print(
        "[MUJOCO] compilation completed in "
        f"{compilation_elapsed_time_seconds:.2f} s",
        flush=True,
    )

    mujoco_model = (
        compiled_mujoco_component
        .mujoco_model
    )

    print(
        "[MUJOCO] body count:",
        mujoco_model.nbody,
    )

    print(
        "[MUJOCO] joint count:",
        mujoco_model.njnt,
    )

    print(
        "[MUJOCO] mesh count:",
        mujoco_model.nmesh,
    )

    print(
        "[MUJOCO] geometry count:",
        mujoco_model.ngeom,
    )

    print(
        "[MUJOCO] initializing runtime",
        flush=True,
    )

    simulation_runtime = (
        MuJoCoSimulationRuntime(
            compiled_mujoco_component
        )
    )

    simulation_runtime.step_simulation(
        number_of_steps=10
    )

    if not (
        simulation_runtime
        .is_simulation_state_finite()
    ):
        raise RuntimeError(
            "EDU-AFM MuJoCo runtime produced "
            "a non-finite state"
        )

    print(
        "[MUJOCO] ten-step fixed-component "
        "runtime validation passed",
        flush=True,
    )

    compiled_mujoco_component.save_artifacts(
        compiled_mujoco_artifact_directory
    )

    print(
        "[MUJOCO] compiled artifacts saved:",
        compiled_mujoco_artifact_directory,
    )


if __name__ == "__main__":
    main()