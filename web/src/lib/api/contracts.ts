export interface BackendHealthResponse {
  service: "labclone-api";
  status: "healthy";
  edu_afm_artifacts_available: boolean;
}

export interface ArticulationPredictionResponse {
  parent_part: string;
  child_part: string;

  joint_type:
    | "fixed"
    | "prismatic"
    | "revolute";

  axis:
    | [number, number, number]
    | null;

  axis_coordinate_frame:
    | string
    | null;

  confidence: number;

  model_name: string;
  checkpoint: string;
}


export interface ArticulationPredictionSetResponse {
  component_id: string;

  predictions:
    ArticulationPredictionResponse[];
}

export interface AFMStepEdgeSampleConfigurationRequest {
  scan_width_meters: number;
  scan_height_meters: number;

  scan_width_pixels: number;
  scan_height_pixels: number;

  sample_elastic_modulus_pascals: number;

  step_height_meters: number;
  step_x_position_meters: number;

  sample_adhesion_energy_joules_per_square_meter: number;
  sample_poisson_ratio: number;
}

export interface AFMContactModeConfigurationRequest {
  tip_reference_z_position_meters: number;

  tip_elastic_modulus_pascals: number;
  tip_poisson_ratio: number;
  tip_radius_meters: number;

  cantilever_spring_constant_newtons_per_meter: number;
  force_setpoint_newtons: number;

  proportional_gain: number;
  integral_gain: number;
  derivative_gain: number;

  feedback_timestep_seconds: number;
  feedback_substeps_per_pixel: number;
  initial_settling_substeps: number;

  scanner_response_time_constant_seconds: number;

  minimum_scanner_z_position_meters: number;
  maximum_scanner_z_position_meters: number;
  initial_scanner_z_position_meters: number;
}

export interface CreateAFMExperimentRequest {
  component_id: "cmp_edu_afm_001";
  capability: "afm";

  sample: AFMStepEdgeSampleConfigurationRequest;
  configuration: AFMContactModeConfigurationRequest;
}

export interface ExperimentCreatedResponse {
  experiment_id: string;
  status: "configured";
}

export interface AFMRasterMetricsResponse {
  row_relative_height_rmse_meters: number;
  row_relative_height_mae_meters: number;

  mean_absolute_feedback_error_newtons: number;
  maximum_absolute_feedback_error_newtons: number;
}

export interface ExperimentRunResponse {
  experiment_id: string;
  run_id: string;
  status: "completed";
  metrics: AFMRasterMetricsResponse;
}

export interface RunSummaryResponse {
  run_id: string;
  experiment_id: string;
  status: "completed";

  component_id: string;
  capability: string;

  metrics: AFMRasterMetricsResponse;
}

export interface RunDatasetVariableResponse {
  dimensions: string[];
  values: unknown;
  attributes: Record<string, unknown>;
}

export interface RunDatasetResponse {
  coordinates: Record<
    string,
    RunDatasetVariableResponse
  >;

  data_variables: Record<
    string,
    RunDatasetVariableResponse
  >;

  attributes: Record<string, unknown>;
}