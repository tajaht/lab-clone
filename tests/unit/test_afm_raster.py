"""Unit tests for minimal two-dimensional AFM raster execution."""

import numpy as np
import pytest

from labclone.capabilities.afm.pid import PIDController
from labclone.capabilities.afm.raster import (
    run_afm_raster_scan,
)
from labclone.capabilities.afm.sample import (
    create_step_edge_afm_sample_state,
)
from labclone.capabilities.afm.scan import (
    run_afm_line_scan,
)
from labclone.capabilities.afm.scanner import (
    FirstOrderZScanner,
)


def _create_raster_pid_controller() -> PIDController:
    """Create the standard PI controller used by raster tests."""

    return PIDController(
        proportional_gain=0.1,
        integral_gain=5.0,
        derivative_gain=0.0,
        minimum_control_output=0.0,
        maximum_control_output=2.0e-9,
    )


def _create_raster_z_scanner() -> FirstOrderZScanner:
    """Create the standard Z scanner used by raster tests."""

    return FirstOrderZScanner(
        response_time_constant_seconds=0.005,
        minimum_z_position_meters=0.0,
        maximum_z_position_meters=2.0e-9,
        initial_z_position_meters=0.0,
    )


def _create_raster_step_edge_sample():
    """Create a deterministic step-edge sample for raster tests."""

    return create_step_edge_afm_sample_state(
        scan_width_meters=8.0e-6,
        scan_height_meters=2.0e-6,
        scan_width_pixels=9,
        scan_height_pixels=3,
        sample_elastic_modulus_pascals=2.0e9,
        step_height_meters=100.0e-12,
        step_x_position_meters=0.0,
        sample_poisson_ratio=0.35,
    )


def _run_standard_raster(
    *,
    feedback_substeps_per_pixel: int,
    initial_settling_substeps: int = 200,
):
    """Run the standard raster validation case."""

    return run_afm_raster_scan(
        afm_sample_state=(
            _create_raster_step_edge_sample()
        ),
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_substeps_per_pixel=(
            feedback_substeps_per_pixel
        ),
        initial_settling_substeps=(
            initial_settling_substeps
        ),
        pid_controller=(
            _create_raster_pid_controller()
        ),
        z_scanner=(
            _create_raster_z_scanner()
        ),
    )


def test_raster_result_channels_have_expected_y_by_x_shape() -> None:
    raster_result = (
        _run_standard_raster(
            feedback_substeps_per_pixel=5,
        )
    )

    expected_raster_shape = (
        3,
        9,
    )

    assert raster_result.true_surface_height_meters.shape == (
        expected_raster_shape
    )

    assert (
        raster_result.true_row_relative_surface_height_meters.shape
        == expected_raster_shape
    )

    assert (
        raster_result.scanner_derived_row_relative_surface_height_meters.shape
        == expected_raster_shape
    )

    assert (
        raster_result.actual_scanner_z_position_meters.shape
        == expected_raster_shape
    )

    assert (
        raster_result.tip_sample_force_newtons.shape
        == expected_raster_shape
    )

    assert (
        raster_result.cantilever_deflection_meters.shape
        == expected_raster_shape
    )

    assert (
        raster_result.feedback_error_newtons.shape
        == expected_raster_shape
    )

    assert raster_result.x_coordinates_meters.shape == (
        9,
    )

    assert raster_result.y_coordinates_meters.shape == (
        3,
    )


def test_raster_preserves_true_sample_topography() -> None:
    afm_sample_state = (
        _create_raster_step_edge_sample()
    )

    raster_result = run_afm_raster_scan(
        afm_sample_state=afm_sample_state,
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_substeps_per_pixel=5,
        initial_settling_substeps=200,
        pid_controller=(
            _create_raster_pid_controller()
        ),
        z_scanner=(
            _create_raster_z_scanner()
        ),
    )

    np.testing.assert_allclose(
        raster_result.true_surface_height_meters,
        afm_sample_state.true_surface_height_meters,
    )

    np.testing.assert_allclose(
        raster_result.x_coordinates_meters,
        afm_sample_state.x_coordinates_meters,
    )

    np.testing.assert_allclose(
        raster_result.y_coordinates_meters,
        afm_sample_state.y_coordinates_meters,
    )


