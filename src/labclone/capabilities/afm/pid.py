"""Stateful PID feedback controller for the LabClone AFM capability."""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass(slots=True)
class PIDController:
    """Discrete PID controller with output limiting and anti-windup.

    The feedback error follows the LabClone AFM convention:

        feedback_error = setpoint - measured_value

    The controller computes:

        control_output =
            proportional_gain * feedback_error
            + integral_gain * integral(feedback_error dt)
            + derivative_gain * d(feedback_error) / dt

    Conditional integration provides anti-windup. If a candidate integral
    update would drive an already saturated control output farther into
    saturation, that integral update is not retained.

    The clipped candidate output is still returned for the current step.
    """

    proportional_gain: float
    integral_gain: float
    derivative_gain: float

    minimum_control_output: float | None = None
    maximum_control_output: float | None = None

    accumulated_feedback_error: float = field(
        init=False,
        default=0.0,
    )
    previous_feedback_error: float | None = field(
        init=False,
        default=None,
    )

    def __post_init__(self) -> None:
        """Validate controller gains and output limits."""

        _validate_nonnegative_finite_gain(
            gain_value=self.proportional_gain,
            gain_name="proportional_gain",
        )
        _validate_nonnegative_finite_gain(
            gain_value=self.integral_gain,
            gain_name="integral_gain",
        )
        _validate_nonnegative_finite_gain(
            gain_value=self.derivative_gain,
            gain_name="derivative_gain",
        )

        _validate_control_output_limits(
            minimum_control_output=self.minimum_control_output,
            maximum_control_output=self.maximum_control_output,
        )

    def calculate_control_output(
        self,
        *,
        setpoint: float,
        measured_value: float,
        timestep_seconds: float,
    ) -> float:
        """Calculate one PID control output and update controller state."""

        _validate_finite_scalar(
            scalar_value=setpoint,
            scalar_name="setpoint",
        )
        _validate_finite_scalar(
            scalar_value=measured_value,
            scalar_name="measured_value",
        )
        _validate_positive_timestep_seconds(
            timestep_seconds=timestep_seconds,
        )

        current_feedback_error = (
            setpoint
            - measured_value
        )

        proportional_control_output = (
            self.proportional_gain
            * current_feedback_error
        )

        candidate_accumulated_feedback_error = (
            self.accumulated_feedback_error
            + current_feedback_error * timestep_seconds
        )

        candidate_integral_control_output = (
            self.integral_gain
            * candidate_accumulated_feedback_error
        )

        feedback_error_derivative = (
            self._calculate_feedback_error_derivative(
                current_feedback_error=current_feedback_error,
                timestep_seconds=timestep_seconds,
            )
        )

        derivative_control_output = (
            self.derivative_gain
            * feedback_error_derivative
        )

        candidate_unclipped_control_output = (
            proportional_control_output
            + candidate_integral_control_output
            + derivative_control_output
        )

        clipped_control_output = _clip_control_output(
            unclipped_control_output=(
                candidate_unclipped_control_output
            ),
            minimum_control_output=self.minimum_control_output,
            maximum_control_output=self.maximum_control_output,
        )

        integral_increment_control_output = (
            self.integral_gain
            * current_feedback_error
            * timestep_seconds
        )

        is_integral_update_driving_further_into_saturation = (
            _is_integral_update_driving_further_into_saturation(
                unclipped_control_output=(
                    candidate_unclipped_control_output
                ),
                integral_increment_control_output=(
                    integral_increment_control_output
                ),
                minimum_control_output=self.minimum_control_output,
                maximum_control_output=self.maximum_control_output,
            )
        )

        if (
            not is_integral_update_driving_further_into_saturation
        ):
            self.accumulated_feedback_error = (
                candidate_accumulated_feedback_error
            )

        self.previous_feedback_error = (
            current_feedback_error
        )

        return clipped_control_output

    def reset(self) -> None:
        """Reset accumulated integral and derivative-history state."""

        self.accumulated_feedback_error = 0.0
        self.previous_feedback_error = None

    def _calculate_feedback_error_derivative(
        self,
        *,
        current_feedback_error: float,
        timestep_seconds: float,
    ) -> float:
        """Calculate discrete error derivative.

        The first controller update has no previous error measurement,
        so the derivative contribution is defined as zero.
        """

        if self.previous_feedback_error is None:
            return 0.0

        feedback_error_derivative = (
            (
                current_feedback_error
                - self.previous_feedback_error
            )
            / timestep_seconds
        )

        return feedback_error_derivative


def _clip_control_output(
    *,
    unclipped_control_output: float,
    minimum_control_output: float | None,
    maximum_control_output: float | None,
) -> float:
    """Apply configured lower and upper control-output limits."""

    clipped_control_output = unclipped_control_output

    if (
        minimum_control_output is not None
        and clipped_control_output < minimum_control_output
    ):
        clipped_control_output = minimum_control_output

    if (
        maximum_control_output is not None
        and clipped_control_output > maximum_control_output
    ):
        clipped_control_output = maximum_control_output

    return clipped_control_output


def _is_integral_update_driving_further_into_saturation(
    *,
    unclipped_control_output: float,
    integral_increment_control_output: float,
    minimum_control_output: float | None,
    maximum_control_output: float | None,
) -> bool:
    """Determine whether an integral update would worsen saturation."""

    is_above_maximum_output = (
        maximum_control_output is not None
        and unclipped_control_output > maximum_control_output
    )

    is_below_minimum_output = (
        minimum_control_output is not None
        and unclipped_control_output < minimum_control_output
    )

    drives_further_above_maximum = (
        is_above_maximum_output
        and integral_increment_control_output > 0.0
    )

    drives_further_below_minimum = (
        is_below_minimum_output
        and integral_increment_control_output < 0.0
    )

    return (
        drives_further_above_maximum
        or drives_further_below_minimum
    )


def _validate_nonnegative_finite_gain(
    *,
    gain_value: float,
    gain_name: str,
) -> None:
    """Require a PID gain to be finite and nonnegative."""

    if not math.isfinite(gain_value):
        raise ValueError(
            f"{gain_name} must be finite."
        )

    if gain_value < 0.0:
        raise ValueError(
            f"{gain_name} cannot be negative."
        )


def _validate_control_output_limits(
    *,
    minimum_control_output: float | None,
    maximum_control_output: float | None,
) -> None:
    """Validate optional PID control-output limits."""

    if minimum_control_output is not None:
        _validate_finite_scalar(
            scalar_value=minimum_control_output,
            scalar_name="minimum_control_output",
        )

    if maximum_control_output is not None:
        _validate_finite_scalar(
            scalar_value=maximum_control_output,
            scalar_name="maximum_control_output",
        )

    if (
        minimum_control_output is not None
        and maximum_control_output is not None
        and minimum_control_output
        >= maximum_control_output
    ):
        raise ValueError(
            "minimum_control_output must be less than "
            "maximum_control_output."
        )


def _validate_positive_timestep_seconds(
    *,
    timestep_seconds: float,
) -> None:
    """Require a finite, positive feedback timestep."""

    if not math.isfinite(timestep_seconds):
        raise ValueError(
            "timestep_seconds must be finite."
        )

    if timestep_seconds <= 0.0:
        raise ValueError(
            "timestep_seconds must be greater than zero."
        )


def _validate_finite_scalar(
    *,
    scalar_value: float,
    scalar_name: str,
) -> None:
    """Require a scalar controller input to be finite."""

    if not math.isfinite(scalar_value):
        raise ValueError(
            f"{scalar_name} must be finite."
        )