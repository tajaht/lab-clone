from __future__ import annotations

from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from labclone.capabilities.afm import (
    AFMCapability,
    AFMContactModeConfiguration,
    AFMRasterScientificResult,
    AFMSampleState,
)
from labclone.integration.afm_stage import (
    AFMStagePose,
    AFMStagePosition,
)


FloatArray = NDArray[np.float64]


class AFMStageRuntimeBinding(Protocol):
    """Mechanical runtime surface required by AFM integration."""

    def set_position(
        self,
        *,
        x_position_meters: float,
        y_position_meters: float,
        z_position_meters: float,
    ) -> AFMStagePose:
        ...

    def reset_to_nominal_position(
        self,
    ) -> AFMStagePose:
        ...


class AFMExperimentIntegrationError(
    RuntimeError
):
    """Raised when AFM science and apparatus execution cannot be integrated."""


class AFMExperimentOrchestrator:
    """
    Coordinate Track C AFM science with Track A apparatus mechanics.

    Current hackathon coupling mode:

        1. Track C performs the validated scientific raster.
        2. The exact resulting X/Y/actual-Z trajectory is replayed through
           Track A.
        3. HWM003 world position is recorded for every acquisition pixel.
        4. Apparatus channels and coupling metadata are attached to a copy
           of the existing Track C xarray dataset.

    No AFM physics are duplicated here.
    """

    def __init__(
        self,
        *,
        afm_capability: AFMCapability,
        stage_runtime_binding: AFMStageRuntimeBinding,
    ) -> None:
        self._afm_capability = (
            afm_capability
        )

        self._stage_runtime_binding = (
            stage_runtime_binding
        )

    def run_contact_mode_raster(
        self,
        *,
        afm_sample_state: AFMSampleState,
        configuration: AFMContactModeConfiguration,
    ) -> AFMRasterScientificResult:
        scientific_result = (
            self._afm_capability
            .run_raster_scan(
                afm_sample_state=(
                    afm_sample_state
                ),
                configuration=configuration,
            )
        )

        (
            x_coordinates_meters,
            y_coordinates_meters,
            actual_scanner_z_position_meters,
        ) = _extract_scientific_trajectory(
            scientific_result
        )

        _validate_trajectory_shape(
            x_coordinates_meters=(
                x_coordinates_meters
            ),
            y_coordinates_meters=(
                y_coordinates_meters
            ),
            actual_scanner_z_position_meters=(
                actual_scanner_z_position_meters
            ),
        )

        _validate_complete_trajectory_before_execution(
            stage_runtime_binding=(
                self._stage_runtime_binding
            ),
            x_coordinates_meters=(
                x_coordinates_meters
            ),
            y_coordinates_meters=(
                y_coordinates_meters
            ),
            actual_scanner_z_position_meters=(
                actual_scanner_z_position_meters
            ),
        )

        hwm003_world_position_meters = (
            _replay_scientific_trajectory_through_apparatus(
                stage_runtime_binding=(
                    self._stage_runtime_binding
                ),
                x_coordinates_meters=(
                    x_coordinates_meters
                ),
                y_coordinates_meters=(
                    y_coordinates_meters
                ),
                actual_scanner_z_position_meters=(
                    actual_scanner_z_position_meters
                ),
            )
        )

        integrated_dataset = (
            scientific_result.dataset.copy(
                deep=True
            )
        )

        _attach_apparatus_channels(
            integrated_dataset=(
                integrated_dataset
            ),
            hwm003_world_position_meters=(
                hwm003_world_position_meters
            ),
        )

        _attach_integration_metadata(
            integrated_dataset=(
                integrated_dataset
            )
        )

        return AFMRasterScientificResult(
            dataset=integrated_dataset,
            metrics=scientific_result.metrics,
        )


def _extract_scientific_trajectory(
    scientific_result: AFMRasterScientificResult,
) -> tuple[
    FloatArray,
    FloatArray,
    FloatArray,
]:
    dataset = scientific_result.dataset

    required_dataset_names = (
        "x",
        "y",
        "actual_scanner_z_position_meters",
    )

    missing_dataset_names = [
        dataset_name
        for dataset_name
        in required_dataset_names
        if (
            dataset_name
            not in dataset.coords
            and dataset_name
            not in dataset.data_vars
        )
    ]

    if missing_dataset_names:
        raise AFMExperimentIntegrationError(
            "AFM scientific result is missing "
            "required trajectory data: "
            f"{missing_dataset_names}"
        )

    x_coordinates_meters = np.asarray(
        dataset.coords["x"].values,
        dtype=np.float64,
    )

    y_coordinates_meters = np.asarray(
        dataset.coords["y"].values,
        dtype=np.float64,
    )

    actual_scanner_z_position_meters = (
        np.asarray(
            dataset[
                "actual_scanner_z_position_meters"
            ].values,
            dtype=np.float64,
        )
    )

    return (
        x_coordinates_meters,
        y_coordinates_meters,
        actual_scanner_z_position_meters,
    )


