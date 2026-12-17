"""Unit tests for structured AFM raster datasets and metrics."""

import numpy as np
import pytest
import xarray as xr

from labclone.capabilities.afm.pid import PIDController
from labclone.capabilities.afm.raster import (
    run_afm_raster_scan,
)
from labclone.capabilities.afm.result import (
    build_afm_raster_scientific_result,
    calculate_afm_raster_metrics,
)
from labclone.capabilities.afm.sample import (
    create_step_edge_afm_sample_state,
)
from labclone.capabilities.afm.scanner import (
    FirstOrderZScanner,
)


def _create_result_test_sample():
    """Create the deterministic sample used by structured-result tests."""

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


def _create_result_test_pid_controller() -> PIDController:
    """Create the PI controller used by structured-result tests."""

    return PIDController(
        proportional_gain=0.1,
        integral_gain=5.0,
        derivative_gain=0.0,
        minimum_control_output=0.0,
        maximum_control_output=2.0e-9,
    )


def _create_result_test_z_scanner() -> FirstOrderZScanner:
    """Create the Z scanner used by structured-result tests."""

    return FirstOrderZScanner(
        response_time_constant_seconds=0.005,
        minimum_z_position_meters=0.0,
        maximum_z_position_meters=2.0e-9,
        initial_z_position_meters=0.0,
    )


def _create_result_test_raster(
    *,
    feedback_substeps_per_pixel: int = 10,
):
    """Create one deterministic raster result."""

    afm_sample_state = (
        _create_result_test_sample()
    )

    raster_scan_result = run_afm_raster_scan(
        afm_sample_state=afm_sample_state,
        tip_reference_z_position_meters=0.0,
        tip_elastic_modulus_pascals=130.0e9,
        tip_poisson_ratio=0.28,
        tip_radius_meters=10.0e-9,
        cantilever_spring_constant_newtons_per_meter=0.5,
        force_setpoint_newtons=1.0e-9,
        feedback_timestep_seconds=0.001,
        feedback_substeps_per_pixel=(
            feedback_substeps_per_pixel
        ),
        initial_settling_substeps=200,
        pid_controller=(
            _create_result_test_pid_controller()
        ),
        z_scanner=(
            _create_result_test_z_scanner()
        ),
    )

    return (
        afm_sample_state,
        raster_scan_result,
    )


def test_structured_result_contains_xarray_dataset() -> None:
    (
        afm_sample_state,
        raster_scan_result,
    ) = _create_result_test_raster()

    scientific_result = (
        build_afm_raster_scientific_result(
            raster_scan_result=raster_scan_result,
            afm_sample_state=afm_sample_state,
        )
    )

    assert isinstance(
        scientific_result.dataset,
        xr.Dataset,
    )

    assert scientific_result.dataset.sizes == {
        "y": 3,
        "x": 9,
    }


def test_structured_dataset_contains_required_scientific_channels() -> None:
    (
        afm_sample_state,
        raster_scan_result,
    ) = _create_result_test_raster()

    scientific_result = (
        build_afm_raster_scientific_result(
            raster_scan_result=raster_scan_result,
            afm_sample_state=afm_sample_state,
        )
    )

    required_data_variables = {
        "true_surface_height_meters",
        "true_row_relative_surface_height_meters",
        "measured_row_relative_surface_height_meters",
        "effective_elastic_modulus_pascals",
        "actual_scanner_z_position_meters",
        "requested_scanner_z_position_meters",
        "commanded_scanner_z_position_meters",
        "tip_sample_indentation_meters",
        "tip_sample_force_newtons",
        "cantilever_deflection_meters",
        "feedback_error_newtons",
        "sample_adhesion_energy_joules_per_square_meter",
        "sample_poisson_ratio",
    }

    assert required_data_variables.issubset(
        set(scientific_result.dataset.data_vars)
    )


