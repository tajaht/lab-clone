from __future__ import annotations

from enum import IntEnum
import math

import numpy as np
import torch
from torch.utils.data import Dataset


class ProceduralJointType(IntEnum):
    """Integer labels used by the procedural articulation dataset."""

    FIXED = 0
    PRISMATIC = 1
    REVOLUTE = 2


JOINT_TYPE_NAME_BY_INDEX: dict[int, str] = {
    ProceduralJointType.FIXED: "fixed",
    ProceduralJointType.PRISMATIC: "prismatic",
    ProceduralJointType.REVOLUTE: "revolute",
}

PROCEDURAL_GEOMETRY_FAMILY_COUNT = 2


def _sample_cuboid_surface_points(
    random_generator: np.random.Generator,
    point_count: int,
    cuboid_dimensions: tuple[float, float, float],
    cuboid_center: tuple[float, float, float],
) -> np.ndarray:
    """Sample approximately area-weighted points from a cuboid surface."""

    half_extents = np.asarray(cuboid_dimensions, dtype=np.float64) / 2.0
    cuboid_center_array = np.asarray(cuboid_center, dtype=np.float64)

    if np.any(half_extents <= 0.0):
        raise ValueError("Cuboid dimensions must all be positive.")

    if point_count <= 0:
        raise ValueError("point_count must be positive.")

    face_area_by_normal_axis = np.asarray(
        [
            half_extents[1] * half_extents[2],
            half_extents[0] * half_extents[2],
            half_extents[0] * half_extents[1],
        ],
        dtype=np.float64,
    )

    face_axis_probabilities = (
        face_area_by_normal_axis / face_area_by_normal_axis.sum()
    )

    selected_normal_axes = random_generator.choice(
        3,
        size=point_count,
        p=face_axis_probabilities,
    )

    selected_face_signs = random_generator.choice(
        np.asarray([-1.0, 1.0]),
        size=point_count,
    )

    sampled_surface_points = random_generator.uniform(
        low=-1.0,
        high=1.0,
        size=(point_count, 3),
    )

    sampled_surface_points *= half_extents

    sampled_surface_points[
        np.arange(point_count),
        selected_normal_axes,
    ] = (
        selected_face_signs
        * half_extents[selected_normal_axes]
    )

    sampled_surface_points += cuboid_center_array

    return sampled_surface_points


def _sample_cylinder_surface_points_along_y_axis(
    random_generator: np.random.Generator,
    point_count: int,
    cylinder_radius: float,
    cylinder_length: float,
    cylinder_center: tuple[float, float, float],
) -> np.ndarray:
    """Sample points from the curved surface of a Y-axis cylinder."""

    if cylinder_radius <= 0.0:
        raise ValueError("cylinder_radius must be positive.")

    if cylinder_length <= 0.0:
        raise ValueError("cylinder_length must be positive.")

    cylinder_center_array = np.asarray(
        cylinder_center,
        dtype=np.float64,
    )

    angular_coordinates_radians = random_generator.uniform(
        low=0.0,
        high=2.0 * math.pi,
        size=point_count,
    )

    cylinder_y_coordinates = random_generator.uniform(
        low=-cylinder_length / 2.0,
        high=cylinder_length / 2.0,
        size=point_count,
    )

    cylinder_x_coordinates = (
        cylinder_radius * np.cos(angular_coordinates_radians)
    )

    cylinder_z_coordinates = (
        cylinder_radius * np.sin(angular_coordinates_radians)
    )

    sampled_surface_points = np.column_stack(
        (
            cylinder_x_coordinates,
            cylinder_y_coordinates,
            cylinder_z_coordinates,
        )
    )

    sampled_surface_points += cylinder_center_array

    return sampled_surface_points


