import numpy as np

from labclone.cad.assembly import (
    CADManifest,
    CADPart,
)

from labclone.cad.export_ml import (
    export_ml_input_package,
)

from labclone.cad.mesh import (
    write_obj,
)

from labclone.core import Transform

from labclone.ml import MLInputPackage


def write_cube_mesh(
    mesh_file_path,
    center_x_m: float,
) -> None:

    half_size = 0.005

    vertices = np.asarray(
        [
            [
                center_x_m - half_size,
                -half_size,
                -half_size,
            ],
            [
                center_x_m + half_size,
                -half_size,
                -half_size,
            ],
            [
                center_x_m + half_size,
                half_size,
                -half_size,
            ],
            [
                center_x_m - half_size,
                half_size,
                -half_size,
            ],
            [
                center_x_m - half_size,
                -half_size,
                half_size,
            ],
            [
                center_x_m + half_size,
                -half_size,
                half_size,
            ],
            [
                center_x_m + half_size,
                half_size,
                half_size,
            ],
            [
                center_x_m - half_size,
                half_size,
                half_size,
            ],
        ]
    )

    faces = np.asarray(
        [
            [0, 1, 2],
            [0, 2, 3],
            [4, 6, 5],
            [4, 7, 6],
            [0, 4, 5],
            [0, 5, 1],
            [1, 5, 6],
            [1, 6, 2],
            [2, 6, 7],
            [2, 7, 3],
            [3, 7, 4],
            [3, 4, 0],
        ],
        dtype=int,
    )

    write_obj(
        mesh_file_path,
        vertices,
        faces,
    )


def test_ml_package_export(tmp_path):

    component_directory = (
        tmp_path / "component"
    )

    mesh_directory = (
        component_directory / "meshes"
    )

    mesh_directory.mkdir(
        parents=True
    )

    write_cube_mesh(
        mesh_directory / "part_0000.obj",
        0.0,
    )

    write_cube_mesh(
        mesh_directory / "part_0001.obj",
        0.0,
    )

    manifest = CADManifest(
        component_id="cmp_test",

        source_file="test.step",

        source_sha256="abc123",

        assembly_root="root",

        parts=[
            CADPart(
                id="part_0000",
                name="base",
                assembly_path=[
                    "root",
                    "base",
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
                    "meshes/part_0000.obj"
                ),
            ),
            CADPart(
                id="part_0001",
                name="carriage",
                assembly_path=[
                    "root",
                    "carriage",
                ],
                source_transform=Transform(
                    translation=(
                        0.010,
                        0.0,
                        0.0,
                    )
                ),
                normalized_transform=Transform(
                    translation=(
                        0.010,
                        0.0,
                        0.0,
                    )
                ),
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
                    "meshes/part_0001.obj"
                ),
            ),
        ],
    )

    package_directory = (
        tmp_path / "ml_package"
    )

    exported_package = (
        export_ml_input_package(
            manifest,
            component_directory,
            package_directory,

            point_count_per_part=64,
            sampling_seed=42,
            adjacency_threshold_m=0.0,
        )
    )

    assert exported_package.points.shape == (
        2,
        64,
        3,
    )

    assert (
        exported_package.transforms.shape
        == (2, 4, 4)
    )

    assert (
        exported_package.adjacency.shape
        == (2, 2)
    )

    assert (
        exported_package
        .manifest
        .part_ids
        == [
            "part_0000",
            "part_0001",
        ]
    )

    assert exported_package.adjacency[
        0, 1
    ] == 1

    reloaded_package = (
        MLInputPackage.load(
            package_directory
        )
    )

    assert np.array_equal(
        exported_package.points,
        reloaded_package.points,
    )