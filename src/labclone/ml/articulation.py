"""Supervised articulation models for LabClone."""

from __future__ import annotations

import torch
from torch import nn

from labclone.ml.encoder import (
    DEFAULT_PART_EMBEDDING_DIMENSION,
    PointCloudPartEncoder,
)


JOINT_TYPE_CLASS_COUNT = 3


class PartPairArticulationClassifier(nn.Module):
    """
    Classify the mechanical relationship between two candidate parts.

    Joint-type class ordering:

        0 -> fixed
        1 -> prismatic
        2 -> revolute

    Parent and child parts are encoded using the same point-cloud
    encoder weights.
    """

    def __init__(
        self,
        part_embedding_dimension: int = (
            DEFAULT_PART_EMBEDDING_DIMENSION
        ),
        classifier_hidden_dimension: int = 256,
        dropout_probability: float = 0.10,
        joint_type_class_count: int = (
            JOINT_TYPE_CLASS_COUNT
        ),
    ) -> None:
        super().__init__()

        if classifier_hidden_dimension <= 0:
            raise ValueError(
                "classifier_hidden_dimension must be positive."
            )

        if not 0.0 <= dropout_probability < 1.0:
            raise ValueError(
                "dropout_probability must satisfy "
                "0 <= probability < 1."
            )

        if joint_type_class_count <= 1:
            raise ValueError(
                "joint_type_class_count must be greater than one."
            )

        self.part_embedding_dimension = (
            part_embedding_dimension
        )
        self.joint_type_class_count = (
            joint_type_class_count
        )

        self.part_encoder = PointCloudPartEncoder(
            part_embedding_dimension=(
                part_embedding_dimension
            ),
        )

        part_pair_feature_dimension = (
            part_embedding_dimension * 3
        )

        self.joint_type_classification_head = (
            nn.Sequential(
                nn.Linear(
                    part_pair_feature_dimension,
                    classifier_hidden_dimension,
                ),
                nn.ReLU(inplace=True),
                nn.Dropout(
                    p=dropout_probability,
                ),
                nn.Linear(
                    classifier_hidden_dimension,
                    128,
                ),
                nn.ReLU(inplace=True),
                nn.Linear(
                    128,
                    joint_type_class_count,
                ),
            )
        )

    def forward(
        self,
        parent_part_point_cloud_batch: torch.Tensor,
        child_part_point_cloud_batch: torch.Tensor,
    ) -> torch.Tensor:
        """
        Return joint-type logits for candidate parent/child pairs.

        Both input tensors must have shape:

            [batch_size, points_per_part, 3]

        Returned logits have shape:

            [batch_size, joint_type_class_count]
        """

        if (
            parent_part_point_cloud_batch.shape
            != child_part_point_cloud_batch.shape
        ):
            raise ValueError(
                "Parent and child point-cloud batches "
                "must have identical shapes."
            )

        parent_part_embedding_batch = (
            self.part_encoder(
                parent_part_point_cloud_batch
            )
        )

        child_part_embedding_batch = (
            self.part_encoder(
                child_part_point_cloud_batch
            )
        )

        embedding_sum_batch = (
            parent_part_embedding_batch
            + child_part_embedding_batch
        )

        absolute_embedding_difference_batch = (
            torch.abs(
                parent_part_embedding_batch
                - child_part_embedding_batch
            )
        )

        embedding_elementwise_product_batch = (
            parent_part_embedding_batch
            * child_part_embedding_batch
        )

        part_pair_feature_batch = torch.cat(
            (
                embedding_sum_batch,
                absolute_embedding_difference_batch,
                embedding_elementwise_product_batch,
            ),
            dim=1,
        )

        joint_type_logits = (
            self.joint_type_classification_head(
                part_pair_feature_batch
            )
        )

        return joint_type_logits