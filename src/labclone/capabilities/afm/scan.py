"""Closed-loop AFM line scanning for the LabClone AFM capability."""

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
class AFMLineScanResult:
    """Scientific result from one closed-loop AFM scan line.

    One final measurement state is recorded for each X coordinate after the
    configured number of feedback substeps has executed at that pixel.

    The PID controller and Z scanner are reset only once at the beginning of
    the line. Their dynamic state is preserved continuously between pixels.

    scanner_derived_relative_surface_height_meters is reconstructed from the
    Z scanner displacement relative to the first recorded pixel:

        relative_height = scanner_z_at_first_pixel - scanner_z_at_pixel

    This is a relative topography proxy. For uniform contact mechanics and
    well-tracked force feedback, it approaches the true relative topography.
    Material-property variations can also influence this channel.
    """

    sample_row_index: int

    x_coordinates_meters: FloatArray

    true_surface_height_meters: FloatArray
    true_relative_surface_height_meters: FloatArray
    scanner_derived_relative_surface_height_meters: FloatArray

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


@dataclass(frozen=True, slots=True)
class _AFMLineMeasurementState:
    """Scientific AFM state evaluated at one X position."""

    tip_sample_indentation_meters: float
    tip_sample_force_newtons: float
    cantilever_deflection_meters: float


