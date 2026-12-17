"""Unit tests for single-point closed-loop AFM force feedback."""

import pytest

from labclone.capabilities.afm.feedback import (
    run_single_point_afm_force_feedback,
)
from labclone.capabilities.afm.pid import PIDController
from labclone.capabilities.afm.sample import (
    create_uniform_afm_sample_state,
)
from labclone.capabilities.afm.scanner import (
    FirstOrderZScanner,
)


def _create_feedback_test_sample(
    *,
    surface_height_meters: float = 0.0,
    include_poisson_ratio: bool = True,
):
    """Create the standard sample used by single-point feedback tests."""

    sample_poisson_ratio = (
        0.35
        if include_poisson_ratio
        else None
    )

    return create_uniform_afm_sample_state(
        scan_width_meters=1.0e-6,
        scan_height_meters=1.0e-6,
        scan_width_pixels=3,
        scan_height_pixels=3,
        sample_elastic_modulus_pascals=2.0e9,
        surface_height_meters=surface_height_meters,
        sample_poisson_ratio=sample_poisson_ratio,
    )


def _create_feedback_test_pid_controller(
    *,
    minimum_control_output: float = 0.0,
    maximum_control_output: float = 2.0e-9,
) -> PIDController:
    """Create a stable PI controller for the single-point test system."""

    return PIDController(
        proportional_gain=0.1,
        integral_gain=5.0,
        derivative_gain=0.0,
        minimum_control_output=minimum_control_output,
        maximum_control_output=maximum_control_output,
    )


def _create_feedback_test_z_scanner() -> FirstOrderZScanner:
    """Create the standard Z scanner used by feedback tests."""

    return FirstOrderZScanner(
        response_time_constant_seconds=0.005,
        minimum_z_position_meters=0.0,
        maximum_z_position_meters=2.0e-9,
        initial_z_position_meters=0.0,
    )


def _run_standard_single_point_feedback(
    *,
    feedback_step_count: int,
):
    """Run the standard closed-loop single-point AFM test case."""

    return run_single_point_afm_force_feedback(
        afm_sample_state=(
            _create_feedback_test_sample()
        ),
        sample_row_index=1,
        sample_column_index=1,
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_step_count=feedback_step_count,
        pid_controller=(
            _create_feedback_test_pid_controller()
        ),
        z_scanner=(
            _create_feedback_test_z_scanner()
        ),
    )


def test_single_point_feedback_history_lengths_match_execution_steps() -> None:
    feedback_step_count = 10

    feedback_result = (
        _run_standard_single_point_feedback(
            feedback_step_count=feedback_step_count,
        )
    )

    expected_state_history_count = (
        feedback_step_count
        + 1
    )

    assert feedback_result.time_seconds.shape == (
        expected_state_history_count,
    )

    assert (
        feedback_result.actual_scanner_z_position_meters.shape
        == (expected_state_history_count,)
    )

    assert (
        feedback_result.tip_sample_indentation_meters.shape
        == (expected_state_history_count,)
    )

    assert (
        feedback_result.tip_sample_force_newtons.shape
        == (expected_state_history_count,)
    )

    assert (
        feedback_result.cantilever_deflection_meters.shape
        == (expected_state_history_count,)
    )

    assert (
        feedback_result.feedback_error_newtons.shape
        == (expected_state_history_count,)
    )

    assert (
        feedback_result.requested_scanner_z_position_meters.shape
        == (feedback_step_count,)
    )

    assert (
        feedback_result.commanded_scanner_z_position_meters.shape
        == (feedback_step_count,)
    )


def test_positive_force_error_moves_scanner_toward_contact() -> None:
    feedback_result = (
        _run_standard_single_point_feedback(
            feedback_step_count=1,
        )
    )

    assert feedback_result.tip_sample_force_newtons[0] == pytest.approx(
        0.0
    )

    assert feedback_result.feedback_error_newtons[0] > 0.0

    assert (
        feedback_result.requested_scanner_z_position_meters[0]
        > 0.0
    )

    assert (
        feedback_result.actual_scanner_z_position_meters[1]
        > feedback_result.actual_scanner_z_position_meters[0]
    )

    assert feedback_result.tip_sample_force_newtons[1] > 0.0


def test_single_point_feedback_converges_toward_force_setpoint() -> None:
    force_setpoint_newtons = 1.0e-9

    feedback_result = (
        _run_standard_single_point_feedback(
            feedback_step_count=400,
        )
    )

    assert feedback_result.tip_sample_force_newtons[-1] == pytest.approx(
        force_setpoint_newtons,
        rel=5.0e-4,
    )

    assert abs(
        feedback_result.feedback_error_newtons[-1]
    ) < 1.0e-12


def test_initial_sample_height_contributes_to_tip_sample_indentation() -> None:
    surface_height_meters = 100.0e-12

    feedback_result = run_single_point_afm_force_feedback(
        afm_sample_state=(
            _create_feedback_test_sample(
                surface_height_meters=(
                    surface_height_meters
                ),
            )
        ),
        sample_row_index=1,
        sample_column_index=1,
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_step_count=1,
        pid_controller=(
            _create_feedback_test_pid_controller()
        ),
        z_scanner=(
            _create_feedback_test_z_scanner()
        ),
    )

    assert feedback_result.tip_sample_indentation_meters[0] == pytest.approx(
        surface_height_meters
    )


def test_single_point_feedback_requires_sample_poisson_ratio() -> None:
    with pytest.raises(
        ValueError,
        match="sample_poisson_ratio",
    ):
        run_single_point_afm_force_feedback(
            afm_sample_state=(
                _create_feedback_test_sample(
                    include_poisson_ratio=False,
                )
            ),
            sample_row_index=1,
            sample_column_index=1,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_step_count=1,
            pid_controller=(
                _create_feedback_test_pid_controller()
            ),
            z_scanner=(
                _create_feedback_test_z_scanner()
            ),
        )


def test_single_point_feedback_rejects_out_of_range_sample_index() -> None:
    with pytest.raises(
        ValueError,
        match="sample_row_index",
    ):
        run_single_point_afm_force_feedback(
            afm_sample_state=(
                _create_feedback_test_sample()
            ),
            sample_row_index=99,
            sample_column_index=1,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_step_count=1,
            pid_controller=(
                _create_feedback_test_pid_controller()
            ),
            z_scanner=(
                _create_feedback_test_z_scanner()
            ),
        )


def test_single_point_feedback_rejects_pid_limits_outside_scanner_travel() -> None:
    pid_controller = (
        _create_feedback_test_pid_controller(
            minimum_control_output=0.0,
            maximum_control_output=3.0e-9,
        )
    )

    with pytest.raises(
        ValueError,
        match="maximum_control_output",
    ):
        run_single_point_afm_force_feedback(
            afm_sample_state=(
                _create_feedback_test_sample()
            ),
            sample_row_index=1,
            sample_column_index=1,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_step_count=1,
            pid_controller=pid_controller,
            z_scanner=(
                _create_feedback_test_z_scanner()
            ),
        )


def test_single_point_feedback_rejects_negative_force_setpoint() -> None:
    with pytest.raises(
        ValueError,
        match="force_setpoint_newtons",
    ):
        run_single_point_afm_force_feedback(
            afm_sample_state=(
                _create_feedback_test_sample()
            ),
            sample_row_index=1,
            sample_column_index=1,
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=-1.0e-9,
            feedback_timestep_seconds=0.001,
            feedback_step_count=1,
            pid_controller=(
                _create_feedback_test_pid_controller()
            ),
            z_scanner=(
                _create_feedback_test_z_scanner()
            ),
        )