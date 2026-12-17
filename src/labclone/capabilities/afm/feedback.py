"""Single-point closed-loop AFM force feedback."""

from __future__ import annotations

import math
from dataclasses import dataclass
from numbers import Integral

import numpy as np
from numpy.typing import NDArray

from labclone.capabilities.afm.cantilever import (
    calculate_quasi_static_cantilever_deflection_meters,
)
from labclone.capabilities.afm.contact import (
    calculate_effective_elastic_modulus_pascals,
    calculate_hertz_contact_force_newtons,
)
from labclone.capabilities.afm.pid import PIDController
from labclone.capabilities.afm.sample import AFMSampleState
from labclone.capabilities.afm.scanner import FirstOrderZScanner


FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class SinglePointAFMForceFeedbackResult:
    """Time history from a single-point AFM force-feedback experiment.

    State histories contain feedback_step_count + 1 entries because they
    include both the initial state and the state after every scanner update.

    Command histories contain feedback_step_count entries because one
    control command is generated for each feedback update.
    """

    sample_row_index: int
    sample_column_index: int

    true_surface_height_meters: float
    force_setpoint_newtons: float
    effective_elastic_modulus_pascals: float

    time_seconds: FloatArray

    actual_scanner_z_position_meters: FloatArray
    tip_sample_indentation_meters: FloatArray
    tip_sample_force_newtons: FloatArray
    cantilever_deflection_meters: FloatArray
    feedback_error_newtons: FloatArray

    requested_scanner_z_position_meters: FloatArray
    commanded_scanner_z_position_meters: FloatArray


@dataclass(frozen=True, slots=True)
class _SinglePointAFMMeasurementState:
    """Scientific measurement state at one scanner Z position."""

    tip_sample_indentation_meters: float
    tip_sample_force_newtons: float
    cantilever_deflection_meters: float


