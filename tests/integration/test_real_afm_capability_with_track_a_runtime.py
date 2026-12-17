import os
from pathlib import Path

import numpy as np
import pytest

from labclone.capabilities.afm import (
    AFMCapability,
    AFMContactModeConfiguration,
    create_step_edge_afm_sample_state,
)
from labclone.integration.afm_experiment_orchestrator import (
    AFMExperimentOrchestrator,
)
from labclone.integration.track_a_afm_runtime import (
    TrackAAFMRuntimeBinding,
)


POSITION_ABSOLUTE_TOLERANCE_METERS = (
    1.0e-10
)


def _get_workspace_root() -> Path:
    configured_workspace_root = os.environ.get(
        "LABCLONE_WORKSPACE"
    )

    if not configured_workspace_root:
        pytest.skip(
            "LABCLONE_WORKSPACE is not configured."
        )

    workspace_root = Path(
        configured_workspace_root
    )

    simulation_ready_component_path = (
        workspace_root
        / "components"
        / "cmp_edu_afm_001"
        / "component_simulation_ready.json"
    )

    if not (
        simulation_ready_component_path
        .is_file()
    ):
        pytest.skip(
            "Real EDU-AFM simulation-ready "
            "artifact is unavailable."
        )

    return workspace_root


def _create_configuration(
) -> AFMContactModeConfiguration:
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
        initial_settling_substeps=20,
        scanner_response_time_constant_seconds=0.005,
        minimum_scanner_z_position_meters=0.0,
        maximum_scanner_z_position_meters=2.0e-9,
        initial_scanner_z_position_meters=0.0,
    )


def test_real_track_a_runtime_replays_track_c_afm_trajectory() -> None:
    runtime_binding = (
        TrackAAFMRuntimeBinding
        .create_from_workspace(
            workspace_root=(
                _get_workspace_root()
            )
        )
    )

    nominal_hwm003_world_position_meters = (
        np.asarray(
            runtime_binding
            .nominal_hwm003_world_position_meters,
            dtype=float,
        )
    )

    afm_sample_state = (
        create_step_edge_afm_sample_state(
            scan_width_meters=8.0e-6,
            scan_height_meters=4.0e-6,
            scan_width_pixels=5,
            scan_height_pixels=3,
            sample_elastic_modulus_pascals=2.0e9,
            step_height_meters=100.0e-12,
            step_x_position_meters=0.0,
            sample_adhesion_energy_joules_per_square_meter=0.05,
            sample_poisson_ratio=0.35,
        )
    )

    orchestrator = AFMExperimentOrchestrator(
        afm_capability=AFMCapability(),
        stage_runtime_binding=(
            runtime_binding
        ),
    )

    scientific_result = (
        orchestrator.run_contact_mode_raster(
            afm_sample_state=(
                afm_sample_state
            ),
            configuration=(
                _create_configuration()
            ),
        )
    )

    dataset = scientific_result.dataset

    hwm003_world_x_position_meters = (
        dataset[
            "hwm003_world_x_position_meters"
        ].values
    )

    hwm003_world_y_position_meters = (
        dataset[
            "hwm003_world_y_position_meters"
        ].values
    )

    hwm003_world_z_position_meters = (
        dataset[
            "hwm003_world_z_position_meters"
        ].values
    )

    actual_scanner_z_position_meters = (
        dataset[
            "actual_scanner_z_position_meters"
        ].values
    )

    expected_world_x_position_meters = (
        nominal_hwm003_world_position_meters[0]
        + dataset.coords["x"].values[
            np.newaxis,
            :,
        ]
    )

    expected_world_y_position_meters = (
        nominal_hwm003_world_position_meters[1]
        + actual_scanner_z_position_meters
    )

    expected_world_z_position_meters = (
        nominal_hwm003_world_position_meters[2]
        - dataset.coords["y"].values[
            :,
            np.newaxis,
        ]
    )

    assert np.allclose(
        hwm003_world_x_position_meters,
        expected_world_x_position_meters,
        rtol=0.0,
        atol=POSITION_ABSOLUTE_TOLERANCE_METERS,
    )

    assert np.allclose(
        hwm003_world_y_position_meters,
        expected_world_y_position_meters,
        rtol=0.0,
        atol=POSITION_ABSOLUTE_TOLERANCE_METERS,
    )

    assert np.allclose(
        hwm003_world_z_position_meters,
        expected_world_z_position_meters,
        rtol=0.0,
        atol=POSITION_ABSOLUTE_TOLERANCE_METERS,
    )

    reset_position = (
        runtime_binding
        .get_logical_afm_position()
    )

    assert np.allclose(
        (
            reset_position.x_position_meters,
            reset_position.y_position_meters,
            reset_position.z_position_meters,
        ),
        (0.0, 0.0, 0.0),
        rtol=0.0,
        atol=1.0e-12,
    )