def _generate_random_rotation_matrix(
    random_generator: np.random.Generator,
) -> np.ndarray:
    """Generate a uniformly distributed three-dimensional rotation matrix."""

    first_uniform_random_value = random_generator.random()
    second_uniform_random_value = random_generator.random()
    third_uniform_random_value = random_generator.random()

    quaternion_x = (
        math.sqrt(1.0 - first_uniform_random_value)
        * math.sin(
            2.0 * math.pi * second_uniform_random_value
        )
    )

    quaternion_y = (
        math.sqrt(1.0 - first_uniform_random_value)
        * math.cos(
            2.0 * math.pi * second_uniform_random_value
        )
    )

    quaternion_z = (
        math.sqrt(first_uniform_random_value)
        * math.sin(
            2.0 * math.pi * third_uniform_random_value
        )
    )

    quaternion_w = (
        math.sqrt(first_uniform_random_value)
        * math.cos(
            2.0 * math.pi * third_uniform_random_value
        )
    )

    rotation_matrix = np.asarray(
        [
            [
                1.0
                - 2.0
                * (
                    quaternion_y**2
                    + quaternion_z**2
                ),
                2.0
                * (
                    quaternion_x * quaternion_y
                    - quaternion_z * quaternion_w
                ),
                2.0
                * (
                    quaternion_x * quaternion_z
                    + quaternion_y * quaternion_w
                ),
            ],
            [
                2.0
                * (
                    quaternion_x * quaternion_y
                    + quaternion_z * quaternion_w
                ),
                1.0
                - 2.0
                * (
                    quaternion_x**2
                    + quaternion_z**2
                ),
                2.0
                * (
                    quaternion_y * quaternion_z
                    - quaternion_x * quaternion_w
                ),
            ],
            [
                2.0
                * (
                    quaternion_x * quaternion_z
                    - quaternion_y * quaternion_w
                ),
                2.0
                * (
                    quaternion_y * quaternion_z
                    + quaternion_x * quaternion_w
                ),
                1.0
                - 2.0
                * (
                    quaternion_x**2
                    + quaternion_y**2
                ),
            ],
        ],
        dtype=np.float64,
    )

    return rotation_matrix


def _apply_rigid_transform(
    point_cloud: np.ndarray,
    rotation_matrix: np.ndarray,
    translation_vector: np.ndarray,
) -> np.ndarray:
    """Apply a rigid transform to row-major XYZ point coordinates."""

    transformed_point_cloud = (
        rotation_matrix @ point_cloud.T
    ).T

    transformed_point_cloud += translation_vector

    return transformed_point_cloud


