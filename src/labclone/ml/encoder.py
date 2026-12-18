"""Point-cloud encoders for LabClone hardware interpretation."""

from __future__ import annotations

import torch
from torch import nn


DEFAULT_PART_EMBEDDING_DIMENSION = 256


class PointCloudPartEncoder(nn.Module):
    """
    Encode one part point cloud into a fixed-dimensional embedding.

    Input shape:
        [batch_size, points_per_part, coordinate_dimension_count]

    Output shape:
        [batch_size, part_embedding_dimension]

    The encoder uses a shared per-point multilayer perceptron followed
    by symmetric max pooling, following the central PointNet idea.
    """

    def __init__(
        self,
        coordinate_dimension_count: int = 3,
        part_embedding_dimension: int = (
            DEFAULT_PART_EMBEDDING_DIMENSION
        ),
    ) -> None:
        super().__init__()

        if coordinate_dimension_count <= 0:
            raise ValueError(
                "coordinate_dimension_count must be positive."
            )

        if part_embedding_dimension <= 0:
            raise ValueError(
                "part_embedding_dimension must be positive."
            )

        self.coordinate_dimension_count = (
            coordinate_dimension_count
        )
        self.part_embedding_dimension = (
            part_embedding_dimension
        )

        self.per_point_feature_network = nn.Sequential(
            nn.Linear(
                coordinate_dimension_count,
                64,
            ),
            nn.ReLU(inplace=True),
            nn.Linear(
                64,
                128,
            ),
            nn.ReLU(inplace=True),
            nn.Linear(
                128,
                part_embedding_dimension,
            ),
            nn.ReLU(inplace=True),
        )

    def forward(
        self,
        part_point_cloud_batch: torch.Tensor,
    ) -> torch.Tensor:
        """
        Encode a batch of part point clouds.

        Parameters
        ----------
        part_point_cloud_batch
            Tensor with shape:
            [batch_size, points_per_part, 3]
        """

        if part_point_cloud_batch.ndim != 3:
            raise ValueError(
                "part_point_cloud_batch must have shape "
                "[batch_size, points_per_part, "
                "coordinate_dimension_count]."
            )

        if (
            part_point_cloud_batch.shape[-1]
            != self.coordinate_dimension_count
        ):
            raise ValueError(
                "Unexpected coordinate dimension count: "
                f"expected "
                f"{self.coordinate_dimension_count}, "
                f"received "
                f"{part_point_cloud_batch.shape[-1]}."
            )

        per_point_feature_batch = (
            self.per_point_feature_network(
                part_point_cloud_batch
            )
        )

        part_embedding_batch = torch.amax(
            per_point_feature_batch,
            dim=1,
        )

        return part_embedding_batch