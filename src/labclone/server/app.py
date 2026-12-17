from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import (
    CORSMiddleware,
)

from labclone.integration.edu_afm_artifacts import (
    EduAfmArtifactPaths,
)
from labclone.server.contracts import (
    BackendHealthResponse,
)
from labclone.server.settings import (
    LabCloneServerSettings,
)


LABCLONE_WEB_DEVELOPMENT_ORIGINS = (
    "http://localhost:3000",
    "http://127.0.0.1:3000",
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
        if workspace_root is not None
        else LabCloneServerSettings.from_environment()
    )

    edu_afm_artifact_paths = (
        EduAfmArtifactPaths.from_workspace_root(
            server_settings.workspace_root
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
            LABCLONE_WEB_DEVELOPMENT_ORIGINS
        ),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @api_application.get(
        "/health",
        response_model=BackendHealthResponse,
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

    return api_application


application = (
    create_labclone_api_application()
)