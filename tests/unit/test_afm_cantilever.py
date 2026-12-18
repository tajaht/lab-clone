"""Unit tests for quasi-static AFM cantilever mechanics."""

import pytest

from labclone.capabilities.afm.cantilever import (
    calculate_quasi_static_cantilever_deflection_meters,
)


def test_quasi_static_cantilever_deflection_matches_hookes_law() -> None:
    tip_sample_force_newtons = 5.0e-9
    cantilever_spring_constant_newtons_per_meter = 0.5

    expected_cantilever_deflection_meters = (
        tip_sample_force_newtons
        / cantilever_spring_constant_newtons_per_meter
    )

    calculated_cantilever_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=tip_sample_force_newtons,
            cantilever_spring_constant_newtons_per_meter=(
                cantilever_spring_constant_newtons_per_meter
            ),
        )
    )

    assert calculated_cantilever_deflection_meters == pytest.approx(
        expected_cantilever_deflection_meters
    )


def test_zero_tip_sample_force_produces_zero_deflection() -> None:
    cantilever_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=0.0,
            cantilever_spring_constant_newtons_per_meter=0.5,
        )
    )

    assert cantilever_deflection_meters == 0.0


def test_positive_tip_sample_force_produces_positive_deflection() -> None:
    cantilever_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=5.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
        )
    )

    assert cantilever_deflection_meters > 0.0


def test_negative_tip_sample_force_produces_negative_deflection() -> None:
    cantilever_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=-5.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
        )
    )

    assert cantilever_deflection_meters < 0.0


def test_cantilever_deflection_scales_linearly_with_force() -> None:
    smaller_tip_sample_force_newtons = 2.0e-9
    larger_tip_sample_force_newtons = 6.0e-9

    smaller_force_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=(
                smaller_tip_sample_force_newtons
            ),
            cantilever_spring_constant_newtons_per_meter=0.5,
        )
    )

    larger_force_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=(
                larger_tip_sample_force_newtons
            ),
            cantilever_spring_constant_newtons_per_meter=0.5,
        )
    )

    expected_deflection_ratio = (
        larger_tip_sample_force_newtons
        / smaller_tip_sample_force_newtons
    )

    calculated_deflection_ratio = (
        larger_force_deflection_meters
        / smaller_force_deflection_meters
    )

    assert calculated_deflection_ratio == pytest.approx(
        expected_deflection_ratio
    )


def test_cantilever_deflection_is_inverse_to_spring_constant() -> None:
    softer_spring_constant_newtons_per_meter = 0.5
    stiffer_spring_constant_newtons_per_meter = 2.0

    softer_cantilever_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=4.0e-9,
            cantilever_spring_constant_newtons_per_meter=(
                softer_spring_constant_newtons_per_meter
            ),
        )
    )

    stiffer_cantilever_deflection_meters = (
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=4.0e-9,
            cantilever_spring_constant_newtons_per_meter=(
                stiffer_spring_constant_newtons_per_meter
            ),
        )
    )

    expected_deflection_ratio = (
        stiffer_spring_constant_newtons_per_meter
        / softer_spring_constant_newtons_per_meter
    )

    calculated_deflection_ratio = (
        softer_cantilever_deflection_meters
        / stiffer_cantilever_deflection_meters
    )

    assert calculated_deflection_ratio == pytest.approx(
        expected_deflection_ratio
    )


def test_cantilever_response_rejects_zero_spring_constant() -> None:
    with pytest.raises(
        ValueError,
        match="cantilever_spring_constant_newtons_per_meter",
    ):
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=5.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.0,
        )


def test_cantilever_response_rejects_negative_spring_constant() -> None:
    with pytest.raises(
        ValueError,
        match="cantilever_spring_constant_newtons_per_meter",
    ):
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=5.0e-9,
            cantilever_spring_constant_newtons_per_meter=-0.5,
        )


def test_cantilever_response_rejects_nonfinite_force() -> None:
    with pytest.raises(
        ValueError,
        match="tip_sample_force_newtons",
    ):
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=float("nan"),
            cantilever_spring_constant_newtons_per_meter=0.5,
        )


def test_cantilever_response_rejects_nonfinite_spring_constant() -> None:
    with pytest.raises(
        ValueError,
        match="cantilever_spring_constant_newtons_per_meter",
    ):
        calculate_quasi_static_cantilever_deflection_meters(
            tip_sample_force_newtons=5.0e-9,
            cantilever_spring_constant_newtons_per_meter=float("inf"),
        )