def _normalize_part_pair_point_clouds(
    parent_part_point_cloud: np.ndarray,
    child_part_point_cloud: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Normalize a parent-child pair together.

    The combined centroid is moved to the origin and the maximum
    point radius becomes one. Relative part placement is preserved.
    """

    combined_part_point_cloud = np.concatenate(
        (
            parent_part_point_cloud,
            child_part_point_cloud,
        ),
        axis=0,
    )

    combined_point_cloud_centroid = (
        combined_part_point_cloud.mean(
            axis=0,
            keepdims=True,
        )
    )

    centered_parent_part_point_cloud = (
        parent_part_point_cloud
        - combined_point_cloud_centroid
    )

    centered_child_part_point_cloud = (
        child_part_point_cloud
        - combined_point_cloud_centroid
    )

    centered_combined_part_point_cloud = np.concatenate(
        (
            centered_parent_part_point_cloud,
            centered_child_part_point_cloud,
        ),
        axis=0,
    )

    maximum_point_radius = np.linalg.norm(
        centered_combined_part_point_cloud,
        axis=1,
    ).max()

    if maximum_point_radius <= 1.0e-12:
        raise ValueError(
            "Cannot normalize a degenerate point-cloud pair."
        )

    normalized_parent_part_point_cloud = (
        centered_parent_part_point_cloud
        / maximum_point_radius
    )

    normalized_child_part_point_cloud = (
        centered_child_part_point_cloud
        / maximum_point_radius
    )

    return (
        normalized_parent_part_point_cloud.astype(
            np.float32
        ),
        normalized_child_part_point_cloud.astype(
            np.float32
        ),
    )


def _generate_fixed_joint_geometry(
    random_generator: np.random.Generator,
    points_per_part: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, bool]:
    """Generate a rigidly attached block-and-base mechanism."""

    parent_part_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=points_per_part,
            cuboid_dimensions=(1.20, 0.90, 0.24),
            cuboid_center=(0.0, 0.0, -0.12),
        )
    )

    child_part_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=points_per_part,
            cuboid_dimensions=(0.62, 0.54, 0.36),
            cuboid_center=(0.0, 0.0, 0.18),
        )
    )

    ground_truth_joint_axis = np.zeros(
        3,
        dtype=np.float64,
    )

    return (
        parent_part_point_cloud,
        child_part_point_cloud,
        ground_truth_joint_axis,
        False,
    )

def _generate_fixed_bracket_geometry(
    random_generator: np.random.Generator,
    points_per_part: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, bool]:
    """Generate a rigid bracket-and-mounted-block assembly."""

    base_plate_point_count = int(
        points_per_part * 0.60
    )

    upright_support_point_count = (
        points_per_part
        - base_plate_point_count
    )

    base_length = random_generator.uniform(
        0.90,
        1.30,
    )

    base_width = random_generator.uniform(
        0.70,
        1.00,
    )

    parent_base_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=base_plate_point_count,
            cuboid_dimensions=(
                base_length,
                base_width,
                0.16,
            ),
            cuboid_center=(
                0.0,
                0.0,
                0.0,
            ),
        )
    )

    parent_upright_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=(
                upright_support_point_count
            ),
            cuboid_dimensions=(
                0.18,
                base_width * 0.75,
                0.62,
            ),
            cuboid_center=(
                -base_length * 0.33,
                0.0,
                0.31,
            ),
        )
    )

    parent_part_point_cloud = np.concatenate(
        (
            parent_base_point_cloud,
            parent_upright_point_cloud,
        ),
        axis=0,
    )

    child_part_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=points_per_part,
            cuboid_dimensions=(
                random_generator.uniform(
                    0.35,
                    0.55,
                ),
                random_generator.uniform(
                    0.35,
                    0.55,
                ),
                random_generator.uniform(
                    0.30,
                    0.48,
                ),
            ),
            cuboid_center=(
                -base_length * 0.18,
                0.0,
                0.42,
            ),
        )
    )

    ground_truth_joint_axis = np.zeros(
        3,
        dtype=np.float64,
    )

    return (
        parent_part_point_cloud,
        child_part_point_cloud,
        ground_truth_joint_axis,
        False,
    )

def _generate_prismatic_stage_geometry(
    random_generator: np.random.Generator,
    points_per_part: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, bool]:
    """
    Generate a CAD-like linear stage with base, guide rails,
    and a translated carriage.
    """

    base_point_count = int(
        points_per_part * 0.40
    )

    first_rail_point_count = int(
        points_per_part * 0.30
    )

    second_rail_point_count = (
        points_per_part
        - base_point_count
        - first_rail_point_count
    )

    stage_length = random_generator.uniform(
        1.20,
        1.80,
    )

    stage_width = random_generator.uniform(
        0.65,
        0.95,
    )

    rail_separation = random_generator.uniform(
        0.30,
        0.48,
    )

    parent_base_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=base_point_count,
            cuboid_dimensions=(
                stage_length,
                stage_width,
                0.14,
            ),
            cuboid_center=(
                0.0,
                0.0,
                0.0,
            ),
        )
    )

    first_guide_rail_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=(
                first_rail_point_count
            ),
            cuboid_dimensions=(
                stage_length * 0.92,
                0.09,
                0.14,
            ),
            cuboid_center=(
                0.0,
                rail_separation / 2.0,
                0.14,
            ),
        )
    )

    second_guide_rail_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=(
                second_rail_point_count
            ),
            cuboid_dimensions=(
                stage_length * 0.92,
                0.09,
                0.14,
            ),
            cuboid_center=(
                0.0,
                -rail_separation / 2.0,
                0.14,
            ),
        )
    )

    parent_part_point_cloud = np.concatenate(
        (
            parent_base_point_cloud,
            first_guide_rail_point_cloud,
            second_guide_rail_point_cloud,
        ),
        axis=0,
    )

    carriage_position_along_stage = (
        random_generator.uniform(
            low=-stage_length * 0.25,
            high=stage_length * 0.25,
        )
    )

    carriage_body_point_count = int(
        points_per_part * 0.70
    )

    first_guide_block_point_count = int(
        points_per_part * 0.15
    )

    second_guide_block_point_count = (
        points_per_part
        - carriage_body_point_count
        - first_guide_block_point_count
    )

    carriage_length = (
        random_generator.uniform(
            0.32,
            0.55,
        )
    )

    carriage_width = (
        stage_width * random_generator.uniform(
            0.55,
            0.75,
        )
    )

    carriage_body_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=(
                carriage_body_point_count
            ),
            cuboid_dimensions=(
                carriage_length,
                carriage_width,
                0.20,
            ),
            cuboid_center=(
                carriage_position_along_stage,
                0.0,
                0.29,
            ),
        )
    )

    first_carriage_guide_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=(
                first_guide_block_point_count
            ),
            cuboid_dimensions=(
                carriage_length * 0.70,
                0.11,
                0.10,
            ),
            cuboid_center=(
                carriage_position_along_stage,
                rail_separation / 2.0,
                0.19,
            ),
        )
    )

    second_carriage_guide_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=(
                second_guide_block_point_count
            ),
            cuboid_dimensions=(
                carriage_length * 0.70,
                0.11,
                0.10,
            ),
            cuboid_center=(
                carriage_position_along_stage,
                -rail_separation / 2.0,
                0.19,
            ),
        )
    )

    child_part_point_cloud = np.concatenate(
        (
            carriage_body_point_cloud,
            first_carriage_guide_point_cloud,
            second_carriage_guide_point_cloud,
        ),
        axis=0,
    )

    ground_truth_joint_axis = np.asarray(
        [
            1.0,
            0.0,
            0.0,
        ],
        dtype=np.float64,
    )

    return (
        parent_part_point_cloud,
        child_part_point_cloud,
        ground_truth_joint_axis,
        True,
    )


def _generate_prismatic_joint_geometry(
    random_generator: np.random.Generator,
    points_per_part: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, bool]:
    """Generate a carriage moving along a linear guide rail."""

    rail_point_count = int(points_per_part * 0.65)
    support_point_count = points_per_part - rail_point_count

    guide_rail_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=rail_point_count,
            cuboid_dimensions=(1.60, 0.18, 0.18),
            cuboid_center=(0.0, 0.0, 0.18),
        )
    )

    support_base_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=support_point_count,
            cuboid_dimensions=(1.72, 0.66, 0.16),
            cuboid_center=(0.0, 0.0, 0.0),
        )
    )

    parent_part_point_cloud = np.concatenate(
        (
            guide_rail_point_cloud,
            support_base_point_cloud,
        ),
        axis=0,
    )

    carriage_position_along_rail = (
        random_generator.uniform(
            low=-0.38,
            high=0.38,
        )
    )

    child_part_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=points_per_part,
            cuboid_dimensions=(0.40, 0.48, 0.32),
            cuboid_center=(
                carriage_position_along_rail,
                0.0,
                0.21,
            ),
        )
    )

    ground_truth_joint_axis = np.asarray(
        [1.0, 0.0, 0.0],
        dtype=np.float64,
    )

    return (
        parent_part_point_cloud,
        child_part_point_cloud,
        ground_truth_joint_axis,
        True,
    )


def _generate_revolute_joint_geometry(
    random_generator: np.random.Generator,
    points_per_part: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, bool]:
    """Generate a simple hinge-and-arm mechanism."""

    hinge_point_count = int(points_per_part * 0.35)
    structural_point_count = (
        points_per_part - hinge_point_count
    )

    parent_support_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=structural_point_count,
            cuboid_dimensions=(0.46, 0.72, 0.42),
            cuboid_center=(-0.23, 0.0, 0.0),
        )
    )

    parent_hinge_point_cloud = (
        _sample_cylinder_surface_points_along_y_axis(
            random_generator=random_generator,
            point_count=hinge_point_count,
            cylinder_radius=0.16,
            cylinder_length=0.58,
            cylinder_center=(0.0, 0.0, 0.12),
        )
    )

    parent_part_point_cloud = np.concatenate(
        (
            parent_support_point_cloud,
            parent_hinge_point_cloud,
        ),
        axis=0,
    )

    child_arm_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=structural_point_count,
            cuboid_dimensions=(0.88, 0.22, 0.18),
            cuboid_center=(0.44, 0.0, 0.12),
        )
    )

    child_hinge_point_cloud = (
        _sample_cylinder_surface_points_along_y_axis(
            random_generator=random_generator,
            point_count=hinge_point_count,
            cylinder_radius=0.13,
            cylinder_length=0.52,
            cylinder_center=(0.0, 0.0, 0.12),
        )
    )

    child_part_point_cloud = np.concatenate(
        (
            child_arm_point_cloud,
            child_hinge_point_cloud,
        ),
        axis=0,
    )

    ground_truth_joint_axis = np.asarray(
        [0.0, 1.0, 0.0],
        dtype=np.float64,
    )

    return (
        parent_part_point_cloud,
        child_part_point_cloud,
        ground_truth_joint_axis,
        True,
    )

def _generate_revolute_bracket_geometry(
    random_generator: np.random.Generator,
    points_per_part: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, bool]:
    """Generate a pivot bracket and rotating arm."""

    parent_support_point_count = int(
        points_per_part * 0.60
    )

    parent_pivot_point_count = (
        points_per_part
        - parent_support_point_count
    )

    pivot_radius = random_generator.uniform(
        0.10,
        0.18,
    )

    parent_support_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=(
                parent_support_point_count
            ),
            cuboid_dimensions=(
                random_generator.uniform(
                    0.55,
                    0.80,
                ),
                random_generator.uniform(
                    0.55,
                    0.80,
                ),
                random_generator.uniform(
                    0.28,
                    0.42,
                ),
            ),
            cuboid_center=(
                -0.25,
                0.0,
                0.0,
            ),
        )
    )

    parent_pivot_point_cloud = (
        _sample_cylinder_surface_points_along_y_axis(
            random_generator=random_generator,
            point_count=(
                parent_pivot_point_count
            ),
            cylinder_radius=(
                pivot_radius
            ),
            cylinder_length=(
                random_generator.uniform(
                    0.40,
                    0.62,
                )
            ),
            cylinder_center=(
                0.0,
                0.0,
                0.12,
            ),
        )
    )

    parent_part_point_cloud = np.concatenate(
        (
            parent_support_point_cloud,
            parent_pivot_point_cloud,
        ),
        axis=0,
    )

    child_arm_point_count = int(
        points_per_part * 0.72
    )

    child_pivot_point_count = (
        points_per_part
        - child_arm_point_count
    )

    arm_length = random_generator.uniform(
        0.70,
        1.10,
    )

    child_arm_point_cloud = (
        _sample_cuboid_surface_points(
            random_generator=random_generator,
            point_count=child_arm_point_count,
            cuboid_dimensions=(
                arm_length,
                random_generator.uniform(
                    0.14,
                    0.24,
                ),
                random_generator.uniform(
                    0.12,
                    0.22,
                ),
            ),
            cuboid_center=(
                arm_length / 2.0,
                0.0,
                0.12,
            ),
        )
    )

    child_pivot_point_cloud = (
        _sample_cylinder_surface_points_along_y_axis(
            random_generator=random_generator,
            point_count=(
                child_pivot_point_count
            ),
            cylinder_radius=(
                pivot_radius * 0.82
            ),
            cylinder_length=(
                random_generator.uniform(
                    0.34,
                    0.54,
                )
            ),
            cylinder_center=(
                0.0,
                0.0,
                0.12,
            ),
        )
    )

    child_part_point_cloud = np.concatenate(
        (
            child_arm_point_cloud,
            child_pivot_point_cloud,
        ),
        axis=0,
    )

    ground_truth_joint_axis = np.asarray(
        [
            0.0,
            1.0,
            0.0,
        ],
        dtype=np.float64,
    )

    return (
        parent_part_point_cloud,
        child_part_point_cloud,
        ground_truth_joint_axis,
        True,
    )


class ProceduralArticulationDataset(Dataset):
    """
    Procedural parent-child articulation dataset.

    This dataset is intended to validate LabClone's ML training
    pipeline before using PartNet-Mobility or scientific hardware.

    Each sample returns:
        parent_part_point_cloud:
            [points_per_part, 3]

        child_part_point_cloud:
            [points_per_part, 3]

        ground_truth_joint_type_index:
            scalar integer

        ground_truth_joint_axis:
            [3]

        has_ground_truth_joint_axis:
            scalar Boolean
    """

    def __init__(
        self,
        sample_count: int,
        points_per_part: int = 512,
        random_seed: int = 1729,
        point_noise_standard_deviation: float = 0.005,
    ) -> None:
        if sample_count <= 0:
            raise ValueError(
                "sample_count must be positive."
            )

        if points_per_part < 32:
            raise ValueError(
                "points_per_part must be at least 32."
            )

        if point_noise_standard_deviation < 0.0:
            raise ValueError(
                "point_noise_standard_deviation "
                "cannot be negative."
            )

        self.sample_count = sample_count
        self.points_per_part = points_per_part
        self.random_seed = random_seed
        self.point_noise_standard_deviation = (
            point_noise_standard_deviation
        )

    def __len__(self) -> int:
        return self.sample_count

    def __getitem__(
        self,
        sample_index: int,
    ) -> dict[str, torch.Tensor]:
        if sample_index < 0 or sample_index >= self.sample_count:
            raise IndexError(
                f"sample_index {sample_index} is out of range."
            )

        sample_random_generator = (
            np.random.default_rng(
                self.random_seed + sample_index
            )
        )

        ground_truth_joint_type = (
            ProceduralJointType(
                sample_index
                % len(ProceduralJointType)
            )
        )

        procedural_geometry_family_index = (
            (
                sample_index
                // len(ProceduralJointType)
            )
            % PROCEDURAL_GEOMETRY_FAMILY_COUNT
        )

        if (
            ground_truth_joint_type
            == ProceduralJointType.FIXED
        ):
            if procedural_geometry_family_index == 0:
                geometry_generator = (
                    _generate_fixed_joint_geometry
                )
            else:
                geometry_generator = (
                    _generate_fixed_bracket_geometry
                )

        elif (
            ground_truth_joint_type
            == ProceduralJointType.PRISMATIC
        ):
            if procedural_geometry_family_index == 0:
                geometry_generator = (
                    _generate_prismatic_joint_geometry
                )
            else:
                geometry_generator = (
                    _generate_prismatic_stage_geometry
                )

        else:
            if procedural_geometry_family_index == 0:
                geometry_generator = (
                    _generate_revolute_joint_geometry
                )
            else:
                geometry_generator = (
                    _generate_revolute_bracket_geometry
                )

        (
            parent_part_point_cloud,
            child_part_point_cloud,
            ground_truth_joint_axis,
            has_ground_truth_joint_axis,
        ) = geometry_generator(
            random_generator=sample_random_generator,
            points_per_part=self.points_per_part,
        )

        global_rotation_matrix = (
            _generate_random_rotation_matrix(
                random_generator=sample_random_generator
            )
        )

        global_translation_vector = (
            sample_random_generator.uniform(
                low=-0.25,
                high=0.25,
                size=3,
            )
        )

        transformed_parent_part_point_cloud = (
            _apply_rigid_transform(
                point_cloud=parent_part_point_cloud,
                rotation_matrix=global_rotation_matrix,
                translation_vector=global_translation_vector,
            )
        )

        transformed_child_part_point_cloud = (
            _apply_rigid_transform(
                point_cloud=child_part_point_cloud,
                rotation_matrix=global_rotation_matrix,
                translation_vector=global_translation_vector,
            )
        )

        if (
            self.point_noise_standard_deviation
            > 0.0
        ):
            transformed_parent_part_point_cloud += (
                sample_random_generator.normal(
                    loc=0.0,
                    scale=(
                        self.point_noise_standard_deviation
                    ),
                    size=(
                        transformed_parent_part_point_cloud.shape
                    ),
                )
            )

            transformed_child_part_point_cloud += (
                sample_random_generator.normal(
                    loc=0.0,
                    scale=(
                        self.point_noise_standard_deviation
                    ),
                    size=(
                        transformed_child_part_point_cloud.shape
                    ),
                )
            )

        (
            normalized_parent_part_point_cloud,
            normalized_child_part_point_cloud,
        ) = _normalize_part_pair_point_clouds(
            parent_part_point_cloud=(
                transformed_parent_part_point_cloud
            ),
            child_part_point_cloud=(
                transformed_child_part_point_cloud
            ),
        )

        if has_ground_truth_joint_axis:
            transformed_ground_truth_joint_axis = (
                global_rotation_matrix
                @ ground_truth_joint_axis
            )

            transformed_ground_truth_joint_axis /= (
                np.linalg.norm(
                    transformed_ground_truth_joint_axis
                )
            )
        else:
            transformed_ground_truth_joint_axis = (
                np.zeros(
                    3,
                    dtype=np.float64,
                )
            )

        return {
            "parent_part_point_cloud": (
                torch.from_numpy(
                    normalized_parent_part_point_cloud
                )
            ),
            "child_part_point_cloud": (
                torch.from_numpy(
                    normalized_child_part_point_cloud
                )
            ),
            "ground_truth_joint_type_index": (
                torch.tensor(
                    int(ground_truth_joint_type),
                    dtype=torch.long,
                )
            ),
            "ground_truth_joint_axis": (
                torch.tensor(
                    transformed_ground_truth_joint_axis,
                    dtype=torch.float32,
                )
            ),
            "has_ground_truth_joint_axis": (
                torch.tensor(
                    has_ground_truth_joint_axis,
                    dtype=torch.bool,
                )
            ),
            "procedural_geometry_family_index": (
                torch.tensor(
                    procedural_geometry_family_index,
                    dtype=torch.long,
                )
            ),
        }