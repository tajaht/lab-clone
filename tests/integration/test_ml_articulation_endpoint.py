import json

from fastapi.testclient import (
    TestClient,
)

from labclone.server.app import (
    create_labclone_api_application,
)


def test_ml_articulation_endpoint_reads_persisted_prediction(
    tmp_path,
):
    articulation_prediction_directory = (
        tmp_path
        / "ml_predictions"
        / "cmp_cad_stage"
    )

    articulation_prediction_directory.mkdir(
        parents=True,
    )

    articulation_prediction_path = (
        articulation_prediction_directory
        / "articulation.json"
    )

    articulation_prediction_path.write_text(
        json.dumps(
            {
                "component_id": (
                    "cmp_cad_stage"
                ),
                "predictions": [
                    {
                        "parent_part": (
                            "part_0000"
                        ),
                        "child_part": (
                            "part_0001"
                        ),
                        "joint_type": (
                            "prismatic"
                        ),
                        "axis": None,
                        "axis_coordinate_frame": (
                            None
                        ),
                        "confidence": (
                            0.9545302987098694
                        ),
                        "model_name": (
                            "articulation_baseline_"
                            "symmetric_v003"
                        ),
                        "checkpoint": (
                            "articulation_baseline_"
                            "symmetric_v003_best.pt"
                        ),
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    api_application = (
        create_labclone_api_application(
            workspace_root=tmp_path,
        )
    )

    with TestClient(
        api_application
    ) as test_client:
        response = test_client.get(
            "/ml/articulation/"
            "cmp_cad_stage"
        )

    assert response.status_code == 200

    response_payload = (
        response.json()
    )

    assert (
        response_payload["component_id"]
        == "cmp_cad_stage"
    )

    articulation_prediction = (
        response_payload[
            "predictions"
        ][0]
    )

    assert (
        articulation_prediction[
            "parent_part"
        ]
        == "part_0000"
    )

    assert (
        articulation_prediction[
            "child_part"
        ]
        == "part_0001"
    )

    assert (
        articulation_prediction[
            "joint_type"
        ]
        == "prismatic"
    )

    assert (
        articulation_prediction[
            "axis"
        ]
        is None
    )

    assert (
        articulation_prediction[
            "model_name"
        ]
        == (
            "articulation_baseline_"
            "symmetric_v003"
        )
    )