def test_structured_dataset_preserves_numeric_raster_values() -> None:
    (
        afm_sample_state,
        raster_scan_result,
    ) = _create_result_test_raster()

    scientific_result = (
        build_afm_raster_scientific_result(
            raster_scan_result=raster_scan_result,
            afm_sample_state=afm_sample_state,
        )
    )

    np.testing.assert_allclose(
        scientific_result.dataset[
            "true_surface_height_meters"
        ].values,
        raster_scan_result.true_surface_height_meters,
    )

    np.testing.assert_allclose(
        scientific_result.dataset[
            "measured_row_relative_surface_height_meters"
        ].values,
        (
            raster_scan_result
            .scanner_derived_row_relative_surface_height_meters
        ),
    )

    np.testing.assert_allclose(
        scientific_result.dataset[
            "sample_adhesion_energy_joules_per_square_meter"
        ].values,
        (
            afm_sample_state
            .sample_adhesion_energy_joules_per_square_meter
        ),
    )


def test_afm_raster_metrics_match_direct_numpy_calculation() -> None:
    (
        _,
        raster_scan_result,
    ) = _create_result_test_raster()

    raster_metrics = (
        calculate_afm_raster_metrics(
            raster_scan_result=raster_scan_result,
        )
    )

    row_relative_height_error_meters = (
        raster_scan_result.scanner_derived_row_relative_surface_height_meters
        - raster_scan_result.true_row_relative_surface_height_meters
    )

    expected_rmse_meters = float(
        np.sqrt(
            np.mean(
                np.square(
                    row_relative_height_error_meters
                )
            )
        )
    )

    expected_mae_meters = float(
        np.mean(
            np.abs(
                row_relative_height_error_meters
            )
        )
    )

    expected_mean_absolute_feedback_error_newtons = float(
        np.mean(
            np.abs(
                raster_scan_result.feedback_error_newtons
            )
        )
    )

    expected_maximum_absolute_feedback_error_newtons = float(
        np.max(
            np.abs(
                raster_scan_result.feedback_error_newtons
            )
        )
    )

    assert raster_metrics.row_relative_height_rmse_meters == pytest.approx(
        expected_rmse_meters
    )

    assert raster_metrics.row_relative_height_mae_meters == pytest.approx(
        expected_mae_meters
    )

    assert (
        raster_metrics.mean_absolute_feedback_error_newtons
        == pytest.approx(
            expected_mean_absolute_feedback_error_newtons
        )
    )

    assert (
        raster_metrics.maximum_absolute_feedback_error_newtons
        == pytest.approx(
            expected_maximum_absolute_feedback_error_newtons
        )
    )


def test_structured_dataset_records_metrics_and_model_metadata() -> None:
    (
        afm_sample_state,
        raster_scan_result,
    ) = _create_result_test_raster()

    scientific_result = (
        build_afm_raster_scientific_result(
            raster_scan_result=raster_scan_result,
            afm_sample_state=afm_sample_state,
        )
    )

    assert scientific_result.dataset.attrs[
        "contact_model"
    ] == "Hertz repulsive contact"

    assert scientific_result.dataset.attrs[
        "raster_execution_mode"
    ] == "independent left-to-right scan rows"

    assert scientific_result.dataset.attrs[
        "row_relative_height_rmse_meters"
    ] == pytest.approx(
        scientific_result.metrics.row_relative_height_rmse_meters
    )

    assert scientific_result.dataset[
        "tip_sample_force_newtons"
    ].attrs["units"] == "N"

    assert scientific_result.dataset[
        "true_surface_height_meters"
    ].attrs["units"] == "m"


def test_structured_result_rejects_mismatched_sample_shape() -> None:
    (
        _,
        raster_scan_result,
    ) = _create_result_test_raster()

    mismatched_sample_state = (
        create_step_edge_afm_sample_state(
            scan_width_meters=8.0e-6,
            scan_height_meters=2.0e-6,
            scan_width_pixels=7,
            scan_height_pixels=3,
            sample_elastic_modulus_pascals=2.0e9,
            step_height_meters=100.0e-12,
            step_x_position_meters=0.0,
            sample_poisson_ratio=0.35,
        )
    )

    with pytest.raises(
        ValueError,
        match="pixel shape",
    ):
        build_afm_raster_scientific_result(
            raster_scan_result=raster_scan_result,
            afm_sample_state=mismatched_sample_state,
        )