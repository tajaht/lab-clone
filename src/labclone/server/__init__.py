import os
from dataclasses import dataclass
from pathlib import Path


LABCLONE_WORKSPACE_ENVIRONMENT_VARIABLE = (
    "LABCLONE_WORKSPACE"
)


@dataclass(frozen=True)
class LabCloneServerSettings:
    workspace_root: Path

    @classmethod
    def from_environment(
        cls,
    ) -> "LabCloneServerSettings":
        configured_workspace_root = (
            os.environ.get(
                LABCLONE_WORKSPACE_ENVIRONMENT_VARIABLE
            )
        )

        if configured_workspace_root:
            workspace_root = Path(
                configured_workspace_root
            )
        else:
            workspace_root = Path(
                "workspace"
            )

        return cls(
            workspace_root=(
                workspace_root
                .expanduser()
                .resolve()
            )
        )