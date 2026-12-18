"""Unit tests for the AFM PID feedback controller."""

import pytest

from labclone.capabilities.afm.pid import PIDController


def test_pid_proportional_response_matches_feedback_error() -> None:
    pid_controller = PIDController(
        proportional_gain=2.0,
        integral_gain=0.0,
        derivative_gain=0.0,
    )

    control_output = pid_controller.calculate_control_output(
        setpoint=5.0,
        measured_value=2.0,
        timestep_seconds=0.1,
    )

    expected_feedback_error = 3.0
    expected_control_output = (
        2.0
        * expected_feedback_error
    )

    assert control_output == pytest.approx(
        expected_control_output
    )


def test_pid_integral_response_accumulates_feedback_error() -> None:
    pid_controller = PIDController(
        proportional_gain=0.0,
        integral_gain=2.0,
        derivative_gain=0.0,
    )

    first_control_output = (
        pid_controller.calculate_control_output(
            setpoint=1.0,
            measured_value=0.0,
            timestep_seconds=0.5,
        )
    )

    second_control_output = (
        pid_controller.calculate_control_output(
            setpoint=1.0,
            measured_value=0.0,
            timestep_seconds=0.5,
        )
    )

    assert first_control_output == pytest.approx(
        1.0
    )
    assert second_control_output == pytest.approx(
        2.0
    )

    assert pid_controller.accumulated_feedback_error == pytest.approx(
        1.0
    )


def test_pid_derivative_response_uses_change_in_feedback_error() -> None:
    pid_controller = PIDController(
        proportional_gain=0.0,
        integral_gain=0.0,
        derivative_gain=2.0,
    )

    first_control_output = (
        pid_controller.calculate_control_output(
            setpoint=0.0,
            measured_value=0.0,
            timestep_seconds=0.5,
        )
    )

    second_control_output = (
        pid_controller.calculate_control_output(
            setpoint=0.0,
            measured_value=-2.0,
            timestep_seconds=0.5,
        )
    )

    assert first_control_output == pytest.approx(
        0.0
    )

    expected_feedback_error_derivative = (
        (2.0 - 0.0)
        / 0.5
    )

    expected_second_control_output = (
        2.0
        * expected_feedback_error_derivative
    )

    assert second_control_output == pytest.approx(
        expected_second_control_output
    )


def test_pid_output_is_clipped_at_upper_limit() -> None:
    pid_controller = PIDController(
        proportional_gain=10.0,
        integral_gain=0.0,
        derivative_gain=0.0,
        minimum_control_output=-1.0,
        maximum_control_output=1.0,
    )

    control_output = pid_controller.calculate_control_output(
        setpoint=1.0,
        measured_value=0.0,
        timestep_seconds=0.1,
    )

    assert control_output == pytest.approx(
        1.0
    )


def test_pid_output_is_clipped_at_lower_limit() -> None:
    pid_controller = PIDController(
        proportional_gain=10.0,
        integral_gain=0.0,
        derivative_gain=0.0,
        minimum_control_output=-1.0,
        maximum_control_output=1.0,
    )

    control_output = pid_controller.calculate_control_output(
        setpoint=-1.0,
        measured_value=0.0,
        timestep_seconds=0.1,
    )

    assert control_output == pytest.approx(
        -1.0
    )


def test_pid_anti_windup_rejects_integral_growth_during_upper_saturation() -> None:
    pid_controller = PIDController(
        proportional_gain=0.0,
        integral_gain=1.0,
        derivative_gain=0.0,
        minimum_control_output=-1.0,
        maximum_control_output=1.0,
    )

    for _ in range(5):
        control_output = (
            pid_controller.calculate_control_output(
                setpoint=2.0,
                measured_value=0.0,
                timestep_seconds=1.0,
            )
        )

        assert control_output == pytest.approx(
            1.0
        )

    assert pid_controller.accumulated_feedback_error == pytest.approx(
        0.0
    )


def test_pid_integral_state_can_move_back_from_saturation() -> None:
    pid_controller = PIDController(
        proportional_gain=0.0,
        integral_gain=1.0,
        derivative_gain=0.0,
        minimum_control_output=-2.0,
        maximum_control_output=2.0,
    )

    first_control_output = (
        pid_controller.calculate_control_output(
            setpoint=1.0,
            measured_value=0.0,
            timestep_seconds=1.0,
        )
    )

    assert first_control_output == pytest.approx(
        1.0
    )
    assert pid_controller.accumulated_feedback_error == pytest.approx(
        1.0
    )

    saturated_control_output = (
        pid_controller.calculate_control_output(
            setpoint=3.0,
            measured_value=0.0,
            timestep_seconds=1.0,
        )
    )

    assert saturated_control_output == pytest.approx(
        2.0
    )

    assert pid_controller.accumulated_feedback_error == pytest.approx(
        1.0
    )

    recovery_control_output = (
        pid_controller.calculate_control_output(
            setpoint=-1.0,
            measured_value=0.0,
            timestep_seconds=1.0,
        )
    )

    assert recovery_control_output == pytest.approx(
        0.0
    )

    assert pid_controller.accumulated_feedback_error == pytest.approx(
        0.0
    )


def test_pid_reset_clears_integral_and_derivative_history() -> None:
    pid_controller = PIDController(
        proportional_gain=0.0,
        integral_gain=1.0,
        derivative_gain=1.0,
    )

    pid_controller.calculate_control_output(
        setpoint=1.0,
        measured_value=0.0,
        timestep_seconds=1.0,
    )

    pid_controller.calculate_control_output(
        setpoint=2.0,
        measured_value=0.0,
        timestep_seconds=1.0,
    )

    assert pid_controller.accumulated_feedback_error != 0.0
    assert pid_controller.previous_feedback_error is not None

    pid_controller.reset()

    assert pid_controller.accumulated_feedback_error == 0.0
    assert pid_controller.previous_feedback_error is None

    first_control_output_after_reset = (
        pid_controller.calculate_control_output(
            setpoint=2.0,
            measured_value=0.0,
            timestep_seconds=1.0,
        )
    )

    assert first_control_output_after_reset == pytest.approx(
        2.0
    )


def test_pid_rejects_nonpositive_timestep() -> None:
    pid_controller = PIDController(
        proportional_gain=1.0,
        integral_gain=1.0,
        derivative_gain=1.0,
    )

    with pytest.raises(
        ValueError,
        match="timestep_seconds",
    ):
        pid_controller.calculate_control_output(
            setpoint=1.0,
            measured_value=0.0,
            timestep_seconds=0.0,
        )


def test_pid_rejects_invalid_output_limit_order() -> None:
    with pytest.raises(
        ValueError,
        match="minimum_control_output",
    ):
        PIDController(
            proportional_gain=1.0,
            integral_gain=1.0,
            derivative_gain=1.0,
            minimum_control_output=1.0,
            maximum_control_output=1.0,
        )