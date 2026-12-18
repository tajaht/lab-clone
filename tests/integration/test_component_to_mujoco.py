import mujoco

from labclone.compiler import (
    compile_component_to_mujoco,
)

# from tests.fixtures.mujoco_component_fixtures import (
#     create_fixed_cube_scientific_component,
# )

from labclone.demo import (
    create_fixed_cube_scientific_component,
)


def test_fixed_visual_geometry_compiles_to_mujoco(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    scientific_component = (
        create_fixed_cube_scientific_component(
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

    # MuJoCo includes the world body.
    assert mujoco_model.nbody == 2

    assert mujoco_model.njnt == 0
    assert mujoco_model.nmesh == 1
    assert mujoco_model.ngeom == 1

    assert (
        "fixed_cube_body"
        in compiled_mujoco_component
        .mujoco_body_identifier_by_labclone_body_identifier
    )

    compiled_artifact_directory = (
        tmp_path / "compiled"
    )

    mujoco_xml_file_path = (
        compiled_mujoco_component
        .save_artifacts(
            compiled_artifact_directory
        )
    )

    reloaded_mujoco_model = (
        mujoco.MjModel.from_xml_path(
            str(mujoco_xml_file_path)
        )
    )

    assert reloaded_mujoco_model.nbody == 2
    assert reloaded_mujoco_model.nmesh == 1