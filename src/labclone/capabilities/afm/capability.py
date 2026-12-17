"""High-level AFM scientific capability for LabClone."""

from __future__ import annotations

import math
from dataclasses import dataclass
from numbers import Integral

import numpy as np

from labclone.capabilities.afm.pid import PIDController
from labclone.capabilities.afm.raster import run_afm_raster_scan
from labclone.capabilities.afm.result import (
    AFMRasterScientificResult,
    build_afm_raster_scientific_result,
)
from labclone.capabilities.afm.sample import AFMSampleState
from labclone.capabilities.afm.scanner import FirstOrderZScanner


@dataclass(frozen=True, slots=True)
class AFMContactModeConfiguration:
    """Configuration for one Hertz-contact AFM raster experiment.

    This configuration contains only AFM-specific scientific and control
    parameters. It does not replace LabClone's generic ExperimentConfig.

    The current hackathon implementation uses:
        - Hertz repulsive contact
        - quasi-static cantilever response
        - PID force feedback
        - first-order Z-scanner dynamics
        - independent left-to-right raster rows
    """

    tip_reference_z_position_meters: float

    tip_elastic_modulus_pascals: float
    tip_poisson_ratio: float
    tip_radius_meters: float

    cantilever_spring_constant_newtons_per_meter: float

    force_setpoint_newtons: float

    proportional_gain: float
    integral_gain: float
    derivative_gain: float

    feedback_timestep_seconds: float
    feedback_substeps_per_pixel: int
    initial_settling_substeps: int

    scanner_response_time_constant_seconds: float
    minimum_scanner_z_position_meters: float
    maximum_scanner_z_position_meters: float
    initial_scanner_z_position_meters: float

    def __post_init__(self) -> None:
        """Validate the experiment configuration at the capability boundary."""

        _validate_finite_scalar(
            scalar_value=self.tip_reference_z_position_meters,
            scalar_name="tip_reference_z_position_meters",
        )

        _validate_positive_finite_scalar(
            scalar_value=self.tip_elastic_modulus_pascals,
            scalar_name="tip_elastic_modulus_pascals",
        )

        _validate_poisson_ratio(
            poisson_ratio=self.tip_poisson_ratio,
            value_name="tip_poisson_ratio",
        )

        _validate_positive_finite_scalar(
            scalar_value=self.tip_radius_meters,
            scalar_name="tip_radius_meters",
        )

        _validate_positive_finite_scalar(
            scalar_value=(
                self.cantilever_spring_constant_newtons_per_meter
            ),
            scalar_name=(
                "cantilever_spring_constant_newtons_per_meter"
            ),
        )

        _validate_nonnegative_finite_scalar(
            scalar_value=self.force_setpoint_newtons,
            scalar_name="force_setpoint_newtons",
        )

        _validate_nonnegative_finite_scalar(
            scalar_value=self.proportional_gain,
            scalar_name="proportional_gain",
        )

        _validate_nonnegative_finite_scalar(
            scalar_value=self.integral_gain,
            scalar_name="integral_gain",
        )

        _validate_nonnegative_finite_scalar(
            scalar_value=self.derivative_gain,
            scalar_name="derivative_gain",
        )

        _validate_positive_finite_scalar(
            scalar_value=self.feedback_timestep_seconds,
            scalar_name="feedback_timestep_seconds",
        )

        _validate_positive_integer(
            integer_value=self.feedback_substeps_per_pixel,
            value_name="feedback_substeps_per_pixel",
        )

        _validate_nonnegative_integer(
            integer_value=self.initial_settling_substeps,
            value_name="initial_settling_substeps",
        )

        _validate_positive_finite_scalar(
            scalar_value=(
                self.scanner_response_time_constant_seconds
            ),
            scalar_name=(
                "scanner_response_time_constant_seconds"
            ),
        )

        _validate_finite_scalar(
            scalar_value=self.minimum_scanner_z_position_meters,
            scalar_name="minimum_scanner_z_position_meters",
        )

        _validate_finite_scalar(
            scalar_value=self.maximum_scanner_z_position_meters,
            scalar_name="maximum_scanner_z_position_meters",
        )

        _validate_finite_scalar(
            scalar_value=self.initial_scanner_z_position_meters,
            scalar_name="initial_scanner_z_position_meters",
        )

        if (
            self.minimum_scanner_z_position_meters
            >= self.maximum_scanner_z_position_meters
        ):
            raise ValueError(
                "minimum_scanner_z_position_meters must be less than "
                "maximum_scanner_z_position_meters."
            )

        if not (
            self.minimum_scanner_z_position_meters
            <= self.initial_scanner_z_position_meters
            <= self.maximum_scanner_z_position_meters
        ):
            raise ValueError(
                "initial_scanner_z_position_meters must lie within "
                "the configured scanner travel limits."
            )


