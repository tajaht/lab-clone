"""Deterministic demonstration components for LabClone validation."""

from pathlib import Path

import numpy as np

import math

from labclone.cad.mesh import write_obj

from labclone.core import (
    Joint,
    RigidBody,
    ScientificComponent,
    Transform,
)

NINETY_DEGREES_ABOUT_Z_QUATERNION = (
    math.sqrt(0.5),
    0.0,
    0.0,
    math.sqrt(0.5),
)


def write_cube_visual_mesh_fixture(
    visual_mesh_file_path: str | Path,
    *,
    half_extent_meters: float = 0.005,
) -> None:
    """Write a deterministic triangulated cube centered at the origin."""

    visual_mesh_file_path = Path(
        visual_mesh_file_path
    )

    visual_mesh_file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    cube_vertex_coordinates_meters = (
        np.asarray(
            [
                [-1, -1, -1],
                [1, -1, -1],
                [1, 1, -1],
                [-1, 1, -1],
                [-1, -1, 1],
                [1, -1, 1],
                [1, 1, 1],
                [-1, 1, 1],
            ],
            dtype=float,
        )
        * half_extent_meters
    )

    cube_triangle_vertex_indices = np.asarray(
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
        visual_mesh_file_path,
        cube_vertex_coordinates_meters,
        cube_triangle_vertex_indices,
    )


def create_fixed_cube_scientific_component(
    component_artifact_directory: Path,
) -> ScientificComponent:
    """Create a fixed cube component for simulator validation."""

    visual_mesh_reference = (
        "meshes/fixed_cube.obj"
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / visual_mesh_reference
    )

    return ScientificComponent(
        id="cmp_fixed_cube_fixture",

        component_type="mujoco_test_fixture",

        bodies=[
            RigidBody(
                id="fixed_cube_body",

                visual_mesh=(
                    visual_mesh_reference
                ),

                local_transform=Transform(),

                # Test-only physical parameters.
                mass=0.1,

                inertia=[
                    1.0e-5,
                    1.0e-5,
                    1.0e-5,
                ],
            )
        ],

        metadata={
            "physical_parameters_are_test_only": True
        },
    )


def create_prismatic_slider_scientific_component(
    component_artifact_directory: Path,
) -> ScientificComponent:
    """Create a manually articulated single-axis slider fixture."""

    base_visual_mesh_reference = (
        "meshes/slider_base.obj"
    )

    carriage_visual_mesh_reference = (
        "meshes/slider_carriage.obj"
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / base_visual_mesh_reference,
        half_extent_meters=0.010,
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / carriage_visual_mesh_reference,
        half_extent_meters=0.005,
    )

    return ScientificComponent(
        id="cmp_prismatic_slider_fixture",

        component_type="single_axis_slider",

        bodies=[
            RigidBody(
                id="slider_base",

                visual_mesh=(
                    base_visual_mesh_reference
                ),

                local_transform=Transform(),

                # Test-only physical parameters.
                mass=1.0,

                inertia=[
                    1.0e-3,
                    1.0e-3,
                    1.0e-3,
                ],
            ),

            RigidBody(
                id="slider_carriage",

                visual_mesh=(
                    carriage_visual_mesh_reference
                ),

                local_transform=Transform(
                    translation=(
                        0.0,
                        0.0,
                        0.020,
                    )
                ),

                # Test-only physical parameters.
                mass=0.1,

                inertia=[
                    1.0e-5,
                    1.0e-5,
                    1.0e-5,
                ],
            ),
        ],

        joints=[
            Joint(
                id="slider_x_joint",

                parent="slider_base",
                child="slider_carriage",

                joint_type="prismatic",

                axis=(
                    1.0,
                    0.0,
                    0.0,
                ),

                lower_limit=-0.05,
                upper_limit=0.05,

                source="manual",
            )
        ],

        metadata={
            "joint_axis_coordinate_frame": (
                "component"
            ),

            "physical_parameters_are_test_only": (
                True
            ),
        },
    )

