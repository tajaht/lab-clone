import torch

from labclone.ml.dataset import (
    ProceduralArticulationDataset,
    ProceduralJointType,
)


def test_procedural_articulation_dataset_returns_expected_shapes():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=9,
            points_per_part=128,
            random_seed=100,
        )
    )

    articulation_sample = (
        procedural_articulation_dataset[0]
    )

    assert (
        articulation_sample[
            "parent_part_point_cloud"
        ].shape
        == (128, 3)
    )

    assert (
        articulation_sample[
            "child_part_point_cloud"
        ].shape
        == (128, 3)
    )

    assert (
        articulation_sample[
            "ground_truth_joint_axis"
        ].shape
        == (3,)
    )

    assert (
        articulation_sample[
            "ground_truth_joint_type_index"
        ].dtype
        == torch.long
    )


def test_procedural_articulation_dataset_cycles_joint_classes():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=6,
            points_per_part=64,
            random_seed=200,
        )
    )

    generated_joint_type_indices = [
        int(
            procedural_articulation_dataset[
                sample_index
            ][
                "ground_truth_joint_type_index"
            ]
        )
        for sample_index in range(6)
    ]

    expected_joint_type_indices = [
        int(ProceduralJointType.FIXED),
        int(ProceduralJointType.PRISMATIC),
        int(ProceduralJointType.REVOLUTE),
        int(ProceduralJointType.FIXED),
        int(ProceduralJointType.PRISMATIC),
        int(ProceduralJointType.REVOLUTE),
    ]

    assert (
        generated_joint_type_indices
        == expected_joint_type_indices
    )


def test_procedural_articulation_dataset_is_reproducible():
    first_procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=9,
            points_per_part=64,
            random_seed=300,
        )
    )

    second_procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=9,
            points_per_part=64,
            random_seed=300,
        )
    )

    first_articulation_sample = (
        first_procedural_articulation_dataset[4]
    )

    second_articulation_sample = (
        second_procedural_articulation_dataset[4]
    )

    assert torch.equal(
        first_articulation_sample[
            "parent_part_point_cloud"
        ],
        second_articulation_sample[
            "parent_part_point_cloud"
        ],
    )

    assert torch.equal(
        first_articulation_sample[
            "child_part_point_cloud"
        ],
        second_articulation_sample[
            "child_part_point_cloud"
        ],
    )

    assert torch.equal(
        first_articulation_sample[
            "ground_truth_joint_axis"
        ],
        second_articulation_sample[
            "ground_truth_joint_axis"
        ],
    )


def test_procedural_articulation_pair_is_centered_and_scaled():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=9,
            points_per_part=256,
            random_seed=400,
            point_noise_standard_deviation=0.0,
        )
    )

    articulation_sample = (
        procedural_articulation_dataset[1]
    )

    combined_part_point_cloud = torch.cat(
        (
            articulation_sample[
                "parent_part_point_cloud"
            ],
            articulation_sample[
                "child_part_point_cloud"
            ],
        ),
        dim=0,
    )

    combined_point_cloud_centroid = (
        combined_part_point_cloud.mean(dim=0)
    )

    maximum_point_radius = torch.linalg.vector_norm(
        combined_part_point_cloud,
        dim=1,
    ).max()

    assert torch.allclose(
        combined_point_cloud_centroid,
        torch.zeros(3),
        atol=1.0e-5,
    )

    assert torch.isclose(
        maximum_point_radius,
        torch.tensor(1.0),
        atol=1.0e-5,
    )


def test_articulated_samples_have_unit_joint_axes():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=3,
            points_per_part=64,
            random_seed=500,
        )
    )

    for articulated_sample_index in (1, 2):
        articulation_sample = (
            procedural_articulation_dataset[
                articulated_sample_index
            ]
        )

        ground_truth_joint_axis = (
            articulation_sample[
                "ground_truth_joint_axis"
            ]
        )

        ground_truth_joint_axis_norm = (
            torch.linalg.vector_norm(
                ground_truth_joint_axis
            )
        )

        assert bool(
            articulation_sample[
                "has_ground_truth_joint_axis"
            ]
        )

        assert torch.isclose(
            ground_truth_joint_axis_norm,
            torch.tensor(1.0),
            atol=1.0e-5,
        )


def test_fixed_sample_does_not_claim_articulation_axis():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=3,
            points_per_part=64,
            random_seed=600,
        )
    )

    fixed_articulation_sample = (
        procedural_articulation_dataset[0]
    )

    assert not bool(
        fixed_articulation_sample[
            "has_ground_truth_joint_axis"
        ]
    )

    assert torch.equal(
        fixed_articulation_sample[
            "ground_truth_joint_axis"
        ],
        torch.zeros(3),
    )

def test_procedural_dataset_cycles_geometry_families():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=6,
            points_per_part=64,
            random_seed=700,
        )
    )

    generated_geometry_family_indices = [
        int(
            procedural_articulation_dataset[
                sample_index
            ][
                "procedural_geometry_family_index"
            ]
        )
        for sample_index in range(6)
    ]

    assert generated_geometry_family_indices == [
        0,
        0,
        0,
        1,
        1,
        1,
    ]