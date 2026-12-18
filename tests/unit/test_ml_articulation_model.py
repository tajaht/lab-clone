import torch
from torch.utils.data import DataLoader

from labclone.ml.articulation import (
    JOINT_TYPE_CLASS_COUNT,
    PartPairArticulationClassifier,
)
from labclone.ml.dataset import (
    ProceduralArticulationDataset,
)
from labclone.ml.encoder import (
    PointCloudPartEncoder,
)


def test_point_cloud_part_encoder_returns_expected_embedding_shape():
    point_cloud_part_encoder = PointCloudPartEncoder(
        part_embedding_dimension=128,
    )

    part_point_cloud_batch = torch.randn(
        4,
        256,
        3,
    )

    part_embedding_batch = (
        point_cloud_part_encoder(
            part_point_cloud_batch
        )
    )

    assert part_embedding_batch.shape == (
        4,
        128,
    )


def test_point_cloud_part_encoder_is_invariant_to_point_order():
    point_cloud_part_encoder = PointCloudPartEncoder(
        part_embedding_dimension=128,
    )

    point_cloud_part_encoder.eval()

    part_point_cloud_batch = torch.randn(
        2,
        128,
        3,
    )

    point_permutation = torch.randperm(
        part_point_cloud_batch.shape[1]
    )

    permuted_part_point_cloud_batch = (
        part_point_cloud_batch[
            :,
            point_permutation,
            :,
        ]
    )

    with torch.no_grad():
        original_part_embeddings = (
            point_cloud_part_encoder(
                part_point_cloud_batch
            )
        )

        permuted_part_embeddings = (
            point_cloud_part_encoder(
                permuted_part_point_cloud_batch
            )
        )

    assert torch.allclose(
        original_part_embeddings,
        permuted_part_embeddings,
        atol=1.0e-6,
    )


def test_articulation_classifier_returns_three_class_logits():
    articulation_classifier = (
        PartPairArticulationClassifier()
    )

    parent_part_point_cloud_batch = torch.randn(
        5,
        128,
        3,
    )

    child_part_point_cloud_batch = torch.randn(
        5,
        128,
        3,
    )

    joint_type_logits = articulation_classifier(
        parent_part_point_cloud_batch,
        child_part_point_cloud_batch,
    )

    assert joint_type_logits.shape == (
        5,
        JOINT_TYPE_CLASS_COUNT,
    )


def test_articulation_classifier_accepts_procedural_dataset_batch():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=12,
            points_per_part=128,
            random_seed=700,
        )
    )

    articulation_data_loader = DataLoader(
        procedural_articulation_dataset,
        batch_size=4,
        shuffle=False,
    )

    articulation_batch = next(
        iter(articulation_data_loader)
    )

    articulation_classifier = (
        PartPairArticulationClassifier()
    )

    joint_type_logits = articulation_classifier(
        articulation_batch[
            "parent_part_point_cloud"
        ],
        articulation_batch[
            "child_part_point_cloud"
        ],
    )

    assert joint_type_logits.shape == (
        4,
        JOINT_TYPE_CLASS_COUNT,
    )


def test_articulation_classifier_supports_backward_pass():
    procedural_articulation_dataset = (
        ProceduralArticulationDataset(
            sample_count=12,
            points_per_part=128,
            random_seed=800,
        )
    )

    articulation_data_loader = DataLoader(
        procedural_articulation_dataset,
        batch_size=6,
        shuffle=False,
    )

    articulation_batch = next(
        iter(articulation_data_loader)
    )

    articulation_classifier = (
        PartPairArticulationClassifier()
    )

    joint_type_logits = articulation_classifier(
        articulation_batch[
            "parent_part_point_cloud"
        ],
        articulation_batch[
            "child_part_point_cloud"
        ],
    )

    classification_loss_function = (
        torch.nn.CrossEntropyLoss()
    )

    joint_type_classification_loss = (
        classification_loss_function(
            joint_type_logits,
            articulation_batch[
                "ground_truth_joint_type_index"
            ],
        )
    )

    joint_type_classification_loss.backward()

    trainable_parameters_with_gradients = [
        trainable_parameter
        for trainable_parameter
        in articulation_classifier.parameters()
        if trainable_parameter.grad is not None
    ]

    assert (
        len(
            trainable_parameters_with_gradients
        )
        > 0
    )

    assert torch.isfinite(
        joint_type_classification_loss
    )


def test_articulation_classifier_is_invariant_to_part_order():
    articulation_classifier = (
        PartPairArticulationClassifier()
    )

    articulation_classifier.eval()

    first_part_point_cloud_batch = torch.randn(
        4,
        128,
        3,
    )

    second_part_point_cloud_batch = torch.randn(
        4,
        128,
        3,
    )

    with torch.no_grad():
        first_to_second_joint_type_logits = (
            articulation_classifier(
                first_part_point_cloud_batch,
                second_part_point_cloud_batch,
            )
        )

        second_to_first_joint_type_logits = (
            articulation_classifier(
                second_part_point_cloud_batch,
                first_part_point_cloud_batch,
            )
        )

    assert torch.allclose(
        first_to_second_joint_type_logits,
        second_to_first_joint_type_logits,
        atol=1.0e-6,
    )