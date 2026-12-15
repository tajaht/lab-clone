from pydantic import BaseModel, Field, ConfigDict


class Provenance(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    source_file: str | None = None
    source_sha256: str | None = None
    git_commit: str | None = None

    metadata: dict = Field(
        default_factory=dict
    )