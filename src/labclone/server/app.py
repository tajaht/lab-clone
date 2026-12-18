from pathlib import Path

from fastapi import (
    FastAPI,
    HTTPException,
)
from fastapi.middleware.cors import (
    CORSMiddleware,
)

from labclone.integration.edu_afm_artifacts import (
    EduAfmArtifactPaths,
)

from labclone.ml.contracts import (
    ArticulationPredictionSet,
)

from labclone.server.contracts import (
    BackendHealthResponse,
)
from labclone.server.experiment_contracts import (
    CreateAFMExperimentRequest,
    ExperimentCreatedResponse,
    ExperimentRunResponse,
    RunDatasetResponse,
    RunSummaryResponse,
)
from labclone.server.experiment_service import (
    AFMExperimentExecutionService,
)
from labclone.server.run_persistence import (
    RunPersistenceError,
)
from labclone.server.settings import (
    LabCloneServerSettings,
)


LABCLONE_WEB_ALLOWED_ORIGINS = (
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://labclone.org",
    "https://www.labclone.org",
    "https://labclone-web.vercel.app",
)


def create_labclone_api_application(
    *,
    workspace_root: Path | None = None,
) -> FastAPI:
    server_settings = (
        LabCloneServerSettings(
            workspace_root=(
                workspace_root
                .expanduser()
                .resolve()
            )
        )
        if workspace_root
        is not None
        else (
            LabCloneServerSettings
            .from_environment()
        )
    )

    edu_afm_artifact_paths = (
        EduAfmArtifactPaths
        .from_workspace_root(
            server_settings.workspace_root
        )
    )

    experiment_execution_service = (
        AFMExperimentExecutionService(
            workspace_root=(
                server_settings
                .workspace_root
            )
        )
    )

    api_application = FastAPI(
        title="LabClone API",
        version="0.1.0",
        description=(
            "Application boundary for the "
            "LabClone scientific digital twin platform."
        ),
    )

    api_application.add_middleware(
        CORSMiddleware,
        allow_origins=list(
            LABCLONE_WEB_ALLOWED_ORIGINS
        ),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @api_application.get(
        "/health",
        response_model=(
            BackendHealthResponse
        ),
        tags=["system"],
    )
    def read_backend_health(
    ) -> BackendHealthResponse:
        return BackendHealthResponse(
            edu_afm_artifacts_available=(
                edu_afm_artifact_paths
                .required_artifacts_exist()
            )
        )

    @api_application.get(
        "/ml/articulation/{component_id}",
        response_model=(
            ArticulationPredictionSet
        ),
        tags=["ml"],
    )
    def read_articulation_prediction(
        component_id: str,
    ) -> ArticulationPredictionSet:
        ml_prediction_root = (
            server_settings
            .workspace_root
            / "ml_predictions"
        ).resolve()

        articulation_prediction_path = (
            ml_prediction_root
            / component_id
            / "articulation.json"
        ).resolve()

        if (
            ml_prediction_root
            not in articulation_prediction_path.parents
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "Invalid component identifier "
                    "for ML prediction lookup."
                ),
            )

        if (
            not articulation_prediction_path
            .is_file()
        ):
            raise HTTPException(
                status_code=404,
                detail=(
                    "No persisted articulation "
                    f"prediction found for {component_id}."
                ),
            )

        try:
            return (
                ArticulationPredictionSet
                .model_validate_json(
                    articulation_prediction_path
                    .read_text(
                        encoding="utf-8",
                    )
                )
            )

        except (
            OSError,
            ValueError,
        ) as error:
            raise HTTPException(
                status_code=500,
                detail=(
                    "Persisted articulation "
                    "prediction could not be loaded: "
                    f"{error}"
                ),
            ) from error

    @api_application.post(
        "/experiments",
        response_model=(
            ExperimentCreatedResponse
        ),
        tags=["experiments"],
    )
    def create_experiment(
        request: (
            CreateAFMExperimentRequest
        ),
    ) -> ExperimentCreatedResponse:
        return (
            experiment_execution_service
            .create_experiment(
                request=request
            )
        )

    @api_application.post(
        "/experiments/{experiment_id}/run",
        response_model=(
            ExperimentRunResponse
        ),
        tags=["experiments"],
    )
    def run_experiment(
        experiment_id: str,
    ) -> ExperimentRunResponse:
        try:
            return (
                experiment_execution_service
                .run_experiment(
                    experiment_id=(
                        experiment_id
                    )
                )
            )

        except RunPersistenceError as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            ) from error

    @api_application.get(
        "/runs/{run_id}",
        response_model=(
            RunSummaryResponse
        ),
        tags=["runs"],
    )
    def read_run(
        run_id: str,
    ) -> RunSummaryResponse:
        try:
            return (
                experiment_execution_service
                .persistence_store
                .load_run_summary(
                    run_id=run_id
                )
            )

        except RunPersistenceError as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            ) from error

    @api_application.get(
        "/runs/{run_id}/dataset",
        response_model=(
            RunDatasetResponse
        ),
        tags=["runs"],
    )
    def read_run_dataset(
        run_id: str,
    ) -> RunDatasetResponse:
        try:
            return (
                experiment_execution_service
                .persistence_store
                .load_run_dataset(
                    run_id=run_id
                )
            )

        except RunPersistenceError as error:
            raise HTTPException(
                status_code=404,
                detail=str(error),
            ) from error

    return api_application


application = (
    create_labclone_api_application()
)