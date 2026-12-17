import numpy as np

from labclone.cad.assembly import (
    CADManifest,
    CADPart,
)

from labclone.cad.collision import (
    generate_axis_aligned_box_collision_meshes,
)

from labclone.cad.mesh import read_obj
from labclone.core import Transform


def test_axis_aligned_collision_mesh_preserves_part_local_bounds(
    tmp_path,
):
    component_artifact_directory = (
        tmp_path / "component"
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
                    -0.010,
                    -0.020,
                    -0.030,
                ),

                bounds_max=(
                    0.010,
                    0.020,
                    0.030,
                ),

                visual_mesh=(
                    "meshes/part_0000.obj"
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

    collision_mesh_file_path = (
        component_artifact_directory
        / collision_mesh_reference_by_part_identifier[
            "part_0000"
        ]
    )

    (
        collision_mesh_vertex_coordinates_meters,
        collision_mesh_triangle_vertex_indices,
    ) = read_obj(
        collision_mesh_file_path
    )

    assert np.allclose(
        collision_mesh_vertex_coordinates_meters.min(
            axis=0
        ),
        (
            -0.010,
            -0.020,
            -0.030,
        ),
    )

    assert np.allclose(
        collision_mesh_vertex_coordinates_meters.max(
            axis=0
        ),
        (
            0.010,
            0.020,
            0.030,
        ),
    )

    assert (
        collision_mesh_vertex_coordinates_meters.shape
        == (8, 3)
    )

    assert (
        collision_mesh_triangle_vertex_indices.shape
        == (12, 3)
    )