def run_single_point_afm_force_feedback(
    *,
    afm_sample_state: AFMSampleState,
    sample_row_index: int,
    sample_column_index: int,
    tip_reference_z_position_meters: float,
    tip_elastic_modulus_pascals: float,
    tip_poisson_ratio: float,
    tip_radius_meters: float,
    cantilever_spring_constant_newtons_per_meter: float,
    force_setpoint_newtons: float,
    feedback_timestep_seconds: float,
    feedback_step_count: int,
    pid_controller: PIDController,
    z_scanner: FirstOrderZScanner,
) -> SinglePointAFMForceFeedbackResult:
    """Run closed-loop AFM force feedback at one fixed sample location.

    Positive scanner Z moves the sample surface toward the fixed tip.

    The PID output is interpreted as an absolute requested scanner Z
    position rather than as a displacement increment.

    The PID output limits must lie within the scanner travel limits so that
    the PID anti-windup logic is aware of every position saturation that can
    occur during this experiment.

    The controller and scanner are reset at the start of the experiment so
    repeated runs begin from their configured initial states.
    """

    _validate_single_point_feedback_configuration(
        afm_sample_state=afm_sample_state,
        sample_row_index=sample_row_index,
        sample_column_index=sample_column_index,
        tip_reference_z_position_meters=(
            tip_reference_z_position_meters
        ),
        force_setpoint_newtons=force_setpoint_newtons,
        feedback_timestep_seconds=feedback_timestep_seconds,
        feedback_step_count=feedback_step_count,
        pid_controller=pid_controller,
        z_scanner=z_scanner,
    )

    normalized_sample_row_index = int(
        sample_row_index
    )
    normalized_sample_column_index = int(
        sample_column_index
    )

    true_surface_height_meters = float(
        afm_sample_state.true_surface_height_meters[
            normalized_sample_row_index,
            normalized_sample_column_index,
        ]
    )

    sample_elastic_modulus_pascals = float(
        afm_sample_state.sample_elastic_modulus_pascals[
            normalized_sample_row_index,
            normalized_sample_column_index,
        ]
    )

    if afm_sample_state.sample_poisson_ratio is None:
        raise ValueError(
            "AFMSampleState must provide sample_poisson_ratio "
            "for Hertz contact feedback."
        )

    sample_poisson_ratio = float(
        afm_sample_state.sample_poisson_ratio[
            normalized_sample_row_index,
            normalized_sample_column_index,
        ]
    )

    effective_elastic_modulus_pascals = (
        calculate_effective_elastic_modulus_pascals(
            sample_elastic_modulus_pascals=(
                sample_elastic_modulus_pascals
            ),
            sample_poisson_ratio=sample_poisson_ratio,
            tip_elastic_modulus_pascals=(
                tip_elastic_modulus_pascals
            ),
            tip_poisson_ratio=tip_poisson_ratio,
        )
    )

    pid_controller.reset()
    z_scanner.reset()

    state_history_count = (
        feedback_step_count
        + 1
    )

    time_seconds = (
        np.arange(
            state_history_count,
            dtype=np.float64,
        )
        * feedback_timestep_seconds
    )

    actual_scanner_z_position_meters = np.empty(
        state_history_count,
        dtype=np.float64,
    )

    tip_sample_indentation_meters = np.empty(
        state_history_count,
        dtype=np.float64,
    )

    tip_sample_force_newtons = np.empty(
        state_history_count,
        dtype=np.float64,
    )

    cantilever_deflection_meters = np.empty(
        state_history_count,
        dtype=np.float64,
    )

    requested_scanner_z_position_meters = np.empty(
        feedback_step_count,
        dtype=np.float64,
    )

    commanded_scanner_z_position_meters = np.empty(
        feedback_step_count,
        dtype=np.float64,
    )

    actual_scanner_z_position_meters[0] = (
        z_scanner.actual_scanner_z_position_meters
    )

    initial_measurement_state = (
        _calculate_single_point_afm_measurement_state(
            true_surface_height_meters=(
                true_surface_height_meters
            ),
            actual_scanner_z_position_meters=(
                actual_scanner_z_position_meters[0]
            ),
            tip_reference_z_position_meters=(
                tip_reference_z_position_meters
            ),
            effective_elastic_modulus_pascals=(
                effective_elastic_modulus_pascals
            ),
            tip_radius_meters=tip_radius_meters,
            cantilever_spring_constant_newtons_per_meter=(
                cantilever_spring_constant_newtons_per_meter
            ),
        )
    )

    tip_sample_indentation_meters[0] = (
        initial_measurement_state.tip_sample_indentation_meters
    )
    tip_sample_force_newtons[0] = (
        initial_measurement_state.tip_sample_force_newtons
    )
    cantilever_deflection_meters[0] = (
        initial_measurement_state.cantilever_deflection_meters
    )

    for feedback_step_index in range(
        feedback_step_count
    ):
        requested_scanner_z_position_for_step_meters = (
            pid_controller.calculate_control_output(
                setpoint=force_setpoint_newtons,
                measured_value=(
                    tip_sample_force_newtons[
                        feedback_step_index
                    ]
                ),
                timestep_seconds=(
                    feedback_timestep_seconds
                ),
            )
        )

        requested_scanner_z_position_meters[
            feedback_step_index
        ] = (
            requested_scanner_z_position_for_step_meters
        )

        updated_actual_scanner_z_position_meters = (
            z_scanner.update(
                requested_scanner_z_position_meters=(
                    requested_scanner_z_position_for_step_meters
                ),
                timestep_seconds=(
                    feedback_timestep_seconds
                ),
            )
        )

        commanded_scanner_z_position_meters[
            feedback_step_index
        ] = (
            z_scanner.commanded_scanner_z_position_meters
        )

        next_state_index = (
            feedback_step_index
            + 1
        )

        actual_scanner_z_position_meters[
            next_state_index
        ] = (
            updated_actual_scanner_z_position_meters
        )

        updated_measurement_state = (
            _calculate_single_point_afm_measurement_state(
                true_surface_height_meters=(
                    true_surface_height_meters
                ),
                actual_scanner_z_position_meters=(
                    updated_actual_scanner_z_position_meters
                ),
                tip_reference_z_position_meters=(
                    tip_reference_z_position_meters
                ),
                effective_elastic_modulus_pascals=(
                    effective_elastic_modulus_pascals
                ),
                tip_radius_meters=tip_radius_meters,
                cantilever_spring_constant_newtons_per_meter=(
                    cantilever_spring_constant_newtons_per_meter
                ),
            )
        )

        tip_sample_indentation_meters[
            next_state_index
        ] = (
            updated_measurement_state.tip_sample_indentation_meters
        )

        tip_sample_force_newtons[
            next_state_index
        ] = (
            updated_measurement_state.tip_sample_force_newtons
        )

        cantilever_deflection_meters[
            next_state_index
        ] = (
            updated_measurement_state.cantilever_deflection_meters
        )

    feedback_error_newtons = (
        force_setpoint_newtons
        - tip_sample_force_newtons
    )

    return SinglePointAFMForceFeedbackResult(
        sample_row_index=(
            normalized_sample_row_index
        ),
        sample_column_index=(
            normalized_sample_column_index
        ),
        true_surface_height_meters=(
            true_surface_height_meters
        ),
        force_setpoint_newtons=(
            force_setpoint_newtons
        ),
        effective_elastic_modulus_pascals=(
            effective_elastic_modulus_pascals
        ),
        time_seconds=time_seconds,
        actual_scanner_z_position_meters=(
            actual_scanner_z_position_meters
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
        requested_scanner_z_position_meters=(
            requested_scanner_z_position_meters
        ),
        commanded_scanner_z_position_meters=(
            commanded_scanner_z_position_meters
        ),
    )


def _calculate_single_point_afm_measurement_state(
    *,
    true_surface_height_meters: float,
    actual_scanner_z_position_meters: float,
    tip_reference_z_position_meters: float,
    effective_elastic_modulus_pascals: float,
    tip_radius_meters: float,
    cantilever_spring_constant_newtons_per_meter: float,
) -> _SinglePointAFMMeasurementState:
    """Calculate AFM contact state at one fixed X/Y sample location."""

    sample_surface_z_position_meters = (
        true_surface_height_meters
        + actual_scanner_z_position_meters
    )

    tip_sample_indentation_meters = (
        sample_surface_z_position_meters
        - tip_reference_z_position_meters
    )

    tip_sample_force_newtons = (
        calculate_hertz_contact_force_newtons(
            effective_elastic_modulus_pascals=(
                effective_elastic_modulus_pascals
            ),
            tip_radius_meters=tip_radius_meters,
            tip_sample_indentation_meters=(
                tip_sample_indentation_meters
            ),
        )
    )

    cantilever_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=(
                tip_sample_force_newtons
            ),
            cantilever_spring_constant_newtons_per_meter=(
                cantilever_spring_constant_newtons_per_meter
            ),
        )
    )

    return _SinglePointAFMMeasurementState(
        tip_sample_indentation_meters=(
            tip_sample_indentation_meters
        ),
        tip_sample_force_newtons=(
            tip_sample_force_newtons
        ),
        cantilever_deflection_meters=(
            cantilever_deflection_meters
        ),
    )