class AFMCapability:
    """Execute the current LabClone contact-mode AFM scientific model."""

    name = "afm"

    def run_raster_scan(
        self,
        *,
        afm_sample_state: AFMSampleState,
        configuration: AFMContactModeConfiguration,
    ) -> AFMRasterScientificResult:
        """Execute one AFM raster experiment and return scientific data.

        Fresh PID-controller and scanner instances are constructed for every
        run so repeated experiments do not inherit hidden dynamic state from
        previous executions.
        """

        pid_controller = PIDController(
            proportional_gain=configuration.proportional_gain,
            integral_gain=configuration.integral_gain,
            derivative_gain=configuration.derivative_gain,
            minimum_control_output=(
                configuration.minimum_scanner_z_position_meters
            ),
            maximum_control_output=(
                configuration.maximum_scanner_z_position_meters
            ),
        )

        z_scanner = FirstOrderZScanner(
            response_time_constant_seconds=(
                configuration.scanner_response_time_constant_seconds
            ),
            minimum_z_position_meters=(
                configuration.minimum_scanner_z_position_meters
            ),
            maximum_z_position_meters=(
                configuration.maximum_scanner_z_position_meters
            ),
            initial_z_position_meters=(
                configuration.initial_scanner_z_position_meters
            ),
        )

        raster_scan_result = run_afm_raster_scan(
            afm_sample_state=afm_sample_state,
            tip_reference_z_position_meters=(
                configuration.tip_reference_z_position_meters
            ),
            tip_elastic_modulus_pascals=(
                configuration.tip_elastic_modulus_pascals
            ),
            tip_poisson_ratio=(
                configuration.tip_poisson_ratio
            ),
            tip_radius_meters=(
                configuration.tip_radius_meters
            ),
            cantilever_spring_constant_newtons_per_meter=(
                configuration
                .cantilever_spring_constant_newtons_per_meter
            ),
            force_setpoint_newtons=(
                configuration.force_setpoint_newtons
            ),
            feedback_timestep_seconds=(
                configuration.feedback_timestep_seconds
            ),
            feedback_substeps_per_pixel=(
                configuration.feedback_substeps_per_pixel
            ),
            initial_settling_substeps=(
                configuration.initial_settling_substeps
            ),
            pid_controller=pid_controller,
            z_scanner=z_scanner,
        )

        scientific_result = (
            build_afm_raster_scientific_result(
                raster_scan_result=raster_scan_result,
                afm_sample_state=afm_sample_state,
            )
        )

        _attach_experiment_configuration_metadata(
            scientific_result=scientific_result,
            afm_sample_state=afm_sample_state,
            configuration=configuration,
        )

        return scientific_result


def _attach_experiment_configuration_metadata(
    *,
    scientific_result: AFMRasterScientificResult,
    afm_sample_state: AFMSampleState,
    configuration: AFMContactModeConfiguration,
) -> None:
    """Attach experiment parameters required for scientific interpretation."""

    mean_x_pixel_spacing_meters = float(
        np.mean(
            np.diff(
                afm_sample_state.x_coordinates_meters
            )
        )
    )

    pixel_dwell_time_seconds = (
        configuration.feedback_timestep_seconds
        * configuration.feedback_substeps_per_pixel
    )

    nominal_x_scan_speed_meters_per_second = (
        mean_x_pixel_spacing_meters
        / pixel_dwell_time_seconds
    )

    scientific_result.dataset.attrs.update(
        {
            "tip_reference_z_position_meters": (
                configuration.tip_reference_z_position_meters
            ),
            "tip_elastic_modulus_pascals": (
                configuration.tip_elastic_modulus_pascals
            ),
            "tip_poisson_ratio": (
                configuration.tip_poisson_ratio
            ),
            "tip_radius_meters": (
                configuration.tip_radius_meters
            ),
            "cantilever_spring_constant_newtons_per_meter": (
                configuration
                .cantilever_spring_constant_newtons_per_meter
            ),
            "force_setpoint_newtons": (
                configuration.force_setpoint_newtons
            ),
            "pid_proportional_gain": (
                configuration.proportional_gain
            ),
            "pid_integral_gain": (
                configuration.integral_gain
            ),
            "pid_derivative_gain": (
                configuration.derivative_gain
            ),
            "scanner_response_time_constant_seconds": (
                configuration.scanner_response_time_constant_seconds
            ),
            "minimum_scanner_z_position_meters": (
                configuration.minimum_scanner_z_position_meters
            ),
            "maximum_scanner_z_position_meters": (
                configuration.maximum_scanner_z_position_meters
            ),
            "initial_scanner_z_position_meters": (
                configuration.initial_scanner_z_position_meters
            ),
            "scan_width_pixels": (
                afm_sample_state.pixel_shape[1]
            ),
            "scan_height_pixels": (
                afm_sample_state.pixel_shape[0]
            ),
            "mean_x_pixel_spacing_meters": (
                mean_x_pixel_spacing_meters
            ),
            "nominal_x_scan_speed_meters_per_second": (
                nominal_x_scan_speed_meters_per_second
            ),
        }
    )


def _validate_poisson_ratio(
    *,
    poisson_ratio: float,
    value_name: str,
) -> None:
    """Validate an isotropic Poisson ratio."""

    _validate_finite_scalar(
        scalar_value=poisson_ratio,
        scalar_name=value_name,
    )

    if not -1.0 < poisson_ratio < 0.5:
        raise ValueError(
            f"{value_name} must satisfy "
            "-1 < poisson_ratio < 0.5."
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
    """Require a finite scalar greater than zero."""

    _validate_finite_scalar(
        scalar_value=scalar_value,
        scalar_name=scalar_name,
    )

    if scalar_value <= 0.0:
        raise ValueError(
            f"{scalar_name} must be greater than zero."
        )


def _validate_nonnegative_finite_scalar(
    *,
    scalar_value: float,
    scalar_name: str,
) -> None:
    """Require a finite scalar greater than or equal to zero."""

    _validate_finite_scalar(
        scalar_value=scalar_value,
        scalar_name=scalar_name,
    )

    if scalar_value < 0.0:
        raise ValueError(
            f"{scalar_name} cannot be negative."
        )


def _validate_finite_scalar(
    *,
    scalar_value: float,
    scalar_name: str,
) -> None:
    """Require a finite scalar value."""

    if not math.isfinite(scalar_value):
        raise ValueError(
            f"{scalar_name} must be finite."
        )