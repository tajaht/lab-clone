"""Unit tests for closed-loop AFM line scanning."""

import numpy as np
import pytest

from labclone.capabilities.afm.pid import PIDController
from labclone.capabilities.afm.sample import (
    create_step_edge_afm_sample_state,
    create_uniform_afm_sample_state,
)
from labclone.capabilities.afm.scan import (
    run_afm_line_scan,
)
from labclone.capabilities.afm.scanner import (
    FirstOrderZScanner,
)


def _create_line_scan_pid_controller() -> PIDController:
    """Create the standard PI controller used by line-scan tests."""

    return PIDController(
        proportional_gain=0.1,
        integral_gain=5.0,
        derivative_gain=0.0,
        minimum_control_output=0.0,
        maximum_control_output=2.0e-9,
    )


def _create_line_scan_z_scanner() -> FirstOrderZScanner:
    """Create the standard Z scanner used by line-scan tests."""

    return FirstOrderZScanner(
        response_time_constant_seconds=0.005,
        minimum_z_position_meters=0.0,
        maximum_z_position_meters=2.0e-9,
        initial_z_position_meters=0.0,
    )


def _create_step_edge_line_scan_sample():
    """Create a known uniform-material step edge for line-scan tests."""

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


def _run_step_edge_line_scan(
    *,
    feedback_substeps_per_pixel: int,
    initial_settling_substeps: int = 200,
):
    """Run the standard step-edge line-scan test case."""

    return run_afm_line_scan(
        afm_sample_state=(
            _create_step_edge_line_scan_sample()
        ),
        sample_row_index=1,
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
            _create_line_scan_pid_controller()
        ),
        z_scanner=(
            _create_line_scan_z_scanner()
        ),
    )


def test_line_scan_result_has_one_record_per_x_coordinate() -> None:
    line_scan_result = (
        _run_step_edge_line_scan(
            feedback_substeps_per_pixel=5,
        )
    )

    expected_pixel_count = 9

    assert line_scan_result.x_coordinates_meters.shape == (
        expected_pixel_count,
    )

    assert line_scan_result.true_surface_height_meters.shape == (
        expected_pixel_count,
    )

    assert (
        line_scan_result.actual_scanner_z_position_meters.shape
        == (expected_pixel_count,)
    )

    assert (
        line_scan_result.tip_sample_force_newtons.shape
        == (expected_pixel_count,)
    )

    assert (
        line_scan_result.feedback_error_newtons.shape
        == (expected_pixel_count,)
    )


def test_line_scan_preserves_feedback_state_between_pixels() -> None:
    flat_sample_state = create_uniform_afm_sample_state(
        scan_width_meters=8.0e-6,
        scan_height_meters=2.0e-6,
        scan_width_pixels=9,
        scan_height_pixels=3,
        sample_elastic_modulus_pascals=2.0e9,
        sample_poisson_ratio=0.35,
    )

    line_scan_result = run_afm_line_scan(
        afm_sample_state=flat_sample_state,
        sample_row_index=1,
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_substeps_per_pixel=1,
        initial_settling_substeps=0,
        pid_controller=(
            _create_line_scan_pid_controller()
        ),
        z_scanner=(
            _create_line_scan_z_scanner()
        ),
    )

    assert (
        line_scan_result.actual_scanner_z_position_meters[-1]
        > line_scan_result.actual_scanner_z_position_meters[0]
    )

    assert (
        line_scan_result.tip_sample_force_newtons[-1]
        > line_scan_result.tip_sample_force_newtons[0]
    )


def test_step_edge_causes_scanner_to_move_away_from_raised_surface() -> None:
    line_scan_result = (
        _run_step_edge_line_scan(
            feedback_substeps_per_pixel=40,
        )
    )

    first_upper_step_pixel_index = 4
    preceding_lower_step_pixel_index = 3

    assert (
        line_scan_result.actual_scanner_z_position_meters[
            first_upper_step_pixel_index
        ]
        <
        line_scan_result.actual_scanner_z_position_meters[
            preceding_lower_step_pixel_index
        ]
    )


