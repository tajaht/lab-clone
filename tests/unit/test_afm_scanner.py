"""Unit tests for first-order AFM Z-scanner dynamics."""

import math

import pytest

from labclone.capabilities.afm.scanner import (
    FirstOrderZScanner,
)


def test_z_scanner_initializes_at_configured_position() -> None:
    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.1,
        minimum_z_position_meters=-1.0e-6,
        maximum_z_position_meters=1.0e-6,
        initial_z_position_meters=100.0e-9,
    )

    assert z_scanner.requested_scanner_z_position_meters == pytest.approx(
        100.0e-9
    )
    assert z_scanner.commanded_scanner_z_position_meters == pytest.approx(
        100.0e-9
    )
    assert z_scanner.actual_scanner_z_position_meters == pytest.approx(
        100.0e-9
    )


def test_z_scanner_update_matches_exact_first_order_solution() -> None:
    response_time_constant_seconds = 0.1
    timestep_seconds = 0.05
    requested_scanner_z_position_meters = 200.0e-9

    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=(
            response_time_constant_seconds
        ),
        minimum_z_position_meters=-1.0e-6,
        maximum_z_position_meters=1.0e-6,
        initial_z_position_meters=0.0,
    )

    expected_actual_scanner_z_position_meters = (
        requested_scanner_z_position_meters
        + (
            0.0
            - requested_scanner_z_position_meters
        )
        * math.exp(
            -timestep_seconds
            / response_time_constant_seconds
        )
    )

    actual_scanner_z_position_meters = z_scanner.update(
        requested_scanner_z_position_meters=(
            requested_scanner_z_position_meters
        ),
        timestep_seconds=timestep_seconds,
    )

    assert actual_scanner_z_position_meters == pytest.approx(
        expected_actual_scanner_z_position_meters
    )


def test_z_scanner_has_finite_response_instead_of_instantaneous_motion() -> None:
    requested_scanner_z_position_meters = 500.0e-9

    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.1,
        minimum_z_position_meters=-1.0e-6,
        maximum_z_position_meters=1.0e-6,
    )

    actual_scanner_z_position_meters = z_scanner.update(
        requested_scanner_z_position_meters=(
            requested_scanner_z_position_meters
        ),
        timestep_seconds=0.01,
    )

    assert actual_scanner_z_position_meters > 0.0

    assert (
        actual_scanner_z_position_meters
        < requested_scanner_z_position_meters
    )


def test_z_scanner_converges_toward_constant_command() -> None:
    requested_scanner_z_position_meters = 400.0e-9

    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.05,
        minimum_z_position_meters=-1.0e-6,
        maximum_z_position_meters=1.0e-6,
    )

    for _ in range(50):
        z_scanner.update(
            requested_scanner_z_position_meters=(
                requested_scanner_z_position_meters
            ),
            timestep_seconds=0.05,
        )

    assert z_scanner.actual_scanner_z_position_meters == pytest.approx(
        requested_scanner_z_position_meters,
        abs=1.0e-18,
    )


def test_z_scanner_clips_requested_command_at_upper_travel_limit() -> None:
    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.1,
        minimum_z_position_meters=-500.0e-9,
        maximum_z_position_meters=500.0e-9,
    )

    requested_scanner_z_position_meters = 2.0e-6

    z_scanner.update(
        requested_scanner_z_position_meters=(
            requested_scanner_z_position_meters
        ),
        timestep_seconds=0.1,
    )

    assert z_scanner.requested_scanner_z_position_meters == pytest.approx(
        2.0e-6
    )

    assert z_scanner.commanded_scanner_z_position_meters == pytest.approx(
        500.0e-9
    )

    assert (
        z_scanner.actual_scanner_z_position_meters
        <= 500.0e-9
    )


def test_z_scanner_clips_requested_command_at_lower_travel_limit() -> None:
    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.1,
        minimum_z_position_meters=-500.0e-9,
        maximum_z_position_meters=500.0e-9,
    )

    requested_scanner_z_position_meters = -2.0e-6

    z_scanner.update(
        requested_scanner_z_position_meters=(
            requested_scanner_z_position_meters
        ),
        timestep_seconds=0.1,
    )

    assert z_scanner.requested_scanner_z_position_meters == pytest.approx(
        -2.0e-6
    )

    assert z_scanner.commanded_scanner_z_position_meters == pytest.approx(
        -500.0e-9
    )

    assert (
        z_scanner.actual_scanner_z_position_meters
        >= -500.0e-9
    )


def test_z_scanner_reset_restores_initial_state() -> None:
    initial_z_position_meters = 100.0e-9

    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.1,
        minimum_z_position_meters=-1.0e-6,
        maximum_z_position_meters=1.0e-6,
        initial_z_position_meters=initial_z_position_meters,
    )

    z_scanner.update(
        requested_scanner_z_position_meters=500.0e-9,
        timestep_seconds=0.1,
    )

    assert (
        z_scanner.actual_scanner_z_position_meters
        != pytest.approx(initial_z_position_meters)
    )

    z_scanner.reset()

    assert z_scanner.requested_scanner_z_position_meters == pytest.approx(
        initial_z_position_meters
    )
    assert z_scanner.commanded_scanner_z_position_meters == pytest.approx(
        initial_z_position_meters
    )
    assert z_scanner.actual_scanner_z_position_meters == pytest.approx(
        initial_z_position_meters
    )


def test_z_scanner_rejects_nonpositive_response_time_constant() -> None:
    with pytest.raises(
        ValueError,
        match="response_time_constant_seconds",
    ):
        FirstOrderZScanner(
            response_time_constant_seconds=0.0,
            minimum_z_position_meters=-1.0e-6,
            maximum_z_position_meters=1.0e-6,
        )


def test_z_scanner_rejects_invalid_travel_limit_order() -> None:
    with pytest.raises(
        ValueError,
        match="minimum_z_position_meters",
    ):
        FirstOrderZScanner(
            response_time_constant_seconds=0.1,
            minimum_z_position_meters=1.0e-6,
            maximum_z_position_meters=1.0e-6,
        )


def test_z_scanner_rejects_initial_position_outside_travel_limits() -> None:
    with pytest.raises(
        ValueError,
        match="initial_z_position_meters",
    ):
        FirstOrderZScanner(
            response_time_constant_seconds=0.1,
            minimum_z_position_meters=-1.0e-6,
            maximum_z_position_meters=1.0e-6,
            initial_z_position_meters=2.0e-6,
        )


def test_z_scanner_rejects_nonpositive_timestep() -> None:
    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.1,
        minimum_z_position_meters=-1.0e-6,
        maximum_z_position_meters=1.0e-6,
    )

    with pytest.raises(
        ValueError,
        match="timestep_seconds",
    ):
        z_scanner.update(
            requested_scanner_z_position_meters=100.0e-9,
            timestep_seconds=0.0,
        )


def test_z_scanner_rejects_nonfinite_requested_position() -> None:
    z_scanner = FirstOrderZScanner(
        response_time_constant_seconds=0.1,
        minimum_z_position_meters=-1.0e-6,
        maximum_z_position_meters=1.0e-6,
    )

    with pytest.raises(
        ValueError,
        match="requested_scanner_z_position_meters",
    ):
        z_scanner.update(
            requested_scanner_z_position_meters=float("nan"),
            timestep_seconds=0.1,
        )