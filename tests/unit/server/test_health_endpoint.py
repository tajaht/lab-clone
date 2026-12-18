from pathlib import Path

from fastapi.testclient import TestClient

from labclone.server.app import (
    create_labclone_api_application,
)


def test_health_endpoint_reports_backend_healthy_without_required_afm_artifacts(
    tmp_path: Path,
) -> None:
    application = (
        create_labclone_api_application(
            workspace_root=tmp_path,
        )
    )

    test_client = TestClient(
        application
    )

    response = test_client.get(
        "/health"
    )

    assert response.status_code == 200

    assert response.json() == {
        "service": "labclone-api",
        "status": "healthy",
        "edu_afm_artifacts_available": False,
    }


def test_health_endpoint_detects_required_edu_afm_artifacts(
    tmp_path: Path,
) -> None:
    component_directory = (
        tmp_path
        / "components"
        / "cmp_edu_afm_001"
    )

    mechanical_interpretation_directory = (
        component_directory
        / "mechanical_interpretation"
    )

    mujoco_articulated_directory = (
        component_directory
        / "mujoco_articulated"
    )

    mechanical_interpretation_directory.mkdir(
        parents=True
    )

    mujoco_articulated_directory.mkdir(
        parents=True
    )

    required_artifact_paths = (
        component_directory
        / "component.json",

        component_directory
        / "component_kinematic.json",

        component_directory
        / "component_simulation_ready.json",

        mechanical_interpretation_directory
        / "mechanical_review.json",

        mechanical_interpretation_directory
        / "mechanical_groups.json",

        mechanical_interpretation_directory
        / "reviewed_kinematic_specification.json",

        mechanical_interpretation_directory
        / "simulation_inertial_specification.json",

        mujoco_articulated_directory
        / "runtime_validation.json",
    )

    for required_artifact_path in (
        required_artifact_paths
    ):
        required_artifact_path.write_text(
            "{}",
            encoding="utf-8",
        )

    application = (
        create_labclone_api_application(
            workspace_root=tmp_path,
        )
    )

    test_client = TestClient(
        application
    )

    response = test_client.get(
        "/health"
    )

    assert response.status_code == 200

    assert response.json() == {
        "service": "labclone-api",
        "status": "healthy",
        "edu_afm_artifacts_available": True,
    }