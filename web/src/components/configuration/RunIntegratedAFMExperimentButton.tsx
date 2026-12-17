"use client";

import {
  FlaskConical,
  LoaderCircle,
} from "lucide-react";
import {
  useRouter,
} from "next/navigation";
import {
  useState,
} from "react";

import {
  createAFMExperiment,
  runAFMExperiment,
} from "@/lib/api/labCloneApiClient";

import {
  buildIntegratedAFMExperimentRequest,
  type AFMExperimentConfigurationInput,
} from "@/lib/configuration/buildIntegratedAFMExperimentRequest";


interface RunIntegratedAFMExperimentButtonProps {
  experimentConfiguration:
    AFMExperimentConfigurationInput;
}


export function RunIntegratedAFMExperimentButton({
  experimentConfiguration,
}: RunIntegratedAFMExperimentButtonProps) {
  const router =
    useRouter();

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
    setIsExperimentRunning(
      true,
    );

    setExperimentExecutionError(
      null,
    );

    try {
      const experimentRequest =
        buildIntegratedAFMExperimentRequest(
          experimentConfiguration,
        );

      const experimentCreationResponse =
        await createAFMExperiment(
          experimentRequest,
        );

      const experimentRunResponse =
        await runAFMExperiment(
            experimentCreationResponse
            .experiment_id,
        );

        setIsExperimentRunning(
        false,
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
          ? experimentExecutionFailure
              .message
          : (
              "Unknown experiment "
              + "execution failure."
            );

      setExperimentExecutionError(
        errorMessage,
      );

      setIsExperimentRunning(
        false,
      );
    }
  }

  return (
    <div>
      <button
        type="button"
        disabled={
          isExperimentRunning
        }
        aria-busy={
          isExperimentRunning
        }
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
          {
            experimentExecutionError
          }
        </p>
      ) : null}

      <p className="mt-2 text-[10px] leading-4 text-[var(--text-tertiary)]">
        Uses the AFM parameters shown
        above to execute Track C
        scientific physics and replay the
        resulting trajectory through the
        Track A EDU-AFM mechanism.
      </p>
    </div>
  );
}