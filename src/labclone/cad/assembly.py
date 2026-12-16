"""Serializable CAD geometry and assembly metadata."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from labclone.core.transforms import Transform, Vec3


class CADPart(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )

    id: str
    name: str

    assembly_path: list[str]

    source_transform: Transform
    normalized_transform: Transform

    bounds_min: Vec3
    bounds_max: Vec3

    visual_mesh: str


class CADManifest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    component_id: str

    source_file: str
    source_sha256: str

    units: Literal["m"] = "m"

    assembly_root: str

    parts: list[CADPart]

    def save(
        self,
        manifest_file_path: str | Path,
    ) -> Path:

        manifest_file_path = Path(
            manifest_file_path
        )

        manifest_file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        manifest_file_path.write_text(
            self.model_dump_json(indent=2),
            encoding="utf-8",
        )

        return manifest_file_path

    @classmethod
    def load(
        cls,
        manifest_file_path: str | Path,
    ) -> "CADManifest":

        return cls.model_validate_json(
            Path(manifest_file_path).read_text(
                encoding="utf-8"
            )
        )