def _validate_single_point_feedback_configuration(
    *,
    afm_sample_state: AFMSampleState,
    sample_row_index: int,
    sample_column_index: int,
    tip_reference_z_position_meters: float,
    force_setpoint_newtons: float,
    feedback_timestep_seconds: float,
    feedback_step_count: int,
    pid_controller: PIDController,
    z_scanner: FirstOrderZScanner,
) -> None:
    """Validate single-point force-feedback inputs and integration rules."""

    _validate_sample_grid_index(
        sample_index=sample_row_index,
        maximum_index_exclusive=(
            afm_sample_state.pixel_shape[0]
        ),
        index_name="sample_row_index",
    )

    _validate_sample_grid_index(
        sample_index=sample_column_index,
        maximum_index_exclusive=(
            afm_sample_state.pixel_shape[1]
        ),
        index_name="sample_column_index",
    )

    _validate_finite_scalar(
        scalar_value=tip_reference_z_position_meters,
        scalar_name="tip_reference_z_position_meters",
    )

    _validate_finite_scalar(
        scalar_value=force_setpoint_newtons,
        scalar_name="force_setpoint_newtons",
    )

    if force_setpoint_newtons < 0.0:
        raise ValueError(
            "force_setpoint_newtons cannot be negative "
            "for the Hertz-only contact model."
        )

    _validate_positive_finite_scalar(
        scalar_value=feedback_timestep_seconds,
        scalar_name="feedback_timestep_seconds",
    )

    if (
        not isinstance(
            feedback_step_count,
            Integral,
        )
        or isinstance(
            feedback_step_count,
            bool,
        )
        or feedback_step_count < 1
    ):
        raise ValueError(
            "feedback_step_count must be a positive integer."
        )

    _validate_pid_output_limits_within_scanner_travel(
        pid_controller=pid_controller,
        z_scanner=z_scanner,
    )


def _validate_sample_grid_index(
    *,
    sample_index: int,
    maximum_index_exclusive: int,
    index_name: str,
) -> None:
    """Validate one sample-grid row or column index."""

    if (
        not isinstance(
            sample_index,
            Integral,
        )
        or isinstance(
            sample_index,
            bool,
        )
    ):
        raise ValueError(
            f"{index_name} must be an integer."
        )

    if (
        sample_index < 0
        or sample_index
        >= maximum_index_exclusive
    ):
        raise ValueError(
            f"{index_name} is outside the AFM sample grid."
        )


def _validate_pid_output_limits_within_scanner_travel(
    *,
    pid_controller: PIDController,
    z_scanner: FirstOrderZScanner,
) -> None:
    """Require PID position limits to remain inside scanner travel."""

    if (
        pid_controller.minimum_control_output
        is None
        or pid_controller.maximum_control_output
        is None
    ):
        raise ValueError(
            "PIDController must define minimum_control_output "
            "and maximum_control_output for AFM Z feedback."
        )

    if (
        pid_controller.minimum_control_output
        < z_scanner.minimum_z_position_meters
    ):
        raise ValueError(
            "PID minimum_control_output cannot be below the "
            "scanner minimum_z_position_meters."
        )

    if (
        pid_controller.maximum_control_output
        > z_scanner.maximum_z_position_meters
    ):
        raise ValueError(
            "PID maximum_control_output cannot exceed the "
            "scanner maximum_z_position_meters."
        )


def _validate_positive_finite_scalar(
    *,
    scalar_value: float,
    scalar_name: str,
) -> None:
    """Require a scalar value to be finite and positive."""

    _validate_finite_scalar(
        scalar_value=scalar_value,
        scalar_name=scalar_name,
    )

    if scalar_value <= 0.0:
        raise ValueError(
            f"{scalar_name} must be greater than zero."
        )


def _validate_finite_scalar(
    *,
    scalar_value: float,
    scalar_name: str,
) -> None:
    """Require a scalar value to be finite."""

    if not math.isfinite(scalar_value):
        raise ValueError(
            f"{scalar_name} must be finite."
        )