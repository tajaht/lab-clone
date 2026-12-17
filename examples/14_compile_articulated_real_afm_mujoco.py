"""Compile the kinematically articulated EDU-AFM into MuJoCo.

This validates simulator representation only.

The virtual carriage inertial properties are numerical surrogates and
must not be interpreted as physical MAX311D dynamic properties.
"""

from __future__ import annotations

import time

from pathlib import Path

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.core import (
    ScientificComponent,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    simulation_ready_component_file_path = (
        component_artifact_directory
        / "component_simulation_ready.json"
    )

    scientific_component = (
        ScientificComponent.load(
            simulation_ready_component_file_path
        )
    )

    print(
        "[MUJOCO ARTICULATED AFM] component:",
        scientific_component.id,
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "LabClone bodies:",
        len(
            scientific_component.bodies
        ),
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "canonical joints:",
        len(
            scientific_component.joints
        ),
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "compiling collision/mechanical "
        "representation without vendor "
        "visual meshes",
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

    mujoco_model = (
        compiled_mujoco_component
        .mujoco_model
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "compilation completed in "
        f"{compilation_elapsed_time_seconds:.2f} s"
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "MuJoCo bodies:",
        mujoco_model.nbody,
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "MuJoCo joints:",
        mujoco_model.njnt,
    )

    print(
        "[MUJOCO ARTICULATED AFM] nq:",
        mujoco_model.nq,
    )

    print(
        "[MUJOCO ARTICULATED AFM] nv:",
        mujoco_model.nv,
    )

    print(
        "[MUJOCO ARTICULATED AFM] meshes:",
        mujoco_model.nmesh,
    )

    if mujoco_model.njnt != 3:
        raise RuntimeError(
            "Expected exactly three MuJoCo "
            "prismatic joints"
        )

    if mujoco_model.nq != 3:
        raise RuntimeError(
            "Expected exactly three MuJoCo "
            "generalized positions"
        )

    if mujoco_model.nv != 3:
        raise RuntimeError(
            "Expected exactly three MuJoCo "
            "generalized velocities"
        )

    compiled_output_directory = (
        component_artifact_directory
        / "mujoco_articulated"
    )

    compiled_mujoco_component.save_artifacts(
        compiled_output_directory
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "compile validation passed"
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "artifacts saved:",
        compiled_output_directory,
    )

    print(
        "[MUJOCO ARTICULATED AFM] "
        "dynamic interpretation prohibited: "
        "virtual carriage inertia is a "
        "numerical surrogate"
    )


if __name__ == "__main__":
    main()