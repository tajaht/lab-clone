from __future__ import annotations

import subprocess
from datetime import (
    datetime,
    timezone,
)
from pathlib import Path
from uuid import uuid4

from labclone.capabilities.afm import (
    AFMCapability,
    AFMContactModeConfiguration,
    create_step_edge_afm_sample_state,
)
from labclone.integration.afm_experiment_orchestrator import (
    AFMExperimentOrchestrator,
)
from labclone.integration.track_a_afm_runtime import (
    TrackAAFMRuntimeBinding,
)
from labclone.server.experiment_contracts import (
    CreateAFMExperimentRequest,
    ExperimentCreatedResponse,
    ExperimentRunResponse,
)
from labclone.server.run_persistence import (
    RunPersistenceStore,
)


class AFMExperimentExecutionService:
    def __init__(
        self,
        *,
        workspace_root: Path,
    ) -> None:
        self.workspace_root = (
            workspace_root
            .expanduser()
            .resolve()
        )

        self.persistence_store = (
            RunPersistenceStore(
                workspace_root=(
                    self.workspace_root
                )
            )
        )

    def create_experiment(
        self,
        *,
        request: (
            CreateAFMExperimentRequest
        ),
    ) -> ExperimentCreatedResponse:
        experiment_id = (
            "experiment_"
            f"{uuid4().hex[:12]}"
        )

        experiment_payload = {
            "experiment_id": (
                experiment_id
            ),
            "status": "configured",
            "request": request.model_dump(
                mode="json"
            ),
        }

        self.persistence_store.persist_experiment_configuration(
            experiment_id=(
                experiment_id
            ),
            experiment_payload=(
                experiment_payload
            ),
        )

        return ExperimentCreatedResponse(
            experiment_id=experiment_id
        )

    def run_experiment(
        self,
        *,
        experiment_id: str,
    ) -> ExperimentRunResponse:
        experiment_payload = (
            self.persistence_store
            .load_experiment_configuration(
                experiment_id=(
                    experiment_id
                )
            )
        )

        request = (
            CreateAFMExperimentRequest
            .model_validate(
                experiment_payload[
                    "request"
                ]
            )
        )

        afm_sample_state = (
            create_step_edge_afm_sample_state(
                scan_width_meters=(
                    request
                    .sample
                    .scan_width_meters
                ),
                scan_height_meters=(
                    request
                    .sample
                    .scan_height_meters
                ),
                scan_width_pixels=(
                    request
                    .sample
                    .scan_width_pixels
                ),
                scan_height_pixels=(
                    request
                    .sample
                    .scan_height_pixels
                ),
                sample_elastic_modulus_pascals=(
                    request
                    .sample
                    .sample_elastic_modulus_pascals
                ),
                step_height_meters=(
                    request
                    .sample
                    .step_height_meters
                ),
                step_x_position_meters=(
                    request
                    .sample
                    .step_x_position_meters
                ),
                sample_adhesion_energy_joules_per_square_meter=(
                    request
                    .sample
                    .sample_adhesion_energy_joules_per_square_meter
                ),
                sample_poisson_ratio=(
                    request
                    .sample
                    .sample_poisson_ratio
                ),
            )
        )

        configuration = (
            AFMContactModeConfiguration(
                **(
                    request
                    .configuration
                    .model_dump()
                )
            )
        )

        runtime_binding = (
            TrackAAFMRuntimeBinding
            .create_from_workspace(
                workspace_root=(
                    self.workspace_root
                )
            )
        )

        orchestrator = (
            AFMExperimentOrchestrator(
                afm_capability=(
                    AFMCapability()
                ),
                stage_runtime_binding=(
                    runtime_binding
                ),
            )
        )

        scientific_result = (
            orchestrator
            .run_contact_mode_raster(
                afm_sample_state=(
                    afm_sample_state
                ),
                configuration=(
                    configuration
                ),
            )
        )

        run_id = (
            "run_"
            f"{uuid4().hex[:12]}"
        )

        provenance = (
            _build_run_provenance(
                component_id=(
                    request.component_id
                )
            )
        )

        run_summary = (
            self.persistence_store
            .persist_completed_run(
                run_id=run_id,
                experiment_id=(
                    experiment_id
                ),
                component_id=(
                    request.component_id
                ),
                capability=(
                    request.capability
                ),
                experiment_payload=(
                    experiment_payload
                ),
                scientific_result=(
                    scientific_result
                ),
                provenance=provenance,
            )
        )

        return ExperimentRunResponse(
            experiment_id=(
                experiment_id
            ),
            run_id=run_id,
            metrics=(
                run_summary.metrics
            ),
        )


def _build_run_provenance(
    *,
    component_id: str,
) -> dict[str, object]:
    return {
        "component_id": component_id,

        "mechanical_component_artifact": (
            "component_simulation_ready.json"
        ),

        "sample_support_body_identifier": (
            "part_0036"
        ),

        "afm_capability": (
            "AFMCapability"
        ),

        "afm_contact_model": (
            "Hertz repulsive contact"
        ),

        "apparatus_coupling_mode": (
            "post_run_same_trajectory_replay"
        ),

        "application_git_commit": (
            _get_repository_git_commit()
        ),

        "execution_timestamp_utc": (
            datetime.now(
                timezone.utc
            ).isoformat()
        ),
    }


def _get_repository_git_commit(
) -> str:
    repository_root = (
        Path(__file__)
        .resolve()
        .parents[3]
    )

    try:
        completed_process = (
            subprocess.run(
                [
                    "git",
                    "rev-parse",
                    "HEAD",
                ],
                cwd=repository_root,
                check=True,
                capture_output=True,
                text=True,
            )
        )

    except (
        OSError,
        subprocess.CalledProcessError,
    ):
        return "unavailable"

    return (
        completed_process
        .stdout
        .strip()
    )