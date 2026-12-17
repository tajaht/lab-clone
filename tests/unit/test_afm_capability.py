"""Unit tests for the high-level LabClone AFM capability."""

import numpy as np
import pytest

from labclone.capabilities.afm.capability import (
    AFMCapability,
    AFMContactModeConfiguration,
)
from labclone.capabilities.afm.result import (
    AFMRasterScientificResult,
)
from labclone.capabilities.afm.sample import (
    create_step_edge_afm_sample_state,
)


def _create_capability_test_sample():
    """Create the deterministic sample used by capability tests."""

    return create_step_edge_afm_sample_state(
        scan_width_meters=8.0e-6,
        scan_height_meters=2.0e-6,
        scan_width_pixels=9,
        scan_height_pixels=3,
        sample_elastic_modulus_pascals=2.0e9,
        step_height_meters=100.0e-12,
        step_x_position_meters=0.0,
        sample_adhesion_energy_joules_per_square_meter=0.05,
        sample_poisson_ratio=0.35,
    )


def _create_capability_test_configuration() -> (
    AFMContactModeConfiguration
):
    """Create the standard contact-mode configuration."""

    return AFMContactModeConfiguration(
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        proportional_gain=0.1,
        integral_gain=5.0,
        derivative_gain=0.0,
        feedback_timestep_seconds=0.001,
        feedback_substeps_per_pixel=10,
        initial_settling_substeps=200,
        scanner_response_time_constant_seconds=0.005,
        minimum_scanner_z_position_meters=0.0,
        maximum_scanner_z_position_meters=2.0e-9,
        initial_scanner_z_position_meters=0.0,
    )


def test_afm_capability_returns_structured_scientific_result() -> None:
    afm_capability = AFMCapability()

    scientific_result = afm_capability.run_raster_scan(
        afm_sample_state=(
            _create_capability_test_sample()
        ),
        configuration=(
            _create_capability_test_configuration()
        ),
    )

    assert isinstance(
        scientific_result,
        AFMRasterScientificResult,
    )

    assert scientific_result.dataset.sizes == {
        "y": 3,
        "x": 9,
    }


def test_afm_capability_records_experiment_configuration_metadata() -> None:
    afm_capability = AFMCapability()

    configuration = (
        _create_capability_test_configuration()
    )

    scientific_result = afm_capability.run_raster_scan(
        afm_sample_state=(
            _create_capability_test_sample()
        ),
        configuration=configuration,
    )

    dataset_attributes = (
        scientific_result.dataset.attrs
    )

    assert dataset_attributes[
        "tip_radius_meters"
    ] == pytest.approx(
        configuration.tip_radius_meters
    )

    assert dataset_attributes[
        "cantilever_spring_constant_newtons_per_meter"
    ] == pytest.approx(
        configuration.cantilever_spring_constant_newtons_per_meter
    )

    assert dataset_attributes[
        "force_setpoint_newtons"
    ] == pytest.approx(
        configuration.force_setpoint_newtons
    )

    assert dataset_attributes[
        "pid_proportional_gain"
    ] == pytest.approx(
        configuration.proportional_gain
    )

    assert dataset_attributes[
        "scanner_response_time_constant_seconds"
    ] == pytest.approx(
        configuration.scanner_response_time_constant_seconds
    )


def test_afm_capability_repeated_runs_are_deterministic() -> None:
    afm_capability = AFMCapability()

    afm_sample_state = (
        _create_capability_test_sample()
    )

    configuration = (
        _create_capability_test_configuration()
    )

    first_scientific_result = (
        afm_capability.run_raster_scan(
            afm_sample_state=afm_sample_state,
            configuration=configuration,
        )
    )

    second_scientific_result = (
        afm_capability.run_raster_scan(
            afm_sample_state=afm_sample_state,
            configuration=configuration,
        )
    )

    np.testing.assert_allclose(
        first_scientific_result.dataset[
            "actual_scanner_z_position_meters"
        ].values,
        second_scientific_result.dataset[
            "actual_scanner_z_position_meters"
        ].values,
    )

    np.testing.assert_allclose(
        first_scientific_result.dataset[
            "tip_sample_force_newtons"
        ].values,
        second_scientific_result.dataset[
            "tip_sample_force_newtons"
        ].values,
    )


def test_afm_capability_records_nominal_x_scan_speed() -> None:
    afm_capability = AFMCapability()

    afm_sample_state = (
        _create_capability_test_sample()
    )

    configuration = (
        _create_capability_test_configuration()
    )

    scientific_result = afm_capability.run_raster_scan(
        afm_sample_state=afm_sample_state,
        configuration=configuration,
    )

    mean_x_pixel_spacing_meters = float(
        np.mean(
            np.diff(
                afm_sample_state.x_coordinates_meters
            )
        )
    )

    expected_nominal_x_scan_speed_meters_per_second = (
        mean_x_pixel_spacing_meters
        / (
            configuration.feedback_timestep_seconds
            * configuration.feedback_substeps_per_pixel
        )
    )

    assert scientific_result.dataset.attrs[
        "nominal_x_scan_speed_meters_per_second"
    ] == pytest.approx(
        expected_nominal_x_scan_speed_meters_per_second
    )


def test_afm_configuration_rejects_invalid_scanner_travel() -> None:
    with pytest.raises(
        ValueError,
        match="minimum_scanner_z_position_meters",
    ):
        AFMContactModeConfiguration(
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            proportional_gain=0.1,
            integral_gain=5.0,
            derivative_gain=0.0,
            feedback_timestep_seconds=0.001,
            feedback_substeps_per_pixel=10,
            initial_settling_substeps=200,
            scanner_response_time_constant_seconds=0.005,
            minimum_scanner_z_position_meters=2.0e-9,
            maximum_scanner_z_position_meters=2.0e-9,
            initial_scanner_z_position_meters=2.0e-9,
        )


def test_afm_configuration_rejects_negative_pid_gain() -> None:
    with pytest.raises(
        ValueError,
        match="proportional_gain",
    ):
        AFMContactModeConfiguration(
            tip_reference_z_position_meters=0.0,
            tip_elastic_modulus_pascals=130.0e9,
            tip_poisson_ratio=0.28,
            tip_radius_meters=10.0e-9,
            cantilever_spring_constant_newtons_per_meter=0.5,
            force_setpoint_newtons=1.0e-9,
            proportional_gain=-0.1,
            integral_gain=5.0,
            derivative_gain=0.0,
            feedback_timestep_seconds=0.001,
            feedback_substeps_per_pixel=10,
            initial_settling_substeps=200,
            scanner_response_time_constant_seconds=0.005,
            minimum_scanner_z_position_meters=0.0,
            maximum_scanner_z_position_meters=2.0e-9,
            initial_scanner_z_position_meters=0.0,
        )