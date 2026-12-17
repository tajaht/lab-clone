from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import xarray as xr

from labclone.capabilities.afm import (
    AFMRasterScientificResult,
)
from labclone.integration.edu_afm_artifacts import (
    EduAfmArtifactPaths,
)
from labclone.server.experiment_contracts import (
    AFMRasterMetricsResponse,
    RunDatasetResponse,
    RunDatasetVariableResponse,
    RunSummaryResponse,
)


class RunPersistenceError(
    RuntimeError
):
    """Raised when a persisted LabClone run cannot be read or written."""


class RunPersistenceStore:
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

        self.experiments_directory = (
            self.workspace_root
            / "experiments"
        )

        self.runs_directory = (
            self.workspace_root
            / "runs"
        )

    def persist_experiment_configuration(
        self,
        *,
        experiment_id: str,
        experiment_payload: dict[
            str,
            Any,
        ],
    ) -> Path:
        experiment_directory = (
            self.experiments_directory
            / experiment_id
        )

        experiment_directory.mkdir(
            parents=True,
            exist_ok=False,
        )

        configuration_path = (
            experiment_directory
            / "config.json"
        )

        _write_json(
            configuration_path,
            experiment_payload,
        )

        return configuration_path

    def load_experiment_configuration(
        self,
        *,
        experiment_id: str,
    ) -> dict[str, Any]:
        configuration_path = (
            self.experiments_directory
            / experiment_id
            / "config.json"
        )

        if not configuration_path.is_file():
            raise RunPersistenceError(
                "Unknown experiment: "
                f"{experiment_id}"
            )

        return json.loads(
            configuration_path.read_text(
                encoding="utf-8"
            )
        )

    def persist_completed_run(
        self,
        *,
        run_id: str,
        experiment_id: str,
        component_id: str,
        capability: str,
        experiment_payload: dict[
            str,
            Any,
        ],
        scientific_result: (
            AFMRasterScientificResult
        ),
        provenance: dict[
            str,
            Any,
        ],
    ) -> RunSummaryResponse:
        run_directory = (
            self.runs_directory
            / run_id
        )

        run_directory.mkdir(
            parents=True,
            exist_ok=False,
        )

        metrics_response = (
            AFMRasterMetricsResponse(
                row_relative_height_rmse_meters=(
                    scientific_result
                    .metrics
                    .row_relative_height_rmse_meters
                ),
                row_relative_height_mae_meters=(
                    scientific_result
                    .metrics
                    .row_relative_height_mae_meters
                ),
                mean_absolute_feedback_error_newtons=(
                    scientific_result
                    .metrics
                    .mean_absolute_feedback_error_newtons
                ),
                maximum_absolute_feedback_error_newtons=(
                    scientific_result
                    .metrics
                    .maximum_absolute_feedback_error_newtons
                ),
            )
        )

        run_summary = RunSummaryResponse(
            run_id=run_id,
            experiment_id=experiment_id,
            component_id=component_id,
            capability=capability,
            metrics=metrics_response,
        )

        _write_json(
            run_directory / "config.json",
            experiment_payload,
        )

        _write_json(
            run_directory / "metrics.json",
            metrics_response.model_dump(
                mode="json"
            ),
        )

        _write_json(
            run_directory / "provenance.json",
            provenance,
        )

        _write_json(
            run_directory / "summary.json",
            run_summary.model_dump(
                mode="json"
            ),
        )

        artifact_paths = (
            EduAfmArtifactPaths
            .from_workspace_root(
                self.workspace_root
            )
        )

        shutil.copy2(
            artifact_paths
            .simulation_ready_component_path,
            run_directory
            / "component.json",
        )

        dataset_for_storage = (
            _create_netcdf_safe_dataset(
                scientific_result.dataset
            )
        )

        dataset_for_storage.to_netcdf(
            run_directory / "dataset.nc"
        )

        return run_summary

    def load_run_summary(
        self,
        *,
        run_id: str,
    ) -> RunSummaryResponse:
        summary_path = (
            self.runs_directory
            / run_id
            / "summary.json"
        )

        if not summary_path.is_file():
            raise RunPersistenceError(
                f"Unknown run: {run_id}"
            )

        return (
            RunSummaryResponse
            .model_validate_json(
                summary_path.read_text(
                    encoding="utf-8"
                )
            )
        )

    def load_run_dataset(
        self,
        *,
        run_id: str,
    ) -> RunDatasetResponse:
        dataset_path = (
            self.runs_directory
            / run_id
            / "dataset.nc"
        )

        if not dataset_path.is_file():
            raise RunPersistenceError(
                "No persisted dataset for run: "
                f"{run_id}"
            )

        dataset = xr.load_dataset(
            dataset_path
        )

        coordinates = {
            coordinate_name: (
                _create_dataset_variable_response(
                    dataset[
                        coordinate_name
                    ]
                )
            )
            for coordinate_name
            in dataset.coords
        }

        data_variables = {
            variable_name: (
                _create_dataset_variable_response(
                    dataset[
                        variable_name
                    ]
                )
            )
            for variable_name
            in dataset.data_vars
        }

        return RunDatasetResponse(
            coordinates=coordinates,
            data_variables=data_variables,
            attributes={
                attribute_name: (
                    _to_json_compatible(
                        attribute_value
                    )
                )
                for (
                    attribute_name,
                    attribute_value,
                )
                in dataset.attrs.items()
            },
        )


