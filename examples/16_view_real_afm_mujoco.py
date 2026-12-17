"""Open the articulated EDU-AFM in the MuJoCo interactive viewer."""

from __future__ import annotations

import time

from pathlib import Path

import mujoco
import mujoco.viewer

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

    scientific_component = (
        ScientificComponent.load(
            component_artifact_directory
            / "component_simulation_ready.json"
        )
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,
            include_visual_geometry_in_mujoco=False,
        )
    )

    mujoco_model = (
        compiled_mujoco_component
        .mujoco_model
    )

    mujoco_data = mujoco.MjData(
        mujoco_model
    )

    mujoco.mj_forward(
        mujoco_model,
        mujoco_data,
    )

    # Viewer-only visualization override.
    #
    # Collision geometry is deliberately compiled as transparent black.
    # Give it a visible neutral appearance for inspection without
    # changing the canonical component or compiler behavior.
    for geometry_index in range(
        mujoco_model.ngeom
    ):
        mujoco_model.geom_rgba[
            geometry_index
        ] = (
            0.65,
            0.68,
            0.72,
            1.0,
        )

    print(
        "[VIEWER] geoms:",
        mujoco_model.ngeom,
    )

    print(
        "[VIEWER] meshes:",
        mujoco_model.nmesh,
    )

    print(
        "[VIEWER] model center:",
        tuple(
            mujoco_model.stat.center
        ),
    )

    print(
        "[VIEWER] model extent:",
        mujoco_model.stat.extent,
    )
    
    print(
        "[VIEWER] Opening articulated EDU-AFM"
    )

    print(
        "[VIEWER] bodies:",
        mujoco_model.nbody,
    )

    print(
        "[VIEWER] joints:",
        mujoco_model.njnt,
    )

    print(
        "[VIEWER] Close the viewer window "
        "to exit."
    )

    with mujoco.viewer.launch_passive(
        mujoco_model,
        mujoco_data,
    ) as viewer:

        # Viewer-only visualization of LabClone collision geometry.
        viewer.opt.geomgroup[3] = 1
        
        # Frame the actual compiled instrument instead of the
        # MuJoCo default origin-centered view.
        viewer.cam.lookat[:] = (
            mujoco_model.stat.center
        )

        viewer.cam.distance = (
            1.5
            * mujoco_model.stat.extent
        )

        viewer.cam.azimuth = 135.0
        viewer.cam.elevation = -25.0

        viewer.sync()

        while viewer.is_running():

            viewer.sync()

            time.sleep(
                1.0 / 60.0
            )


if __name__ == "__main__":
    main()