def run_afm_line_scan(
    *,
    afm_sample_state: AFMSampleState,
    sample_row_index: int,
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
) -> AFMLineScanResult:
    """Run one closed-loop AFM scan line from low X to high X.

    Execution sequence:

        1. reset PID controller and Z scanner once
        2. optionally settle at the first X coordinate
        3. advance through X coordinates in increasing array order
        4. execute feedback substeps at each pixel
        5. preserve PID and scanner state between pixels
        6. record the final scientific and mechanical state at each pixel

    Fewer feedback substeps per pixel correspond to a shorter dwell time and,
    for a fixed X grid, a faster effective line scan.
    """

    _validate_line_scan_configuration(
        afm_sample_state=afm_sample_state,
        sample_row_index=sample_row_index,
        tip_reference_z_position_meters=(
            tip_reference_z_position_meters
        ),
        force_setpoint_newtons=force_setpoint_newtons,
        feedback_timestep_seconds=feedback_timestep_seconds,
        feedback_substeps_per_pixel=(
            feedback_substeps_per_pixel
        ),
        initial_settling_substeps=initial_settling_substeps,
        pid_controller=pid_controller,
        z_scanner=z_scanner,
    )

    normalized_sample_row_index = int(
        sample_row_index
    )

    if afm_sample_state.sample_poisson_ratio is None:
        raise ValueError(
            "AFMSampleState must provide sample_poisson_ratio "
            "for Hertz contact line scanning."
        )

    x_coordinates_meters = (
        afm_sample_state.x_coordinates_meters.copy()
    )

    true_surface_height_meters = (
        afm_sample_state.true_surface_height_meters[
            normalized_sample_row_index,
            :,
        ].copy()
    )

    sample_elastic_modulus_pascals = (
        afm_sample_state.sample_elastic_modulus_pascals[
            normalized_sample_row_index,
            :,
        ]
    )

    sample_poisson_ratio = (
        afm_sample_state.sample_poisson_ratio[
            normalized_sample_row_index,
            :,
        ]
    )

    scan_width_pixels = (
        x_coordinates_meters.size
    )

    effective_elastic_modulus_pascals = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    for scan_column_index in range(
        scan_width_pixels
    ):
        effective_elastic_modulus_pascals[
            scan_column_index
        ] = (
            calculate_effective_elastic_modulus_pascals(
                sample_elastic_modulus_pascals=float(
                    sample_elastic_modulus_pascals[
                        scan_column_index
                    ]
                ),
                sample_poisson_ratio=float(
                    sample_poisson_ratio[
                        scan_column_index
                    ]
                ),
                tip_elastic_modulus_pascals=(
                    tip_elastic_modulus_pascals
                ),
                tip_poisson_ratio=tip_poisson_ratio,
            )
        )

    actual_scanner_z_position_meters = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    requested_scanner_z_position_meters = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    commanded_scanner_z_position_meters = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    tip_sample_indentation_meters = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    tip_sample_force_newtons = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    cantilever_deflection_meters = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    feedback_error_newtons = np.empty(
        scan_width_pixels,
        dtype=np.float64,
    )

    pid_controller.reset()
    z_scanner.reset()

    if initial_settling_substeps > 0:
        _run_feedback_substeps_at_position(
            true_surface_height_meters=float(
                true_surface_height_meters[0]
            ),
            tip_reference_z_position_meters=(
                tip_reference_z_position_meters
            ),
            effective_elastic_modulus_pascals=float(
                effective_elastic_modulus_pascals[0]
            ),
            tip_radius_meters=tip_radius_meters,
            cantilever_spring_constant_newtons_per_meter=(
                cantilever_spring_constant_newtons_per_meter
            ),
            force_setpoint_newtons=force_setpoint_newtons,
            feedback_timestep_seconds=(
                feedback_timestep_seconds
            ),
            feedback_substep_count=(
                initial_settling_substeps
            ),
            pid_controller=pid_controller,
            z_scanner=z_scanner,
        )

    for scan_column_index in range(
        scan_width_pixels
    ):
        _run_feedback_substeps_at_position(
            true_surface_height_meters=float(
                true_surface_height_meters[
                    scan_column_index
                ]
            ),
            tip_reference_z_position_meters=(
                tip_reference_z_position_meters
            ),
            effective_elastic_modulus_pascals=float(
                effective_elastic_modulus_pascals[
                    scan_column_index
                ]
            ),
            tip_radius_meters=tip_radius_meters,
            cantilever_spring_constant_newtons_per_meter=(
                cantilever_spring_constant_newtons_per_meter
            ),
            force_setpoint_newtons=force_setpoint_newtons,
            feedback_timestep_seconds=(
                feedback_timestep_seconds
            ),
            feedback_substep_count=(
                feedback_substeps_per_pixel
            ),
            pid_controller=pid_controller,
            z_scanner=z_scanner,
        )

        final_measurement_state = (
            _calculate_afm_line_measurement_state(
                true_surface_height_meters=float(
                    true_surface_height_meters[
                        scan_column_index
                    ]
                ),
                actual_scanner_z_position_meters=(
                    z_scanner.actual_scanner_z_position_meters
                ),
                tip_reference_z_position_meters=(
                    tip_reference_z_position_meters
                ),
                effective_elastic_modulus_pascals=float(
                    effective_elastic_modulus_pascals[
                        scan_column_index
                    ]
                ),
                tip_radius_meters=tip_radius_meters,
                cantilever_spring_constant_newtons_per_meter=(
                    cantilever_spring_constant_newtons_per_meter
                ),
            )
        )

        actual_scanner_z_position_meters[
            scan_column_index
        ] = (
            z_scanner.actual_scanner_z_position_meters
        )

        requested_scanner_z_position_meters[
            scan_column_index
        ] = (
            z_scanner.requested_scanner_z_position_meters
        )

        commanded_scanner_z_position_meters[
            scan_column_index
        ] = (
            z_scanner.commanded_scanner_z_position_meters
        )

        tip_sample_indentation_meters[
            scan_column_index
        ] = (
            final_measurement_state.tip_sample_indentation_meters
        )

        tip_sample_force_newtons[
            scan_column_index
        ] = (
            final_measurement_state.tip_sample_force_newtons
        )

        cantilever_deflection_meters[
            scan_column_index
        ] = (
            final_measurement_state.cantilever_deflection_meters
        )

        feedback_error_newtons[
            scan_column_index
        ] = (
            force_setpoint_newtons
            - final_measurement_state.tip_sample_force_newtons
        )

    true_relative_surface_height_meters = (
        true_surface_height_meters
        - true_surface_height_meters[0]
    )

    scanner_derived_relative_surface_height_meters = (
        actual_scanner_z_position_meters[0]
        - actual_scanner_z_position_meters
    )

    pixel_dwell_time_seconds = (
        feedback_substeps_per_pixel
        * feedback_timestep_seconds
    )

    return AFMLineScanResult(
        sample_row_index=(
            normalized_sample_row_index
        ),
        x_coordinates_meters=x_coordinates_meters,
        true_surface_height_meters=(
            true_surface_height_meters
        ),
        true_relative_surface_height_meters=(
            true_relative_surface_height_meters
        ),
        scanner_derived_relative_surface_height_meters=(
            scanner_derived_relative_surface_height_meters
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


def _run_feedback_substeps_at_position(
    *,
    true_surface_height_meters: float,
    tip_reference_z_position_meters: float,
    effective_elastic_modulus_pascals: float,
    tip_radius_meters: float,
    cantilever_spring_constant_newtons_per_meter: float,
    force_setpoint_newtons: float,
    feedback_timestep_seconds: float,
    feedback_substep_count: int,
    pid_controller: PIDController,
    z_scanner: FirstOrderZScanner,
) -> None:
    """Advance closed-loop Z feedback at one fixed X/Y position."""

    for _ in range(
        feedback_substep_count
    ):
        current_measurement_state = (
            _calculate_afm_line_measurement_state(
                true_surface_height_meters=(
                    true_surface_height_meters
                ),
                actual_scanner_z_position_meters=(
                    z_scanner.actual_scanner_z_position_meters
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

        requested_scanner_z_position_meters = (
            pid_controller.calculate_control_output(
                setpoint=force_setpoint_newtons,
                measured_value=(
                    current_measurement_state.tip_sample_force_newtons
                ),
                timestep_seconds=(
                    feedback_timestep_seconds
                ),
            )
        )

        z_scanner.update(
            requested_scanner_z_position_meters=(
                requested_scanner_z_position_meters
            ),
            timestep_seconds=(
                feedback_timestep_seconds
            ),
        )


def _calculate_afm_line_measurement_state(
    *,
    true_surface_height_meters: float,
    actual_scanner_z_position_meters: float,
    tip_reference_z_position_meters: float,
    effective_elastic_modulus_pascals: float,
    tip_radius_meters: float,
    cantilever_spring_constant_newtons_per_meter: float,
) -> _AFMLineMeasurementState:
    """Calculate AFM scientific state at one line-scan position."""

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

    return _AFMLineMeasurementState(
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


def _validate_line_scan_configuration(
    *,
    afm_sample_state: AFMSampleState,
    sample_row_index: int,
    tip_reference_z_position_meters: float,
    force_setpoint_newtons: float,
    feedback_timestep_seconds: float,
    feedback_substeps_per_pixel: int,
    initial_settling_substeps: int,
    pid_controller: PIDController,
    z_scanner: FirstOrderZScanner,
) -> None:
    """Validate AFM line-scan inputs and integration constraints."""

    if (
        not isinstance(
            sample_row_index,
            Integral,
        )
        or isinstance(
            sample_row_index,
            bool,
        )
    ):
        raise ValueError(
            "sample_row_index must be an integer."
        )

    if (
        sample_row_index < 0
        or sample_row_index
        >= afm_sample_state.pixel_shape[0]
    ):
        raise ValueError(
            "sample_row_index is outside the AFM sample grid."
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

    _validate_positive_integer(
        integer_value=feedback_substeps_per_pixel,
        value_name="feedback_substeps_per_pixel",
    )

    _validate_nonnegative_integer(
        integer_value=initial_settling_substeps,
        value_name="initial_settling_substeps",
    )

    _validate_pid_output_limits_within_scanner_travel(
        pid_controller=pid_controller,
        z_scanner=z_scanner,
    )


def _validate_pid_output_limits_within_scanner_travel(
    *,
    pid_controller: PIDController,
    z_scanner: FirstOrderZScanner,
) -> None:
    """Require PID output limits to remain within scanner travel."""

    if (
        pid_controller.minimum_control_output
        is None
        or pid_controller.maximum_control_output
        is None
    ):
        raise ValueError(
            "PIDController must define minimum_control_output "
            "and maximum_control_output for AFM line scanning."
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


def _validate_positive_integer(
    *,
    integer_value: int,
    value_name: str,
) -> None:
    """Require a strictly positive integer."""

    if (
        not isinstance(
            integer_value,
            Integral,
        )
        or isinstance(
            integer_value,
            bool,
        )
        or integer_value < 1
    ):
        raise ValueError(
            f"{value_name} must be a positive integer."
        )


def _validate_nonnegative_integer(
    *,
    integer_value: int,
    value_name: str,
) -> None:
    """Require a nonnegative integer."""

    if (
        not isinstance(
            integer_value,
            Integral,
        )
        or isinstance(
            integer_value,
            bool,
        )
        or integer_value < 0
    ):
        raise ValueError(
            f"{value_name} must be a nonnegative integer."
        )


def _validate_positive_finite_scalar(
    *,
    scalar_value: float,
    scalar_name: str,
) -> None:
    """Require a finite, positive scalar."""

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
    """Require a finite scalar."""

    if not math.isfinite(scalar_value):
        raise ValueError(
            f"{scalar_name} must be finite."
        )