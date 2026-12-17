"""Quasi-static cantilever mechanics for the LabClone AFM capability."""

from __future__ import annotations

import math


def calculate_quasi_static_cantilever_deflection_meters(
    *,
    tip_sample_force_newtons: float,
    cantilever_spring_constant_newtons_per_meter: float,
) -> float:
    """Calculate quasi-static cantilever deflection from tip-sample force.

    The model uses Hooke's law in the quasi-static limit:

        deflection = tip_sample_force / cantilever_spring_constant

    Sign convention:
        Positive tip-sample force produces positive cantilever deflection.
        Negative tip-sample force produces negative cantilever deflection.

    Preserving the force sign allows the same cantilever relation to remain
    valid when attractive interactions are introduced in later AFM models.
    """

    _validate_finite_tip_sample_force(
        tip_sample_force_newtons=tip_sample_force_newtons,
    )

    _validate_positive_cantilever_spring_constant(
        cantilever_spring_constant_newtons_per_meter=(
            cantilever_spring_constant_newtons_per_meter
        ),
    )

    cantilever_deflection_meters = (
        tip_sample_force_newtons
        / cantilever_spring_constant_newtons_per_meter
    )

    return cantilever_deflection_meters


def _validate_finite_tip_sample_force(
    *,
    tip_sample_force_newtons: float,
) -> None:
    """Require the tip-sample force to be finite."""

    if not math.isfinite(tip_sample_force_newtons):
        raise ValueError(
            "tip_sample_force_newtons must be finite."
        )


def _validate_positive_cantilever_spring_constant(
    *,
    cantilever_spring_constant_newtons_per_meter: float,
) -> None:
    """Require a finite, positive cantilever spring constant."""

    if not math.isfinite(
        cantilever_spring_constant_newtons_per_meter
    ):
        raise ValueError(
            "cantilever_spring_constant_newtons_per_meter "
            "must be finite."
        )

    if cantilever_spring_constant_newtons_per_meter <= 0.0:
        raise ValueError(
            "cantilever_spring_constant_newtons_per_meter "
            "must be greater than zero."
        )