def create_nested_xyz_stage_scientific_component(
    component_artifact_directory: Path,
) -> ScientificComponent:
    """Create a three-axis nested prismatic stage.

    All joint axes are expressed in the component coordinate frame.

    The moving stage bodies are rotated 90 degrees about the component
    Z axis so the MuJoCo compiler must correctly transform component-frame
    joint axes into each child body's local coordinate frame.
    """

    stage_base_visual_mesh_reference = (
        "meshes/nested_stage_base.obj"
    )

    stage_x_carriage_visual_mesh_reference = (
        "meshes/nested_stage_x_carriage.obj"
    )

    stage_y_carriage_visual_mesh_reference = (
        "meshes/nested_stage_y_carriage.obj"
    )

    stage_z_carriage_visual_mesh_reference = (
        "meshes/nested_stage_z_carriage.obj"
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / stage_base_visual_mesh_reference,
        half_extent_meters=0.012,
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / stage_x_carriage_visual_mesh_reference,
        half_extent_meters=0.009,
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / stage_y_carriage_visual_mesh_reference,
        half_extent_meters=0.007,
    )

    write_cube_visual_mesh_fixture(
        component_artifact_directory
        / stage_z_carriage_visual_mesh_reference,
        half_extent_meters=0.005,
    )

    return ScientificComponent(
        id="cmp_nested_xyz_stage_fixture",

        component_type=(
            "nested_xyz_stage"
        ),

        bodies=[
            RigidBody(
                id="stage_base",

                visual_mesh=(
                    stage_base_visual_mesh_reference
                ),

                local_transform=Transform(),

                # Deterministic test-only physical parameters.
                mass=1.0,

                inertia=[
                    1.0e-3,
                    1.0e-3,
                    1.0e-3,
                ],
            ),

            RigidBody(
                id="stage_x_carriage",

                visual_mesh=(
                    stage_x_carriage_visual_mesh_reference
                ),

                # Component-relative rest pose.
                local_transform=Transform(
                    translation=(
                        0.0,
                        0.0,
                        0.020,
                    ),

                    quaternion=(
                        NINETY_DEGREES_ABOUT_Z_QUATERNION
                    ),
                ),

                mass=0.30,

                inertia=[
                    5.0e-5,
                    5.0e-5,
                    5.0e-5,
                ],
            ),

            RigidBody(
                id="stage_y_carriage",

                visual_mesh=(
                    stage_y_carriage_visual_mesh_reference
                ),

                # This remains component-relative rather than
                # relative to stage_x_carriage.
                local_transform=Transform(
                    translation=(
                        0.0,
                        0.030,
                        0.040,
                    ),

                    quaternion=(
                        NINETY_DEGREES_ABOUT_Z_QUATERNION
                    ),
                ),

                mass=0.20,

                inertia=[
                    3.0e-5,
                    3.0e-5,
                    3.0e-5,
                ],
            ),

            RigidBody(
                id="stage_z_carriage",

                visual_mesh=(
                    stage_z_carriage_visual_mesh_reference
                ),

                # Also component-relative.
                local_transform=Transform(
                    translation=(
                        0.0,
                        0.030,
                        0.060,
                    ),

                    quaternion=(
                        NINETY_DEGREES_ABOUT_Z_QUATERNION
                    ),
                ),

                mass=0.10,

                inertia=[
                    1.0e-5,
                    1.0e-5,
                    1.0e-5,
                ],
            ),
        ],

        joints=[
            Joint(
                id="stage_x_translation_joint",

                parent="stage_base",
                child="stage_x_carriage",

                joint_type="prismatic",

                # Component-frame X axis.
                axis=(
                    1.0,
                    0.0,
                    0.0,
                ),

                lower_limit=-0.030,
                upper_limit=0.030,

                source="manual",
            ),

            Joint(
                id="stage_y_translation_joint",

                parent="stage_x_carriage",
                child="stage_y_carriage",

                joint_type="prismatic",

                # Component-frame Y axis.
                axis=(
                    0.0,
                    1.0,
                    0.0,
                ),

                lower_limit=-0.020,
                upper_limit=0.020,

                source="manual",
            ),

            Joint(
                id="stage_z_translation_joint",

                parent="stage_y_carriage",
                child="stage_z_carriage",

                joint_type="prismatic",

                # Component-frame Z axis.
                axis=(
                    0.0,
                    0.0,
                    1.0,
                ),

                lower_limit=-0.010,
                upper_limit=0.010,

                source="manual",
            ),
        ],

        metadata={
            "joint_axis_coordinate_frame": (
                "component"
            ),

            "physical_parameters_are_test_only": (
                True
            ),

            "fixture_purpose": (
                "nested_prismatic_transform_validation"
            ),
        },
    )