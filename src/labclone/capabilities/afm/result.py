"""Structured scientific results and metrics for LabClone AFM raster scans."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import xarray as xr

from labclone.capabilities.afm.raster import (
    AFMRasterScanResult,
)
from labclone.capabilities.afm.sample import AFMSampleState


@dataclass(frozen=True, slots=True)
class AFMRasterMetrics:
    """Essential quantitative metrics for an AFM raster result."""

    row_relative_height_rmse_meters: float
    row_relative_height_mae_meters: float
    mean_absolute_feedback_error_newtons: float
    maximum_absolute_feedback_error_newtons: float


@dataclass(frozen=True, slots=True)
class AFMRasterScientificResult:
    """Structured AFM raster dataset and its quantitative metrics."""

    dataset: xr.Dataset
    metrics: AFMRasterMetrics


def build_afm_raster_scientific_result(
    *,
    raster_scan_result: AFMRasterScanResult,
    afm_sample_state: AFMSampleState,
) -> AFMRasterScientificResult:
    """Build the structured scientific result for one AFM raster scan."""

    _validate_sample_state_matches_raster_result(
        raster_scan_result=raster_scan_result,
        afm_sample_state=afm_sample_state,
    )

    raster_metrics = calculate_afm_raster_metrics(
        raster_scan_result=raster_scan_result,
    )

    afm_measurement_dataset = create_afm_raster_dataset(
        raster_scan_result=raster_scan_result,
        afm_sample_state=afm_sample_state,
        raster_metrics=raster_metrics,
    )

    return AFMRasterScientificResult(
        dataset=afm_measurement_dataset,
        metrics=raster_metrics,
    )


def calculate_afm_raster_metrics(
    *,
    raster_scan_result: AFMRasterScanResult,
) -> AFMRasterMetrics:
    """Calculate essential quantitative AFM raster metrics.

    Height-error metrics compare the scanner-derived row-relative
    topography with the corresponding true row-relative topography.

    Absolute topography error is not reported yet because the current
    independent-row raster uses the first pixel of each row as that row's
    height reference.
    """

    row_relative_height_error_meters = (
        raster_scan_result.scanner_derived_row_relative_surface_height_meters
        - raster_scan_result.true_row_relative_surface_height_meters
    )

    row_relative_height_rmse_meters = float(
        np.sqrt(
            np.mean(
                np.square(
                    row_relative_height_error_meters
                )
            )
        )
    )

    row_relative_height_mae_meters = float(
        np.mean(
            np.abs(
                row_relative_height_error_meters
            )
        )
    )

    absolute_feedback_error_newtons = np.abs(
        raster_scan_result.feedback_error_newtons
    )

    mean_absolute_feedback_error_newtons = float(
        np.mean(
            absolute_feedback_error_newtons
        )
    )

    maximum_absolute_feedback_error_newtons = float(
        np.max(
            absolute_feedback_error_newtons
        )
    )

    return AFMRasterMetrics(
        row_relative_height_rmse_meters=(
            row_relative_height_rmse_meters
        ),
        row_relative_height_mae_meters=(
            row_relative_height_mae_meters
        ),
        mean_absolute_feedback_error_newtons=(
            mean_absolute_feedback_error_newtons
        ),
        maximum_absolute_feedback_error_newtons=(
            maximum_absolute_feedback_error_newtons
        ),
    )


def create_afm_raster_dataset(
    *,
    raster_scan_result: AFMRasterScanResult,
    afm_sample_state: AFMSampleState,
    raster_metrics: AFMRasterMetrics,
) -> xr.Dataset:
    """Convert an AFM raster result into a self-describing xarray dataset."""

    afm_data_variables: dict[
        str,
        tuple[
            tuple[str, str],
            np.ndarray,
            dict[str, str],
        ],
    ] = {
        "true_surface_height_meters": (
            ("y", "x"),
            raster_scan_result.true_surface_height_meters,
            {
                "units": "m",
                "long_name": "true sample surface height",
            },
        ),
        "true_row_relative_surface_height_meters": (
            ("y", "x"),
            raster_scan_result.true_row_relative_surface_height_meters,
            {
                "units": "m",
                "long_name": (
                    "true surface height relative to the first pixel "
                    "of each scan row"
                ),
            },
        ),
        "measured_row_relative_surface_height_meters": (
            ("y", "x"),
            (
                raster_scan_result
                .scanner_derived_row_relative_surface_height_meters
            ),
            {
                "units": "m",
                "long_name": (
                    "scanner-derived surface height relative to the "
                    "first pixel of each scan row"
                ),
            },
        ),
        "effective_elastic_modulus_pascals": (
            ("y", "x"),
            raster_scan_result.effective_elastic_modulus_pascals,
            {
                "units": "Pa",
                "long_name": "effective Hertz contact elastic modulus",
            },
        ),
        "actual_scanner_z_position_meters": (
            ("y", "x"),
            raster_scan_result.actual_scanner_z_position_meters,
            {
                "units": "m",
                "long_name": "actual finite-response scanner Z position",
            },
        ),
        "requested_scanner_z_position_meters": (
            ("y", "x"),
            raster_scan_result.requested_scanner_z_position_meters,
            {
                "units": "m",
                "long_name": "PID-requested scanner Z position",
            },
        ),
        "commanded_scanner_z_position_meters": (
            ("y", "x"),
            raster_scan_result.commanded_scanner_z_position_meters,
            {
                "units": "m",
                "long_name": (
                    "travel-limited scanner Z command"
                ),
            },
        ),
        "tip_sample_indentation_meters": (
            ("y", "x"),
            raster_scan_result.tip_sample_indentation_meters,
            {
                "units": "m",
                "long_name": "tip-sample indentation",
            },
        ),
        "tip_sample_force_newtons": (
            ("y", "x"),
            raster_scan_result.tip_sample_force_newtons,
            {
                "units": "N",
                "long_name": "tip-sample interaction force",
            },
        ),
        "cantilever_deflection_meters": (
            ("y", "x"),
            raster_scan_result.cantilever_deflection_meters,
            {
                "units": "m",
                "long_name": "quasi-static cantilever deflection",
            },
        ),
        "feedback_error_newtons": (
            ("y", "x"),
            raster_scan_result.feedback_error_newtons,
            {
                "units": "N",
                "long_name": "force feedback error",
            },
        ),
        "sample_adhesion_energy_joules_per_square_meter": (
            ("y", "x"),
            (
                afm_sample_state
                .sample_adhesion_energy_joules_per_square_meter
            ),
            {
                "units": "J/m^2",
                "long_name": (
                    "sample adhesion energy parameter; currently not "
                    "used by the Hertz-only interaction model"
                ),
            },
        ),
    }

    if afm_sample_state.sample_poisson_ratio is not None:
        afm_data_variables["sample_poisson_ratio"] = (
            ("y", "x"),
            afm_sample_state.sample_poisson_ratio,
            {
                "units": "1",
                "long_name": "sample Poisson ratio",
            },
        )

    afm_measurement_dataset = xr.Dataset(
        data_vars=afm_data_variables,
        coords={
            "x": (
                "x",
                raster_scan_result.x_coordinates_meters,
                {
                    "units": "m",
                    "long_name": "X acquisition coordinate",
                },
            ),
            "y": (
                "y",
                raster_scan_result.y_coordinates_meters,
                {
                    "units": "m",
                    "long_name": "Y acquisition coordinate",
                },
            ),
        },
        attrs={
            "capability": "afm",
            "contact_model": "Hertz repulsive contact",
            "cantilever_model": "quasi-static Hooke response",
            "scanner_model": "first-order Z response",
            "raster_execution_mode": (
                "independent left-to-right scan rows"
            ),
            "height_measurement_reference": (
                "first pixel of each scan row"
            ),
            "feedback_timestep_seconds": (
                raster_scan_result.feedback_timestep_seconds
            ),
            "feedback_substeps_per_pixel": (
                raster_scan_result.feedback_substeps_per_pixel
            ),
            "initial_settling_substeps": (
                raster_scan_result.initial_settling_substeps
            ),
            "pixel_dwell_time_seconds": (
                raster_scan_result.pixel_dwell_time_seconds
            ),
            "row_relative_height_rmse_meters": (
                raster_metrics.row_relative_height_rmse_meters
            ),
            "row_relative_height_mae_meters": (
                raster_metrics.row_relative_height_mae_meters
            ),
            "mean_absolute_feedback_error_newtons": (
                raster_metrics.mean_absolute_feedback_error_newtons
            ),
            "maximum_absolute_feedback_error_newtons": (
                raster_metrics.maximum_absolute_feedback_error_newtons
            ),
        },
    )

    return afm_measurement_dataset


def _validate_sample_state_matches_raster_result(
    *,
    raster_scan_result: AFMRasterScanResult,
    afm_sample_state: AFMSampleState,
) -> None:
    """Validate that a sample state corresponds to a raster result."""

    expected_raster_shape = (
        raster_scan_result.true_surface_height_meters.shape
    )

    if afm_sample_state.pixel_shape != expected_raster_shape:
        raise ValueError(
            "AFMSampleState pixel shape does not match "
            "AFMRasterScanResult shape."
        )

    if not np.array_equal(
        afm_sample_state.x_coordinates_meters,
        raster_scan_result.x_coordinates_meters,
    ):
        raise ValueError(
            "AFMSampleState X coordinates do not match "
            "AFMRasterScanResult X coordinates."
        )

    if not np.array_equal(
        afm_sample_state.y_coordinates_meters,
        raster_scan_result.y_coordinates_meters,
    ):
        raise ValueError(
            "AFMSampleState Y coordinates do not match "
            "AFMRasterScanResult Y coordinates."
        )