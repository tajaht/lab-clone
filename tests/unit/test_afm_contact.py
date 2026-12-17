"""Unit tests for AFM Hertz tip-sample contact mechanics."""

import math

import pytest

from labclone.capabilities.afm.contact import (
    calculate_effective_elastic_modulus_pascals,
    calculate_hertz_contact_force_newtons,
)


def test_effective_elastic_modulus_matches_contact_mechanics_equation() -> None:
    sample_elastic_modulus_pascals = 2.0e9
    sample_poisson_ratio = 0.35

    tip_elastic_modulus_pascals = 130.0e9
    tip_poisson_ratio = 0.28

    expected_effective_elastic_modulus_pascals = 1.0 / (
        (
            1.0 - sample_poisson_ratio**2
        )
        / sample_elastic_modulus_pascals
        +
        (
            1.0 - tip_poisson_ratio**2
        )
        / tip_elastic_modulus_pascals
    )

    calculated_effective_elastic_modulus_pascals = (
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

    assert calculated_effective_elastic_modulus_pascals == pytest.approx(
        expected_effective_elastic_modulus_pascals
    )


def test_hertz_contact_force_matches_equation() -> None:
    effective_elastic_modulus_pascals = 2.0e9
    tip_radius_meters = 10.0e-9
    tip_sample_indentation_meters = 1.0e-9

    expected_hertz_contact_force_newtons = (
        (4.0 / 3.0)
        * effective_elastic_modulus_pascals
        * math.sqrt(tip_radius_meters)
        * tip_sample_indentation_meters**1.5
    )

    calculated_hertz_contact_force_newtons = (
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

    assert calculated_hertz_contact_force_newtons == pytest.approx(
        expected_hertz_contact_force_newtons
    )


def test_hertz_contact_force_is_zero_at_zero_indentation() -> None:
    contact_force_newtons = calculate_hertz_contact_force_newtons(
        effective_elastic_modulus_pascals=2.0e9,
        tip_radius_meters=10.0e-9,
        tip_sample_indentation_meters=0.0,
    )

    assert contact_force_newtons == 0.0


def test_hertz_contact_force_is_zero_without_contact() -> None:
    contact_force_newtons = calculate_hertz_contact_force_newtons(
        effective_elastic_modulus_pascals=2.0e9,
        tip_radius_meters=10.0e-9,
        tip_sample_indentation_meters=-5.0e-9,
    )

    assert contact_force_newtons == 0.0


def test_hertz_contact_force_scales_with_indentation_to_three_halves() -> None:
    smaller_indentation_meters = 1.0e-9
    larger_indentation_meters = 4.0e-9

    smaller_contact_force_newtons = (
        calculate_hertz_contact_force_newtons(
            effective_elastic_modulus_pascals=2.0e9,
            tip_radius_meters=10.0e-9,
            tip_sample_indentation_meters=(
                smaller_indentation_meters
            ),
        )
    )

    larger_contact_force_newtons = (
        calculate_hertz_contact_force_newtons(
            effective_elastic_modulus_pascals=2.0e9,
            tip_radius_meters=10.0e-9,
            tip_sample_indentation_meters=(
                larger_indentation_meters
            ),
        )
    )

    expected_force_ratio = (
        larger_indentation_meters
        / smaller_indentation_meters
    ) ** 1.5

    calculated_force_ratio = (
        larger_contact_force_newtons
        / smaller_contact_force_newtons
    )

    assert calculated_force_ratio == pytest.approx(
        expected_force_ratio
    )


def test_hertz_contact_force_scales_with_square_root_of_tip_radius() -> None:
    smaller_tip_radius_meters = 10.0e-9
    larger_tip_radius_meters = 40.0e-9

    smaller_radius_contact_force_newtons = (
        calculate_hertz_contact_force_newtons(
            effective_elastic_modulus_pascals=2.0e9,
            tip_radius_meters=smaller_tip_radius_meters,
            tip_sample_indentation_meters=1.0e-9,
        )
    )

    larger_radius_contact_force_newtons = (
        calculate_hertz_contact_force_newtons(
            effective_elastic_modulus_pascals=2.0e9,
            tip_radius_meters=larger_tip_radius_meters,
            tip_sample_indentation_meters=1.0e-9,
        )
    )

    expected_force_ratio = math.sqrt(
        larger_tip_radius_meters
        / smaller_tip_radius_meters
    )

    calculated_force_ratio = (
        larger_radius_contact_force_newtons
        / smaller_radius_contact_force_newtons
    )

    assert calculated_force_ratio == pytest.approx(
        expected_force_ratio
    )


def test_effective_elastic_modulus_rejects_invalid_sample_poisson_ratio() -> None:
    with pytest.raises(
        ValueError,
        match="sample_poisson_ratio",
    ):
        calculate_effective_elastic_modulus_pascals(
            sample_elastic_modulus_pascals=2.0e9,
            sample_poisson_ratio=0.5,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
        )


def test_hertz_contact_force_rejects_nonpositive_tip_radius() -> None:
    with pytest.raises(
        ValueError,
        match="tip_radius_meters",
    ):
        calculate_hertz_contact_force_newtons(
            effective_elastic_modulus_pascals=2.0e9,
            tip_radius_meters=0.0,
            tip_sample_indentation_meters=1.0e-9,
        )