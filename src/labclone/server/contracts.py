from typing import Literal

from pydantic import BaseModel, ConfigDict


class BackendHealthResponse(BaseModel):
    model_config = ConfigDict(
        extra="forbid"
    )

    service: Literal[
        "labclone-api"
    ] = "labclone-api"

    status: Literal[
        "healthy"
    ] = "healthy"

    edu_afm_artifacts_available: bool