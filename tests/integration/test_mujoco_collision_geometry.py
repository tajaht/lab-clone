import mujoco

from labclone.cad.assembly import (
    CADManifest,
    CADPart,
)

from labclone.cad.collision import (
    generate_axis_aligned_box_collision_meshes,
)

from labclone.cad.component_builder import (
    build_scientific_component,
)

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.core import Transform

from labclone.demo import (
    write_cube_visual_mesh_fixture,
)


def test_visual_and_collision_geometry_remain_separate_in_mujoco(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    visual_mesh_relative_path = (
        "meshes/part_0000.obj"
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / visual_mesh_relative_path,
        half_extent_meters=0.005,
    )

    cad_manifest = CADManifest(
        component_id="cmp_collision_test",

        source_file="collision_test.step",
        source_sha256="abc123",

        assembly_root="root",

        parts=[
            CADPart(
                id="part_0000",
                name="test_part",

                assembly_path=[
                    "root",
                    "test_part",
                ],

                source_transform=Transform(),
                normalized_transform=Transform(),

                bounds_min=(
                    -0.005,
                    -0.005,
                    -0.005,
                ),

                bounds_max=(
                    0.005,
                    0.005,
                    0.005,
                ),

                visual_mesh=(
                    visual_mesh_relative_path
                ),
            )
        ],
    )

    collision_mesh_reference_by_part_identifier = (
        generate_axis_aligned_box_collision_meshes(
            cad_manifest,
            component_artifact_directory,
        )
    )

    scientific_component = (
        build_scientific_component(
            cad_manifest,

            collision_mesh_reference_by_part_identifier=(
                collision_mesh_reference_by_part_identifier
            ),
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

    assert mujoco_model.nmesh == 2
    assert mujoco_model.ngeom == 2

    visual_geometry_identifier = (
        mujoco.mj_name2id(
            mujoco_model,
            mujoco.mjtObj.mjOBJ_GEOM,
            "visual_geometry_0000",
        )
    )

    collision_geometry_identifier = (
        mujoco.mj_name2id(
            mujoco_model,
            mujoco.mjtObj.mjOBJ_GEOM,
            "collision_geometry_0000",
        )
    )

    assert (
        mujoco_model.geom_contype[
            visual_geometry_identifier
        ]
        == 0
    )

    assert (
        mujoco_model.geom_conaffinity[
            visual_geometry_identifier
        ]
        == 0
    )

    assert (
        mujoco_model.geom_contype[
            collision_geometry_identifier
        ]
        == 1
    )

    assert (
        mujoco_model.geom_conaffinity[
            collision_geometry_identifier
        ]
        == 1
    )

def test_mujoco_compilation_can_exclude_visual_geometry(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
    )

    visual_mesh_relative_path = (
        "meshes/part_0000.obj"
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / visual_mesh_relative_path,
        half_extent_meters=0.005,
    )

    cad_manifest = CADManifest(
        component_id=(
            "cmp_collision_only_mujoco_test"
        ),

        source_file="collision_only_test.step",
        source_sha256="abc123",

        assembly_root="root",

        parts=[
            CADPart(
                id="part_0000",

                name="test_part",

                assembly_path=[
                    "root",
                    "test_part",
                ],

                source_transform=Transform(),

                normalized_transform=Transform(),

                bounds_min=(
                    -0.005,
                    -0.005,
                    -0.005,
                ),

                bounds_max=(
                    0.005,
                    0.005,
                    0.005,
                ),

                visual_mesh=(
                    visual_mesh_relative_path
                ),
            )
        ],
    )

    collision_mesh_reference_by_part_identifier = (
        generate_axis_aligned_box_collision_meshes(
            cad_manifest,
            component_artifact_directory,
        )
    )

    scientific_component = (
        build_scientific_component(
            cad_manifest,

            collision_mesh_reference_by_part_identifier=(
                collision_mesh_reference_by_part_identifier
            ),
        )
    )

    # The canonical component must retain its visual geometry.
    assert (
        scientific_component
        .bodies[0]
        .visual_mesh
        == visual_mesh_relative_path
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

    # Only the simplified collision mesh should be loaded.
    assert mujoco_model.nmesh == 1
    assert mujoco_model.ngeom == 1

    visual_geometry_identifier = (
        mujoco.mj_name2id(
            mujoco_model,
            mujoco.mjtObj.mjOBJ_GEOM,
            "visual_geometry_0000",
        )
    )

    collision_geometry_identifier = (
        mujoco.mj_name2id(
            mujoco_model,
            mujoco.mjtObj.mjOBJ_GEOM,
            "collision_geometry_0000",
        )
    )

    assert visual_geometry_identifier == -1

    assert collision_geometry_identifier >= 0

    assert (
        len(
            compiled_mujoco_component
            .mesh_asset_bytes_by_virtual_file_name
        )
        == 1
    )