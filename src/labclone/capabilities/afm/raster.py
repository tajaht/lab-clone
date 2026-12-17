"""Minimal two-dimensional AFM raster execution.

This module generalizes the validated closed-loop AFM line-scan workflow
across the Y dimension without introducing new scientific physics.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from labclone.capabilities.afm.pid import PIDController
from labclone.capabilities.afm.sample import AFMSampleState
from labclone.capabilities.afm.scan import run_afm_line_scan
from labclone.capabilities.afm.scanner import FirstOrderZScanner


FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class AFMRasterScanResult:
    """Scientific result from a minimal closed-loop AFM raster scan.

    Array convention:
        axis 0 -> Y / scan row
        axis 1 -> X / scan column

    Each Y row is currently executed as an independent left-to-right
    line scan. The PID controller and Z scanner therefore reset at the
    beginning of each row.

    This independent-row execution is an intentional hackathon
    simplification. Continuous retrace and serpentine scanner dynamics
    are not modeled here.

    The scanner-derived topography is row-relative because the line-scan
    reconstruction uses the first scanner position in each row as that
    row's reference height.
    """

    x_coordinates_meters: FloatArray
    y_coordinates_meters: FloatArray

    true_surface_height_meters: FloatArray
    true_row_relative_surface_height_meters: FloatArray
    scanner_derived_row_relative_surface_height_meters: FloatArray

    effective_elastic_modulus_pascals: FloatArray

    actual_scanner_z_position_meters: FloatArray
    requested_scanner_z_position_meters: FloatArray
    commanded_scanner_z_position_meters: FloatArray

    tip_sample_indentation_meters: FloatArray
    tip_sample_force_newtons: FloatArray
    cantilever_deflection_meters: FloatArray
    feedback_error_newtons: FloatArray

    feedback_timestep_seconds: float
    feedback_substeps_per_pixel: int
    initial_settling_substeps: int
    pixel_dwell_time_seconds: float


def run_afm_raster_scan(
    *,
    afm_sample_state: AFMSampleState,
    tip_reference_z_position_meters: float,
    tip_elastic_modulus_pascals: float,
    tip_poisson_ratio: float,
    tip_radius_meters: float,
    cantilever_spring_constant_newtons_per_meter: float,
    force_setpoint_newtons: float,
    feedback_timestep_seconds: float,
    feedback_substeps_per_pixel: int,
    pid_controller: PIDController,
    z_scanner: FirstOrderZScanner,
    initial_settling_substeps: int = 0,
) -> AFMRasterScanResult:
    """Run a minimal two-dimensional AFM raster.

    Every sample row is executed using the validated run_afm_line_scan()
    implementation. This function only coordinates Y-row iteration and
    assembles the resulting one-dimensional channels into two-dimensional
    scientific arrays.

    No new contact, cantilever, PID, or scanner equations are introduced.
    """

    scan_height_pixels, scan_width_pixels = (
        afm_sample_state.pixel_shape
    )

    raster_shape = (
        scan_height_pixels,
        scan_width_pixels,
    )

    true_surface_height_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    true_row_relative_surface_height_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    scanner_derived_row_relative_surface_height_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    effective_elastic_modulus_pascals = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    actual_scanner_z_position_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    requested_scanner_z_position_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    commanded_scanner_z_position_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    tip_sample_indentation_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    tip_sample_force_newtons = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    cantilever_deflection_meters = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    feedback_error_newtons = np.empty(
        raster_shape,
        dtype=np.float64,
    )

    for scan_row_index in range(
        scan_height_pixels
    ):
        line_scan_result = run_afm_line_scan(
            afm_sample_state=afm_sample_state,
            sample_row_index=scan_row_index,
            tip_reference_z_position_meters=(
                tip_reference_z_position_meters
            ),
            tip_elastic_modulus_pascals=(
                tip_elastic_modulus_pascals
            ),
            tip_poisson_ratio=tip_poisson_ratio,
            tip_radius_meters=tip_radius_meters,
            cantilever_spring_constant_newtons_per_meter=(
                cantilever_spring_constant_newtons_per_meter
            ),
            force_setpoint_newtons=force_setpoint_newtons,
            feedback_timestep_seconds=(
                feedback_timestep_seconds
            ),
            feedback_substeps_per_pixel=(
                feedback_substeps_per_pixel
            ),
            initial_settling_substeps=(
                initial_settling_substeps
            ),
            pid_controller=pid_controller,
            z_scanner=z_scanner,
        )

        true_surface_height_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.true_surface_height_meters
        )

        true_row_relative_surface_height_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.true_relative_surface_height_meters
        )

        scanner_derived_row_relative_surface_height_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.scanner_derived_relative_surface_height_meters
        )

        effective_elastic_modulus_pascals[
            scan_row_index,
            :,
        ] = (
            line_scan_result.effective_elastic_modulus_pascals
        )

        actual_scanner_z_position_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.actual_scanner_z_position_meters
        )

        requested_scanner_z_position_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.requested_scanner_z_position_meters
        )

        commanded_scanner_z_position_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.commanded_scanner_z_position_meters
        )

        tip_sample_indentation_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.tip_sample_indentation_meters
        )

        tip_sample_force_newtons[
            scan_row_index,
            :,
        ] = (
            line_scan_result.tip_sample_force_newtons
        )

        cantilever_deflection_meters[
            scan_row_index,
            :,
        ] = (
            line_scan_result.cantilever_deflection_meters
        )

        feedback_error_newtons[
            scan_row_index,
            :,
        ] = (
            line_scan_result.feedback_error_newtons
        )

    pixel_dwell_time_seconds = (
        feedback_substeps_per_pixel
        * feedback_timestep_seconds
    )

    return AFMRasterScanResult(
        x_coordinates_meters=(
            afm_sample_state.x_coordinates_meters.copy()
        ),
        y_coordinates_meters=(
            afm_sample_state.y_coordinates_meters.copy()
        ),
        true_surface_height_meters=(
            true_surface_height_meters
        ),
        true_row_relative_surface_height_meters=(
            true_row_relative_surface_height_meters
        ),
        scanner_derived_row_relative_surface_height_meters=(
            scanner_derived_row_relative_surface_height_meters
        ),
        effective_elastic_modulus_pascals=(
            effective_elastic_modulus_pascals
        ),
        actual_scanner_z_position_meters=(
            actual_scanner_z_position_meters
        ),
        requested_scanner_z_position_meters=(
            requested_scanner_z_position_meters
        ),
        commanded_scanner_z_position_meters=(
            commanded_scanner_z_position_meters
        ),
        tip_sample_indentation_meters=(
            tip_sample_indentation_meters
        ),
        tip_sample_force_newtons=(
            tip_sample_force_newtons
        ),
        cantilever_deflection_meters=(
            cantilever_deflection_meters
        ),
        feedback_error_newtons=(
            feedback_error_newtons
        ),
        feedback_timestep_seconds=(
            feedback_timestep_seconds
        ),
        feedback_substeps_per_pixel=(
            feedback_substeps_per_pixel
        ),
        initial_settling_substeps=(
            initial_settling_substeps
        ),
        pixel_dwell_time_seconds=(
            pixel_dwell_time_seconds
        ),
    )