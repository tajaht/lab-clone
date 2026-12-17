import numpy as np

from labclone.capabilities.afm import (
    AFMCapability,
    AFMContactModeConfiguration,
    create_step_edge_afm_sample_state,
)
from labclone.integration.afm_experiment_orchestrator import (
    AFMExperimentOrchestrator,
)
from labclone.integration.afm_stage import (
    AFMStagePose,
    AFMStagePosition,
)


class RecordingAFMStageRuntimeBinding:
    def __init__(self) -> None:
        self.commanded_positions: list[
            AFMStagePosition
        ] = []

        self.reset_count = 0

    def reset_to_nominal_position(
        self,
    ) -> AFMStagePose:
        self.reset_count += 1

        return AFMStagePose(
            logical_afm_position=AFMStagePosition(
                x_position_meters=0.0,
                y_position_meters=0.0,
                z_position_meters=0.0,
            ),
            hwm003_world_position_meters=(
                0.0,
                0.0,
                0.0,
            ),
        )

    def set_position(
        self,
        *,
        x_position_meters: float,
        y_position_meters: float,
        z_position_meters: float,
    ) -> AFMStagePose:
        requested_position = (
            AFMStagePosition(
                x_position_meters=(
                    x_position_meters
                ),
                y_position_meters=(
                    y_position_meters
                ),
                z_position_meters=(
                    z_position_meters
                ),
            )
        )

        self.commanded_positions.append(
            requested_position
        )

        return AFMStagePose(
            logical_afm_position=(
                requested_position
            ),
            hwm003_world_position_meters=(
                x_position_meters,
                z_position_meters,
                -y_position_meters,
            ),
        )


def _create_test_configuration(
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


def test_orchestrator_replays_exact_scientific_xyz_trajectory() -> None:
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

    stage_runtime_binding = (
        RecordingAFMStageRuntimeBinding()
    )

    orchestrator = AFMExperimentOrchestrator(
        afm_capability=AFMCapability(),
        stage_runtime_binding=(
            stage_runtime_binding
        ),
    )

    scientific_result = (
        orchestrator.run_contact_mode_raster(
            afm_sample_state=(
                afm_sample_state
            ),
            configuration=(
                _create_test_configuration()
            ),
        )
    )

    dataset = scientific_result.dataset

    expected_number_of_commands = (
        dataset.sizes["x"]
        * dataset.sizes["y"]
    )

    assert (
        len(
            stage_runtime_binding
            .commanded_positions
        )
        == expected_number_of_commands
    )

    first_command = (
        stage_runtime_binding
        .commanded_positions[0]
    )

    assert np.isclose(
        first_command.x_position_meters,
        float(
            dataset.coords["x"].values[0]
        ),
    )

    assert np.isclose(
        first_command.y_position_meters,
        float(
            dataset.coords["y"].values[0]
        ),
    )

    assert np.isclose(
        first_command.z_position_meters,
        float(
            dataset[
                "actual_scanner_z_position_meters"
            ].values[0, 0]
        ),
    )

    assert (
        "hwm003_world_x_position_meters"
        in dataset
    )

    assert (
        "hwm003_world_y_position_meters"
        in dataset
    )

    assert (
        "hwm003_world_z_position_meters"
        in dataset
    )

    assert (
        dataset.attrs[
            "apparatus_coupling_mode"
        ]
        == "post_run_same_trajectory_replay"
    )

    assert stage_runtime_binding.reset_count == 2