"""Tip-sample contact mechanics for the LabClone AFM capability."""

from __future__ import annotations

import math


def calculate_effective_elastic_modulus_pascals(
    *,
    sample_elastic_modulus_pascals: float,
    sample_poisson_ratio: float,
    tip_elastic_modulus_pascals: float,
    tip_poisson_ratio: float,
) -> float:
    """Calculate the effective elastic modulus for Hertz contact.

    The effective modulus E* is calculated from:

        1 / E* =
            (1 - sample_poisson_ratio**2)
            / sample_elastic_modulus_pascals
            +
            (1 - tip_poisson_ratio**2)
            / tip_elastic_modulus_pascals

    All elastic moduli use pascals.
    """

    _validate_positive_finite_value(
        value=sample_elastic_modulus_pascals,
        value_name="sample_elastic_modulus_pascals",
    )
    _validate_positive_finite_value(
        value=tip_elastic_modulus_pascals,
        value_name="tip_elastic_modulus_pascals",
    )

    _validate_poisson_ratio(
        poisson_ratio=sample_poisson_ratio,
        value_name="sample_poisson_ratio",
    )
    _validate_poisson_ratio(
        poisson_ratio=tip_poisson_ratio,
        value_name="tip_poisson_ratio",
    )

    sample_compliance_per_pascal = (
        1.0 - sample_poisson_ratio**2
    ) / sample_elastic_modulus_pascals

    tip_compliance_per_pascal = (
        1.0 - tip_poisson_ratio**2
    ) / tip_elastic_modulus_pascals

    combined_contact_compliance_per_pascal = (
        sample_compliance_per_pascal
        + tip_compliance_per_pascal
    )

    effective_elastic_modulus_pascals = (
        1.0 / combined_contact_compliance_per_pascal
    )

    return effective_elastic_modulus_pascals


def calculate_hertz_contact_force_newtons(
    *,
    effective_elastic_modulus_pascals: float,
    tip_radius_meters: float,
    tip_sample_indentation_meters: float,
) -> float:
    """Calculate repulsive Hertz contact force.

    The model uses:

        F_H = (4 / 3) E* sqrt(R) delta**(3 / 2)

    where:
        E* is the effective elastic modulus,
        R is the AFM tip radius,
        delta is the tip-sample indentation.

    A zero or negative indentation represents no repulsive contact and
    therefore returns zero force.
    """

    _validate_positive_finite_value(
        value=effective_elastic_modulus_pascals,
        value_name="effective_elastic_modulus_pascals",
    )
    _validate_positive_finite_value(
        value=tip_radius_meters,
        value_name="tip_radius_meters",
    )

    if not math.isfinite(tip_sample_indentation_meters):
        raise ValueError(
            "tip_sample_indentation_meters must be finite."
        )

    if tip_sample_indentation_meters <= 0.0:
        return 0.0

    hertz_contact_force_newtons = (
        (4.0 / 3.0)
        * effective_elastic_modulus_pascals
        * math.sqrt(tip_radius_meters)
        * tip_sample_indentation_meters**1.5
    )

    return hertz_contact_force_newtons


def _validate_positive_finite_value(
    *,
    value: float,
    value_name: str,
) -> None:
    """Require a scalar physical parameter to be finite and positive."""

    if not math.isfinite(value):
        raise ValueError(
            f"{value_name} must be finite."
        )

    if value <= 0.0:
        raise ValueError(
            f"{value_name} must be greater than zero."
        )


def _validate_poisson_ratio(
    *,
    poisson_ratio: float,
    value_name: str,
) -> None:
    """Validate the physically admissible isotropic Poisson-ratio range."""

    if not math.isfinite(poisson_ratio):
        raise ValueError(
            f"{value_name} must be finite."
        )

    if not -1.0 < poisson_ratio < 0.5:
        raise ValueError(
            f"{value_name} must satisfy "
            "-1 < poisson_ratio < 0.5."
        )