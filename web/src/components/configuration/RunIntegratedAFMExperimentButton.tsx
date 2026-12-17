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
    isExperimentBeingCreated,
    setIsExperimentBeingCreated,
  ] = useState(false);

  const [
    experimentCreationError,
    setExperimentCreationError,
  ] = useState<string | null>(
    null,
  );

  async function handleRunExperiment() {
    setIsExperimentBeingCreated(
      true,
    );

    setExperimentCreationError(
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

      setIsExperimentBeingCreated(
        false,
      );

      router.push(
        `/run/integrated?experiment_id=${encodeURIComponent(
            experimentCreationResponse
            .experiment_id,
        )}`,
        );
    } catch (
      experimentCreationFailure
    ) {
      const errorMessage =
        experimentCreationFailure
          instanceof Error
          ? experimentCreationFailure
              .message
          : (
              "Unknown experiment "
              + "creation failure."
            );

      setExperimentCreationError(
        errorMessage,
      );

      setIsExperimentBeingCreated(
        false,
      );
    }
  }

  return (
    <div>
      <button
        type="button"
        disabled={
          isExperimentBeingCreated
        }
        aria-busy={
          isExperimentBeingCreated
        }
        onClick={() => {
          void handleRunExperiment();
        }}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-[var(--accent)] px-4 py-3 text-sm font-semibold text-white transition hover:opacity-90 disabled:cursor-wait disabled:opacity-60"
      >
        {isExperimentBeingCreated ? (
          <LoaderCircle className="h-4 w-4 animate-spin" />
        ) : (
          <FlaskConical className="h-4 w-4" />
        )}

        {isExperimentBeingCreated
          ? "Preparing experiment..."
          : "Run Experiment"}
      </button>

      {experimentCreationError ? (
        <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs leading-5 text-red-700">
          {
            experimentCreationError
          }
        </p>
      ) : null}

      <p className="mt-2 text-[10px] leading-4 text-[var(--text-tertiary)]">
        Creates and persists the configured
        AFM experiment, then opens the
        execution monitor.
      </p>
    </div>
  );
}