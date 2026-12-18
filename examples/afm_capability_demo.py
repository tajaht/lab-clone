"""Minimal standalone demonstration of the LabClone AFM capability."""

from labclone.capabilities.afm import (
    AFMCapability,
    AFMContactModeConfiguration,
    create_step_edge_afm_sample_state,
)


def main() -> None:
    """Run a deterministic contact-mode AFM raster experiment."""

    afm_sample_state = create_step_edge_afm_sample_state(
        scan_width_meters=8.0e-6,
        scan_height_meters=4.0e-6,
        scan_width_pixels=17,
        scan_height_pixels=5,
        sample_elastic_modulus_pascals=2.0e9,
        step_height_meters=100.0e-12,
        step_x_position_meters=0.0,
        sample_adhesion_energy_joules_per_square_meter=0.05,
        sample_poisson_ratio=0.35,
    )

    afm_experiment_configuration = (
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
            minimum_scanner_z_position_meters=0.0,
            maximum_scanner_z_position_meters=2.0e-9,
            initial_scanner_z_position_meters=0.0,
        )
    )

    afm_capability = AFMCapability()

    scientific_result = (
        afm_capability.run_raster_scan(
            afm_sample_state=afm_sample_state,
            configuration=afm_experiment_configuration,
        )
    )

    print(scientific_result.dataset)

    print()
    print("AFM raster metrics")
    print(
        "Row-relative height RMSE (m):",
        scientific_result.metrics.row_relative_height_rmse_meters,
    )
    print(
        "Row-relative height MAE (m):",
        scientific_result.metrics.row_relative_height_mae_meters,
    )
    print(
        "Mean absolute feedback error (N):",
        scientific_result.metrics.mean_absolute_feedback_error_newtons,
    )
    print(
        "Maximum absolute feedback error (N):",
        scientific_result.metrics.maximum_absolute_feedback_error_newtons,
    )


if __name__ == "__main__":
    main()