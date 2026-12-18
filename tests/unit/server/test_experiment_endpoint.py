from pathlib import Path

from fastapi.testclient import (
    TestClient,
)

from labclone.server.app import (
    create_labclone_api_application,
)


def _create_experiment_request_payload(
) -> dict:
    return {
        "component_id": (
            "cmp_edu_afm_001"
        ),
        "capability": "afm",

        "sample": {
            "scan_width_meters": 8.0e-6,
            "scan_height_meters": 4.0e-6,

            "scan_width_pixels": 5,
            "scan_height_pixels": 3,

            "sample_elastic_modulus_pascals": 2.0e9,

            "step_height_meters": 100.0e-12,
            "step_x_position_meters": 0.0,

            "sample_adhesion_energy_joules_per_square_meter": 0.05,

            "sample_poisson_ratio": 0.35,
        },

        "configuration": {
            "tip_reference_z_position_meters": 0.0,

            "tip_elastic_modulus_pascals": 130.0e9,

            "tip_poisson_ratio": 0.28,

            "tip_radius_meters": 10.0e-9,

            "cantilever_spring_constant_newtons_per_meter": 0.5,

            "force_setpoint_newtons": 1.0e-9,

            "proportional_gain": 0.1,
            "integral_gain": 5.0,
            "derivative_gain": 0.0,

            "feedback_timestep_seconds": 0.001,

            "feedback_substeps_per_pixel": 10,

            "initial_settling_substeps": 20,

            "scanner_response_time_constant_seconds": 0.005,

            "minimum_scanner_z_position_meters": 0.0,

            "maximum_scanner_z_position_meters": 2.0e-9,

            "initial_scanner_z_position_meters": 0.0,
        },
    }


def test_create_experiment_persists_configuration(
    tmp_path: Path,
) -> None:
    application = (
        create_labclone_api_application(
            workspace_root=tmp_path
        )
    )

    test_client = TestClient(
        application
    )

    response = test_client.post(
        "/experiments",
        json=(
            _create_experiment_request_payload()
        ),
    )

    assert response.status_code == 200

    response_payload = (
        response.json()
    )

    assert (
        response_payload["status"]
        == "configured"
    )

    experiment_id = (
        response_payload[
            "experiment_id"
        ]
    )

    configuration_path = (
        tmp_path
        / "experiments"
        / experiment_id
        / "config.json"
    )

    assert configuration_path.is_file()