def test_raster_rows_match_direct_line_scan_execution() -> None:
    afm_sample_state = (
        _create_raster_step_edge_sample()
    )

    raster_result = run_afm_raster_scan(
        afm_sample_state=afm_sample_state,
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_substeps_per_pixel=5,
        initial_settling_substeps=200,
        pid_controller=(
            _create_raster_pid_controller()
        ),
        z_scanner=(
            _create_raster_z_scanner()
        ),
    )

    comparison_row_index = 1

    direct_line_result = run_afm_line_scan(
        afm_sample_state=afm_sample_state,
        sample_row_index=comparison_row_index,
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_substeps_per_pixel=5,
        initial_settling_substeps=200,
        pid_controller=(
            _create_raster_pid_controller()
        ),
        z_scanner=(
            _create_raster_z_scanner()
        ),
    )

    np.testing.assert_allclose(
        raster_result.actual_scanner_z_position_meters[
            comparison_row_index,
            :,
        ],
        direct_line_result.actual_scanner_z_position_meters,
    )

    np.testing.assert_allclose(
        raster_result.tip_sample_force_newtons[
            comparison_row_index,
            :,
        ],
        direct_line_result.tip_sample_force_newtons,
    )

    np.testing.assert_allclose(
        raster_result.feedback_error_newtons[
            comparison_row_index,
            :,
        ],
        direct_line_result.feedback_error_newtons,
    )


def test_slow_raster_recovers_step_height_in_every_row() -> None:
    raster_result = (
        _run_standard_raster(
            feedback_substeps_per_pixel=40,
        )
    )

    expected_step_heights_meters = (
        raster_result.true_row_relative_surface_height_meters[
            :,
            -1,
        ]
    )

    scanner_derived_step_heights_meters = (
        raster_result.scanner_derived_row_relative_surface_height_meters[
            :,
            -1,
        ]
    )

    np.testing.assert_allclose(
        scanner_derived_step_heights_meters,
        expected_step_heights_meters,
        rtol=0.05,
    )


def test_slower_raster_reduces_mean_absolute_feedback_error() -> None:
    faster_raster_result = (
        _run_standard_raster(
            feedback_substeps_per_pixel=1,
        )
    )

    slower_raster_result = (
        _run_standard_raster(
            feedback_substeps_per_pixel=40,
        )
    )

    faster_mean_absolute_feedback_error_newtons = float(
        np.mean(
            np.abs(
                faster_raster_result.feedback_error_newtons
            )
        )
    )

    slower_mean_absolute_feedback_error_newtons = float(
        np.mean(
            np.abs(
                slower_raster_result.feedback_error_newtons
            )
        )
    )

    assert (
        slower_mean_absolute_feedback_error_newtons
        <
        faster_mean_absolute_feedback_error_newtons
    )


def test_identical_sample_rows_produce_identical_independent_scan_rows() -> None:
    raster_result = (
        _run_standard_raster(
            feedback_substeps_per_pixel=10,
        )
    )

    np.testing.assert_allclose(
        raster_result.actual_scanner_z_position_meters[0, :],
        raster_result.actual_scanner_z_position_meters[1, :],
    )

    np.testing.assert_allclose(
        raster_result.actual_scanner_z_position_meters[1, :],
        raster_result.actual_scanner_z_position_meters[2, :],
    )

    np.testing.assert_allclose(
        raster_result.tip_sample_force_newtons[0, :],
        raster_result.tip_sample_force_newtons[1, :],
    )

    np.testing.assert_allclose(
        raster_result.tip_sample_force_newtons[1, :],
        raster_result.tip_sample_force_newtons[2, :],
    )