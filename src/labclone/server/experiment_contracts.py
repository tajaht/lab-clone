from __future__ import annotations

from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class AFMStepEdgeSampleConfigurationRequest(
    BaseModel
):
    model_config = ConfigDict(
        extra="forbid"
    )

    scan_width_meters: float = Field(
        gt=0.0
    )
    scan_height_meters: float = Field(
        gt=0.0
    )

    scan_width_pixels: int = Field(
        ge=2
    )
    scan_height_pixels: int = Field(
        ge=2
    )

    sample_elastic_modulus_pascals: float = (
        Field(gt=0.0)
    )

    step_height_meters: float

    step_x_position_meters: float

    sample_adhesion_energy_joules_per_square_meter: float = (
        Field(ge=0.0)
    )

    sample_poisson_ratio: float


class AFMContactModeConfigurationRequest(
    BaseModel
):
    model_config = ConfigDict(
        extra="forbid"
    )

    tip_reference_z_position_meters: float

    tip_elastic_modulus_pascals: float = (
        Field(gt=0.0)
    )

    tip_poisson_ratio: float

    tip_radius_meters: float = Field(
        gt=0.0
    )

    cantilever_spring_constant_newtons_per_meter: float = (
        Field(gt=0.0)
    )

    force_setpoint_newtons: float = Field(
        ge=0.0
    )

    proportional_gain: float = Field(
        ge=0.0
    )

    integral_gain: float = Field(
        ge=0.0
    )

    derivative_gain: float = Field(
        ge=0.0
    )

    feedback_timestep_seconds: float = (
        Field(gt=0.0)
    )

    feedback_substeps_per_pixel: int = (
        Field(ge=1)
    )

    initial_settling_substeps: int = (
        Field(ge=0)
    )

    scanner_response_time_constant_seconds: float = (
        Field(gt=0.0)
    )

    minimum_scanner_z_position_meters: float
    maximum_scanner_z_position_meters: float
    initial_scanner_z_position_meters: float


class CreateAFMExperimentRequest(
    BaseModel
):
    model_config = ConfigDict(
        extra="forbid"
    )

    component_id: Literal[
        "cmp_edu_afm_001"
    ] = "cmp_edu_afm_001"

    capability: Literal[
        "afm"
    ] = "afm"

    sample: (
        AFMStepEdgeSampleConfigurationRequest
    )

    configuration: (
        AFMContactModeConfigurationRequest
    )


class ExperimentCreatedResponse(
    BaseModel
):
    experiment_id: str

    status: Literal[
        "configured"
    ] = "configured"


class AFMRasterMetricsResponse(
    BaseModel
):
    row_relative_height_rmse_meters: float

    row_relative_height_mae_meters: float

    mean_absolute_feedback_error_newtons: float

    maximum_absolute_feedback_error_newtons: float


class ExperimentRunResponse(
    BaseModel
):
    experiment_id: str
    run_id: str

    status: Literal[
        "completed"
    ] = "completed"

    metrics: AFMRasterMetricsResponse


class RunSummaryResponse(
    BaseModel
):
    run_id: str
    experiment_id: str

    status: Literal[
        "completed"
    ] = "completed"

    component_id: str
    capability: str

    metrics: AFMRasterMetricsResponse


class RunDatasetVariableResponse(
    BaseModel
):
    dimensions: list[str]
    values: Any
    attributes: dict[str, Any]


class RunDatasetResponse(
    BaseModel
):
    coordinates: dict[
        str,
        RunDatasetVariableResponse,
    ]

    data_variables: dict[
        str,
        RunDatasetVariableResponse,
    ]

    attributes: dict[str, Any]