def _create_dataset_variable_response(
    dataset_variable,
) -> RunDatasetVariableResponse:
    return RunDatasetVariableResponse(
        dimensions=list(
            dataset_variable.dims
        ),
        values=_to_json_compatible(
            dataset_variable.values
        ),
        attributes={
            attribute_name: (
                _to_json_compatible(
                    attribute_value
                )
            )
            for (
                attribute_name,
                attribute_value,
            )
            in dataset_variable.attrs.items()
        },
    )


def _create_netcdf_safe_dataset(
    dataset: xr.Dataset,
) -> xr.Dataset:
    safe_dataset = dataset.copy(
        deep=True
    )

    safe_dataset.attrs = {
        attribute_name: (
            _to_netcdf_safe_attribute(
                attribute_value
            )
        )
        for (
            attribute_name,
            attribute_value,
        )
        in safe_dataset.attrs.items()
    }

    for variable_name in (
        safe_dataset.variables
    ):
        safe_dataset[
            variable_name
        ].attrs = {
            attribute_name: (
                _to_netcdf_safe_attribute(
                    attribute_value
                )
            )
            for (
                attribute_name,
                attribute_value,
            )
            in (
                safe_dataset[
                    variable_name
                ].attrs.items()
            )
        }

    return safe_dataset


def _to_netcdf_safe_attribute(
    value: Any,
) -> Any:
    if isinstance(
        value,
        (bool, np.bool_),
    ):
        return int(value)

    if isinstance(
        value,
        np.generic,
    ):
        return value.item()

    if isinstance(
        value,
        (
            str,
            int,
            float,
        ),
    ):
        return value

    if isinstance(
        value,
        (
            list,
            tuple,
        ),
    ):
        return [
            _to_netcdf_safe_attribute(
                item
            )
            for item in value
        ]

    return json.dumps(
        _to_json_compatible(
            value
        )
    )


def _to_json_compatible(
    value: Any,
) -> Any:
    if isinstance(
        value,
        np.ndarray,
    ):
        return value.tolist()

    if isinstance(
        value,
        np.generic,
    ):
        return value.item()

    if isinstance(
        value,
        dict,
    ):
        return {
            str(dictionary_key): (
                _to_json_compatible(
                    dictionary_value
                )
            )
            for (
                dictionary_key,
                dictionary_value,
            )
            in value.items()
        }

    if isinstance(
        value,
        (
            list,
            tuple,
        ),
    ):
        return [
            _to_json_compatible(
                item
            )
            for item in value
        ]

    return value


def _write_json(
    output_path: Path,
    payload: dict[
        str,
        Any,
    ],
) -> None:
    output_path.write_text(
        json.dumps(
            payload,
            indent=2,
        ),
        encoding="utf-8",
    )