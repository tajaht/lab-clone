"""First-order Z-scanner dynamics for the LabClone AFM capability."""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass(slots=True)
class FirstOrderZScanner:
    """Model a finite-response AFM Z scanner with travel limits.

    The continuous scanner model is:

        tau * dz/dt + z = u

    where:
        tau is the scanner response time constant,
        z is the actual scanner Z position,
        u is the bounded scanner Z command.

    For a command held constant during one timestep, the exact discrete
    update is:

        z_next = u + (z_current - u) * exp(-dt / tau)

    Three scanner states are intentionally distinguished:

        requested_scanner_z_position_meters
            Command requested by the upstream controller.

        commanded_scanner_z_position_meters
            Requested command after application of scanner travel limits.

        actual_scanner_z_position_meters
            Physical scanner state after finite-response dynamics.
    """

    response_time_constant_seconds: float

    minimum_z_position_meters: float
    maximum_z_position_meters: float

    initial_z_position_meters: float = 0.0

    requested_scanner_z_position_meters: float = field(
        init=False,
    )
    commanded_scanner_z_position_meters: float = field(
        init=False,
    )
    actual_scanner_z_position_meters: float = field(
        init=False,
    )

    def __post_init__(self) -> None:
        """Validate scanner configuration and initialize dynamic state."""

        _validate_positive_finite_value(
            value=self.response_time_constant_seconds,
            value_name="response_time_constant_seconds",
        )

        _validate_finite_value(
            value=self.minimum_z_position_meters,
            value_name="minimum_z_position_meters",
        )
        _validate_finite_value(
            value=self.maximum_z_position_meters,
            value_name="maximum_z_position_meters",
        )
        _validate_finite_value(
            value=self.initial_z_position_meters,
            value_name="initial_z_position_meters",
        )

        if (
            self.minimum_z_position_meters
            >= self.maximum_z_position_meters
        ):
            raise ValueError(
                "minimum_z_position_meters must be less than "
                "maximum_z_position_meters."
            )

        if not (
            self.minimum_z_position_meters
            <= self.initial_z_position_meters
            <= self.maximum_z_position_meters
        ):
            raise ValueError(
                "initial_z_position_meters must lie within the "
                "configured scanner travel limits."
            )

        self.requested_scanner_z_position_meters = (
            self.initial_z_position_meters
        )
        self.commanded_scanner_z_position_meters = (
            self.initial_z_position_meters
        )
        self.actual_scanner_z_position_meters = (
            self.initial_z_position_meters
        )

    def update(
        self,
        *,
        requested_scanner_z_position_meters: float,
        timestep_seconds: float,
    ) -> float:
        """Advance the Z-scanner state by one timestep.

        The requested command is first clipped to the configured travel
        limits. The actual scanner position then approaches that bounded
        command according to the exact first-order response.
        """

        _validate_finite_value(
            value=requested_scanner_z_position_meters,
            value_name="requested_scanner_z_position_meters",
        )

        _validate_positive_finite_value(
            value=timestep_seconds,
            value_name="timestep_seconds",
        )

        commanded_scanner_z_position_meters = (
            _clip_scanner_z_command_to_travel_limits(
                requested_scanner_z_position_meters=(
                    requested_scanner_z_position_meters
                ),
                minimum_z_position_meters=(
                    self.minimum_z_position_meters
                ),
                maximum_z_position_meters=(
                    self.maximum_z_position_meters
                ),
            )
        )

        response_fraction = -math.expm1(
            -timestep_seconds
            / self.response_time_constant_seconds
        )

        updated_actual_scanner_z_position_meters = (
            self.actual_scanner_z_position_meters
            + response_fraction
            * (
                commanded_scanner_z_position_meters
                - self.actual_scanner_z_position_meters
            )
        )

        self.requested_scanner_z_position_meters = (
            requested_scanner_z_position_meters
        )
        self.commanded_scanner_z_position_meters = (
            commanded_scanner_z_position_meters
        )
        self.actual_scanner_z_position_meters = (
            updated_actual_scanner_z_position_meters
        )

        return self.actual_scanner_z_position_meters

    def reset(self) -> None:
        """Restore scanner state to the configured initial position."""

        self.requested_scanner_z_position_meters = (
            self.initial_z_position_meters
        )
        self.commanded_scanner_z_position_meters = (
            self.initial_z_position_meters
        )
        self.actual_scanner_z_position_meters = (
            self.initial_z_position_meters
        )


def _clip_scanner_z_command_to_travel_limits(
    *,
    requested_scanner_z_position_meters: float,
    minimum_z_position_meters: float,
    maximum_z_position_meters: float,
) -> float:
    """Clip a requested scanner command to physical travel limits."""

    return min(
        max(
            requested_scanner_z_position_meters,
            minimum_z_position_meters,
        ),
        maximum_z_position_meters,
    )


def _validate_positive_finite_value(
    *,
    value: float,
    value_name: str,
) -> None:
    """Require a scalar value to be finite and strictly positive."""

    if not math.isfinite(value):
        raise ValueError(
            f"{value_name} must be finite."
        )

    if value <= 0.0:
        raise ValueError(
            f"{value_name} must be greater than zero."
        )


def _validate_finite_value(
    *,
    value: float,
    value_name: str,
) -> None:
    """Require a scalar value to be finite."""

    if not math.isfinite(value):
        raise ValueError(
            f"{value_name} must be finite."
        )