def _validate_trajectory_shape(
    *,
    x_coordinates_meters: FloatArray,
    y_coordinates_meters: FloatArray,
    actual_scanner_z_position_meters: FloatArray,
) -> None:
    expected_raster_shape = (
        y_coordinates_meters.size,
        x_coordinates_meters.size,
    )

    if (
        actual_scanner_z_position_meters.shape
        != expected_raster_shape
    ):
        raise AFMExperimentIntegrationError(
            "Actual scanner Z raster shape "
            f"{actual_scanner_z_position_meters.shape} "
            "does not match coordinate shape "
            f"{expected_raster_shape}."
        )


def _validate_complete_trajectory_before_execution(
    *,
    stage_runtime_binding: AFMStageRuntimeBinding,
    x_coordinates_meters: FloatArray,
    y_coordinates_meters: FloatArray,
    actual_scanner_z_position_meters: FloatArray,
) -> None:
    stage_adapter = getattr(
        stage_runtime_binding,
        "stage_adapter",
        None,
    )

    if stage_adapter is None:
        return

    for scan_row_index, y_position_meters in enumerate(
        y_coordinates_meters
    ):
        for (
            scan_column_index,
            x_position_meters,
        ) in enumerate(
            x_coordinates_meters
        ):
            z_position_meters = float(
                actual_scanner_z_position_meters[
                    scan_row_index,
                    scan_column_index,
                ]
            )

            stage_adapter.validate_position(
                AFMStagePosition(
                    x_position_meters=float(
                        x_position_meters
                    ),
                    y_position_meters=float(
                        y_position_meters
                    ),
                    z_position_meters=(
                        z_position_meters
                    ),
                )
            )


def _replay_scientific_trajectory_through_apparatus(
    *,
    stage_runtime_binding: AFMStageRuntimeBinding,
    x_coordinates_meters: FloatArray,
    y_coordinates_meters: FloatArray,
    actual_scanner_z_position_meters: FloatArray,
) -> FloatArray:
    raster_shape = (
        y_coordinates_meters.size,
        x_coordinates_meters.size,
    )

    hwm003_world_position_meters = (
        np.empty(
            (
                raster_shape[0],
                raster_shape[1],
                3,
            ),
            dtype=np.float64,
        )
    )

    stage_runtime_binding.reset_to_nominal_position()

    try:
        for (
            scan_row_index,
            y_position_meters,
        ) in enumerate(
            y_coordinates_meters
        ):
            for (
                scan_column_index,
                x_position_meters,
            ) in enumerate(
                x_coordinates_meters
            ):
                z_position_meters = float(
                    actual_scanner_z_position_meters[
                        scan_row_index,
                        scan_column_index,
                    ]
                )

                stage_pose = (
                    stage_runtime_binding
                    .set_position(
                        x_position_meters=float(
                            x_position_meters
                        ),
                        y_position_meters=float(
                            y_position_meters
                        ),
                        z_position_meters=(
                            z_position_meters
                        ),
                    )
                )

                if (
                    stage_pose
                    .hwm003_world_position_meters
                    is None
                ):
                    raise AFMExperimentIntegrationError(
                        "Track A runtime did not "
                        "return HWM003 world position."
                    )

                hwm003_world_position_meters[
                    scan_row_index,
                    scan_column_index,
                    :,
                ] = (
                    stage_pose
                    .hwm003_world_position_meters
                )

    finally:
        stage_runtime_binding.reset_to_nominal_position()

    return hwm003_world_position_meters


def _attach_apparatus_channels(
    *,
    integrated_dataset,
    hwm003_world_position_meters: FloatArray,
) -> None:
    integrated_dataset[
        "hwm003_world_x_position_meters"
    ] = (
        ("y", "x"),
        hwm003_world_position_meters[
            :,
            :,
            0,
        ],
        {
            "units": "m",
            "long_name": (
                "HWM003 sample-support "
                "world-frame X position"
            ),
        },
    )

    integrated_dataset[
        "hwm003_world_y_position_meters"
    ] = (
        ("y", "x"),
        hwm003_world_position_meters[
            :,
            :,
            1,
        ],
        {
            "units": "m",
            "long_name": (
                "HWM003 sample-support "
                "world-frame Y position"
            ),
        },
    )

    integrated_dataset[
        "hwm003_world_z_position_meters"
    ] = (
        ("y", "x"),
        hwm003_world_position_meters[
            :,
            :,
            2,
        ],
        {
            "units": "m",
            "long_name": (
                "HWM003 sample-support "
                "world-frame Z position"
            ),
        },
    )


def _attach_integration_metadata(
    *,
    integrated_dataset,
) -> None:
    integrated_dataset.attrs.update(
        {
            "mechanical_component_id": (
                "cmp_edu_afm_001"
            ),
            "mechanical_sample_support_body_id": (
                "part_0036"
            ),
            "sample_frame_attachment": (
                "AFMSampleState local scan frame "
                "attached to HWM003 at nominal q=0"
            ),
            "apparatus_coupling_mode": (
                "post_run_same_trajectory_replay"
            ),
            "apparatus_runtime": (
                "Track A MuJoCo direct kinematic "
                "joint-state execution"
            ),
            "apparatus_dynamic_stepping_performed": (
                False
            ),
        }
    )