def test_slower_line_scan_reduces_mean_absolute_feedback_error() -> None:
    faster_line_scan_result = (
        _run_step_edge_line_scan(
            feedback_substeps_per_pixel=1,
        )
    )

    slower_line_scan_result = (
        _run_step_edge_line_scan(
            feedback_substeps_per_pixel=40,
        )
    )

    faster_mean_absolute_feedback_error_newtons = float(
        np.mean(
            np.abs(
                faster_line_scan_result.feedback_error_newtons
            )
        )
    )

    slower_mean_absolute_feedback_error_newtons = float(
        np.mean(
            np.abs(
                slower_line_scan_result.feedback_error_newtons
            )
        )
    )

    assert (
        slower_mean_absolute_feedback_error_newtons
        <
        faster_mean_absolute_feedback_error_newtons
    )


def test_slow_line_scan_recovers_step_height_from_scanner_motion() -> None:
    line_scan_result = (
        _run_step_edge_line_scan(
            feedback_substeps_per_pixel=40,
        )
    )

    expected_relative_step_height_meters = (
        line_scan_result.true_relative_surface_height_meters[-1]
    )

    scanner_derived_relative_step_height_meters = (
        line_scan_result.scanner_derived_relative_surface_height_meters[
            -1
        ]
    )

    assert scanner_derived_relative_step_height_meters == pytest.approx(
        expected_relative_step_height_meters,
        rel=0.05,
    )


def test_line_scan_requires_sample_poisson_ratio() -> None:
    sample_without_poisson_ratio = (
        create_uniform_afm_sample_state(
            scan_width_meters=1.0e-6,
            scan_height_meters=1.0e-6,
            scan_width_pixels=4,
            scan_height_pixels=3,
            sample_elastic_modulus_pascals=2.0e9,
            sample_poisson_ratio=None,
        )
    )

    with pytest.raises(
        ValueError,
        match="sample_poisson_ratio",
    ):
        run_afm_line_scan(
            afm_sample_state=(
                sample_without_poisson_ratio
            ),
            sample_row_index=1,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_substeps_per_pixel=1,
            pid_controller=(
                _create_line_scan_pid_controller()
            ),
            z_scanner=(
                _create_line_scan_z_scanner()
            ),
        )


def test_line_scan_rejects_out_of_range_sample_row() -> None:
    with pytest.raises(
        ValueError,
        match="sample_row_index",
    ):
        run_afm_line_scan(
            afm_sample_state=(
                _create_step_edge_line_scan_sample()
            ),
            sample_row_index=99,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_substeps_per_pixel=1,
            pid_controller=(
                _create_line_scan_pid_controller()
            ),
            z_scanner=(
                _create_line_scan_z_scanner()
            ),
        )


def test_line_scan_rejects_nonpositive_feedback_substeps_per_pixel() -> None:
    with pytest.raises(
        ValueError,
        match="feedback_substeps_per_pixel",
    ):
        run_afm_line_scan(
            afm_sample_state=(
                _create_step_edge_line_scan_sample()
            ),
            sample_row_index=1,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_substeps_per_pixel=0,
            pid_controller=(
                _create_line_scan_pid_controller()
            ),
            z_scanner=(
                _create_line_scan_z_scanner()
            ),
        )


def test_line_scan_rejects_negative_initial_settling_substeps() -> None:
    with pytest.raises(
        ValueError,
        match="initial_settling_substeps",
    ):
        run_afm_line_scan(
            afm_sample_state=(
                _create_step_edge_line_scan_sample()
            ),
            sample_row_index=1,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_substeps_per_pixel=1,
            initial_settling_substeps=-1,
            pid_controller=(
                _create_line_scan_pid_controller()
            ),
            z_scanner=(
                _create_line_scan_z_scanner()
            ),
        )