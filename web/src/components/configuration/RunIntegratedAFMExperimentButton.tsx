"use client";

import {
  FlaskConical,
  LoaderCircle,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";

import {
  createAFMExperiment,
  runAFMExperiment,
} from "@/lib/api/labCloneApiClient";
import type {
  CreateAFMExperimentRequest,
} from "@/lib/api/contracts";


const integratedDemoExperimentRequest:
  CreateAFMExperimentRequest = {
    component_id: "cmp_edu_afm_001",
    capability: "afm",

    sample: {
      scan_width_meters: 8.0e-6,
      scan_height_meters: 4.0e-6,

      scan_width_pixels: 17,
      scan_height_pixels: 5,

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
        1.0e-9,

      proportional_gain:
        0.1,

      integral_gain:
        5.0,

      derivative_gain:
        0.0,

      feedback_timestep_seconds:
        0.001,

      feedback_substeps_per_pixel:
        10,

      initial_settling_substeps:
        200,

      scanner_response_time_constant_seconds:
        0.005,

      minimum_scanner_z_position_meters:
        0.0,

      maximum_scanner_z_position_meters:
        2.0e-9,

      initial_scanner_z_position_meters:
        0.0,
    },
  };


export function RunIntegratedAFMExperimentButton() {
  const router = useRouter();

  const [
    isExperimentRunning,
    setIsExperimentRunning,
  ] = useState(false);

  const [
    experimentExecutionError,
    setExperimentExecutionError,
  ] = useState<string | null>(
    null,
  );

  async function handleRunExperiment() {
    setIsExperimentRunning(true);
    setExperimentExecutionError(null);

    try {
      const experimentCreatedResponse =
        await createAFMExperiment(
          integratedDemoExperimentRequest,
        );

      const experimentRunResponse =
        await runAFMExperiment(
          experimentCreatedResponse
            .experiment_id,
        );

      router.push(
        `/results?run_id=${encodeURIComponent(
          experimentRunResponse.run_id,
        )}`,
      );
    } catch (
      experimentExecutionFailure
    ) {
      const errorMessage =
        experimentExecutionFailure
          instanceof Error
          ? experimentExecutionFailure.message
          : (
              "Unknown experiment "
              + "execution failure."
            );

      setExperimentExecutionError(
        errorMessage,
      );

      setIsExperimentRunning(false);
    }
  }

  return (
    <div>
      <button
        type="button"
        disabled={isExperimentRunning}
        onClick={() => {
          void handleRunExperiment();
        }}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-[var(--accent)] px-4 py-3 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-wait disabled:opacity-60"
      >
        {isExperimentRunning ? (
          <LoaderCircle className="h-4 w-4 animate-spin" />
        ) : (
          <FlaskConical className="h-4 w-4" />
        )}

        {isExperimentRunning
          ? "Running integrated AFM experiment..."
          : "Run Experiment"}
      </button>

      {experimentExecutionError ? (
        <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs leading-5 text-red-700">
          {experimentExecutionError}
        </p>
      ) : null}

      <p className="mt-2 text-[10px] leading-4 text-[var(--text-tertiary)]">
        Executes Track C AFM physics and
        replays the resulting XYZ trajectory
        through the real Track A EDU-AFM
        mechanism.
      </p>
    </div>
  );
}