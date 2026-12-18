import type {
  CreateAFMExperimentRequest,
} from "@/lib/api/contracts";


const MICROMETERS_TO_METERS = 1.0e-6;
const NANONEWTONS_TO_NEWTONS = 1.0e-9;

const TRACK_A_MAXIMUM_SCAN_SIZE_MICROMETERS =
  20.0;

const DEFAULT_FEEDBACK_SUBSTEPS_PER_PIXEL =
  25;

const DEFAULT_INITIAL_SETTLING_SUBSTEPS =
  200;


export interface AFMExperimentConfigurationInput {
  scanSizeXMicrometers: number;
  scanSizeYMicrometers: number;

  resolutionXPixelCount: number;
  resolutionYPixelCount: number;

  scanSpeedMicrometersPerSecond:
    number;

  forceSetpointNanonewtons:
    number;

  proportionalGain: number;
  integralGain: number;
  derivativeGain: number;
}


export function buildIntegratedAFMExperimentRequest(
  experimentConfiguration:
    AFMExperimentConfigurationInput,
): CreateAFMExperimentRequest {
  validateExperimentConfiguration(
    experimentConfiguration,
  );

  const scanWidthMeters =
    experimentConfiguration
      .scanSizeXMicrometers
    * MICROMETERS_TO_METERS;

  const scanHeightMeters =
    experimentConfiguration
      .scanSizeYMicrometers
    * MICROMETERS_TO_METERS;

  const scanSpeedMetersPerSecond =
    experimentConfiguration
      .scanSpeedMicrometersPerSecond
    * MICROMETERS_TO_METERS;

  const meanXPixelSpacingMeters =
    scanWidthMeters
    / (
      experimentConfiguration
        .resolutionXPixelCount
      - 1
    );

  const pixelDwellTimeSeconds =
    meanXPixelSpacingMeters
    / scanSpeedMetersPerSecond;

  const feedbackTimestepSeconds =
    pixelDwellTimeSeconds
    / DEFAULT_FEEDBACK_SUBSTEPS_PER_PIXEL;

  return {
    component_id:
      "cmp_edu_afm_001",

    capability:
      "afm",

    sample: {
      scan_width_meters:
        scanWidthMeters,

      scan_height_meters:
        scanHeightMeters,

      scan_width_pixels:
        experimentConfiguration
          .resolutionXPixelCount,

      scan_height_pixels:
        experimentConfiguration
          .resolutionYPixelCount,

      sample_elastic_modulus_pascals:
        2.0e9,

      step_height_meters:
        100.0e-12,

      step_x_position_meters:
        0.0,

      sample_adhesion_energy_joules_per_square_meter:
        0.05,

      sample_poisson_ratio:
        0.35,
    },

    configuration: {
      tip_reference_z_position_meters:
        0.0,

      tip_elastic_modulus_pascals:
        130.0e9,

      tip_poisson_ratio:
        0.28,

      tip_radius_meters:
        10.0e-9,

      cantilever_spring_constant_newtons_per_meter:
        0.5,

      force_setpoint_newtons:
        experimentConfiguration
          .forceSetpointNanonewtons
        * NANONEWTONS_TO_NEWTONS,

      proportional_gain:
        experimentConfiguration
          .proportionalGain,

      integral_gain:
        experimentConfiguration
          .integralGain,

      derivative_gain:
        experimentConfiguration
          .derivativeGain,

      feedback_timestep_seconds:
        feedbackTimestepSeconds,

      feedback_substeps_per_pixel:
        DEFAULT_FEEDBACK_SUBSTEPS_PER_PIXEL,

      initial_settling_substeps:
        DEFAULT_INITIAL_SETTLING_SUBSTEPS,

      scanner_response_time_constant_seconds:
        0.005,

      minimum_scanner_z_position_meters:
        -100.0e-9,

        maximum_scanner_z_position_meters:
        100.0e-9,

        initial_scanner_z_position_meters:
        0.0,
    },
  };
}


function validateExperimentConfiguration(
  experimentConfiguration:
    AFMExperimentConfigurationInput,
): void {
  requirePositiveFiniteValue(
    experimentConfiguration
      .scanSizeXMicrometers,
    "Scan size X",
  );

  requirePositiveFiniteValue(
    experimentConfiguration
      .scanSizeYMicrometers,
    "Scan size Y",
  );

  if (
    experimentConfiguration
      .scanSizeXMicrometers
    > TRACK_A_MAXIMUM_SCAN_SIZE_MICROMETERS
  ) {
    throw new Error(
      "Scan size X cannot exceed 20 µm "
      + "because the Track A stage range is "
      + "-10 µm to +10 µm.",
    );
  }

  if (
    experimentConfiguration
      .scanSizeYMicrometers
    > TRACK_A_MAXIMUM_SCAN_SIZE_MICROMETERS
  ) {
    throw new Error(
      "Scan size Y cannot exceed 20 µm "
      + "because the Track A stage range is "
      + "-10 µm to +10 µm.",
    );
  }

  requireRasterPixelCount(
    experimentConfiguration
      .resolutionXPixelCount,
    "Resolution X",
  );

  requireRasterPixelCount(
    experimentConfiguration
      .resolutionYPixelCount,
    "Resolution Y",
  );

  requirePositiveFiniteValue(
    experimentConfiguration
      .scanSpeedMicrometersPerSecond,
    "Scan speed",
  );

  requireNonnegativeFiniteValue(
    experimentConfiguration
      .forceSetpointNanonewtons,
    "Force setpoint",
  );

  requireNonnegativeFiniteValue(
    experimentConfiguration
      .proportionalGain,
    "Proportional gain",
  );

  requireNonnegativeFiniteValue(
    experimentConfiguration
      .integralGain,
    "Integral gain",
  );

  requireNonnegativeFiniteValue(
    experimentConfiguration
      .derivativeGain,
    "Derivative gain",
  );
}


function requireRasterPixelCount(
  pixelCount: number,
  fieldName: string,
): void {
  if (
    !Number.isInteger(
      pixelCount,
    )
    || pixelCount < 2
  ) {
    throw new Error(
      `${fieldName} must be an integer of at least 2 pixels.`,
    );
  }
}


function requirePositiveFiniteValue(
  value: number,
  fieldName: string,
): void {
  if (
    !Number.isFinite(
      value,
    )
    || value <= 0
  ) {
    throw new Error(
      `${fieldName} must be greater than zero.`,
    );
  }
}


function requireNonnegativeFiniteValue(
  value: number,
  fieldName: string,
): void {
  if (
    !Number.isFinite(
      value,
    )
    || value < 0
  ) {
    throw new Error(
      `${fieldName} cannot be negative.`,
    );
  }
}