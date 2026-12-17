"use client";

import {
  Check,
  CircuitBoard,
  LoaderCircle,
  TriangleAlert,
} from "lucide-react";
import Link from "next/link";
import {
  useEffect,
  useRef,
  useState,
} from "react";
import {
  useRouter,
} from "next/navigation";

import { BackendConnectionStatusBadge } from "@/components/status/BackendConnectionStatusBadge";
import { EngineeringWorkspaceViewport } from "@/components/workspace/EngineeringWorkspaceViewport";
import {
  runAFMExperiment,
} from "@/lib/api/labCloneApiClient";


interface IntegratedAFMExperimentRunPageProps {
  experimentIdentifier: string;
}


export function IntegratedAFMExperimentRunPage({
  experimentIdentifier,
}: IntegratedAFMExperimentRunPageProps) {
  const router =
    useRouter();

  const hasStartedExperimentExecution =
    useRef(false);

  const [
    experimentExecutionError,
    setExperimentExecutionError,
  ] = useState<string | null>(
    null,
  );

  useEffect(() => {
    if (
      hasStartedExperimentExecution
        .current
    ) {
      return;
    }

    hasStartedExperimentExecution
      .current = true;

    async function executeIntegratedAFMExperiment() {
      try {
        const experimentRunResponse =
          await runAFMExperiment(
            experimentIdentifier,
          );

        router.replace(
          `/results?run_id=${encodeURIComponent(
            experimentRunResponse
              .run_id,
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
                "Unknown integrated AFM "
                + "execution failure."
              );

        setExperimentExecutionError(
          errorMessage,
        );
      }
    }

    void executeIntegratedAFMExperiment();
  }, [
    experimentIdentifier,
    router,
  ]);

  const hasExecutionFailed =
    experimentExecutionError !== null;

  return (
    <main className="min-h-screen bg-[#edf3f1] text-[var(--text-primary)]">
      <header className="border-b border-[#343640] bg-[#20222b] text-white">
        <div className="mx-auto flex max-w-[1700px] items-center justify-between gap-5 px-6 py-4">
          <div className="flex items-center gap-4">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/5 text-[#32c7a5]">
              <CircuitBoard className="h-5 w-5" />
            </div>

            <div>
              <p className="text-sm font-semibold tracking-[0.14em]">
                LABCLONE
              </p>

              <p className="text-xs text-white/55">
                Integrated AFM Execution
              </p>
            </div>

            <div className="hidden h-7 w-px bg-white/15 sm:block" />

            <div className="hidden sm:block">
              <p className="text-[10px] uppercase tracking-[0.14em] text-white/45">
                Experiment
              </p>

              <p className="mt-0.5 text-sm font-medium">
                {
                  experimentIdentifier
                }
              </p>
            </div>
          </div>

          <BackendConnectionStatusBadge
            darkSurface
          />
        </div>
      </header>

      <section className="mx-auto max-w-[1500px] px-6 py-6">
        {hasExecutionFailed ? (
          <div className="mb-5 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-xs leading-5 text-red-800">
            <TriangleAlert className="mt-0.5 h-4 w-4 shrink-0" />

            <div>
              <p className="font-semibold">
                Experiment execution failed
              </p>

              <p className="mt-1">
                {
                  experimentExecutionError
                }
              </p>
            </div>
          </div>
        ) : (
          <div className="mb-5 flex items-start gap-3 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs leading-5 text-emerald-900">
            <LoaderCircle className="mt-0.5 h-4 w-4 shrink-0 animate-spin" />

            <p>
              LabClone is executing the
              configured AFM experiment through
              the Track C scientific model and
              Track A EDU-AFM apparatus runtime.
            </p>
          </div>
        )}

        <div className="grid grid-cols-[minmax(0,1.35fr)_380px] gap-6">
          <section className="overflow-hidden rounded-2xl border border-[var(--panel-border)] bg-white shadow-sm">
            <div className="flex items-center justify-between border-b border-[var(--panel-border)] px-5 py-4">
              <div>
                <h1 className="text-sm font-semibold">
                  EDU-AFM Execution View
                </h1>

                <p className="mt-1 text-xs text-[var(--text-secondary)]">
                  Frontend hardware visualization
                  accompanying real backend
                  experiment execution.
                </p>
              </div>

              <span className="rounded-full bg-[var(--accent-soft)] px-3 py-1.5 text-xs font-medium text-[var(--accent-strong)]">
                cmp_edu_afm_001
              </span>
            </div>

            <div className="h-[600px]">
              <EngineeringWorkspaceViewport
                selectedComponentIdentifier="stage-x"
              />
            </div>
          </section>

          <aside className="space-y-6">
            <section className="rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
              <h2 className="text-sm font-semibold">
                Execution Status
              </h2>

              <p className="mt-1 text-xs leading-5 text-[var(--text-secondary)]">
                Current API execution is
                synchronous, so LabClone reports
                coarse execution stages rather
                than fabricated per-pixel live
                progress.
              </p>

              <div className="mt-6 space-y-5">
                <ExecutionStageRow
                  stageName="Experiment configuration"
                  stageDescription="Serialized and persisted before execution."
                  stageStatus="complete"
                />

                <ExecutionStageRow
                  stageName="Integrated AFM execution"
                  stageDescription="Track C scientific scan and Track A apparatus replay."
                  stageStatus={
                    hasExecutionFailed
                      ? "failed"
                      : "active"
                  }
                />

                <ExecutionStageRow
                  stageName="Run persistence"
                  stageDescription="Scientific dataset, metrics, component snapshot, and provenance."
                  stageStatus={
                    hasExecutionFailed
                      ? "pending"
                      : "pending"
                  }
                />

                <ExecutionStageRow
                  stageName="Scientific results"
                  stageDescription="Results open automatically after successful persistence."
                  stageStatus="pending"
                />
              </div>
            </section>

            <section className="rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
              <h2 className="text-sm font-semibold">
                Execution Contract
              </h2>

              <div className="mt-5 space-y-4 text-xs">
                <RunInformationValue
                  valueName="Experiment"
                  value={
                    experimentIdentifier
                  }
                />

                <RunInformationValue
                  valueName="Component"
                  value="cmp_edu_afm_001"
                />

                <RunInformationValue
                  valueName="Capability"
                  value="AFM contact mode"
                />

                <RunInformationValue
                  valueName="Scientific model"
                  value="Track C AFMCapability"
                />

                <RunInformationValue
                  valueName="Mechanical runtime"
                  value="Track A MuJoCo kinematic runtime"
                />

                <RunInformationValue
                  valueName="Coupling"
                  value="Same-trajectory apparatus replay"
                />
              </div>
            </section>

            {hasExecutionFailed ? (
              <Link
                href="/configure"
                className="flex w-full items-center justify-center rounded-xl border border-[var(--panel-border)] bg-white px-4 py-3 text-sm font-semibold text-[var(--accent-strong)] shadow-sm transition hover:bg-[var(--accent-soft)]"
              >
                Return to Configuration
              </Link>
            ) : null}
          </aside>
        </div>
      </section>
    </main>
  );
}


type ExecutionStageStatus =
  | "complete"
  | "active"
  | "pending"
  | "failed";


function ExecutionStageRow({
  stageName,
  stageDescription,
  stageStatus,
}: {
  stageName: string;
  stageDescription: string;
  stageStatus:
    ExecutionStageStatus;
}) {
  return (
    <div className="flex items-start gap-3">
      <ExecutionStageIndicator
        stageStatus={
          stageStatus
        }
      />

      <div>
        <p className="text-xs font-semibold">
          {stageName}
        </p>

        <p className="mt-1 text-[10px] leading-4 text-[var(--text-tertiary)]">
          {stageDescription}
        </p>
      </div>
    </div>
  );
}


function ExecutionStageIndicator({
  stageStatus,
}: {
  stageStatus:
    ExecutionStageStatus;
}) {
  if (
    stageStatus === "complete"
  ) {
    return (
      <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-[var(--accent)] text-white">
        <Check className="h-3 w-3" />
      </span>
    );
  }

  if (
    stageStatus === "active"
  ) {
    return (
      <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-[var(--accent-soft)] text-[var(--accent-strong)]">
        <LoaderCircle className="h-3 w-3 animate-spin" />
      </span>
    );
  }

  if (
    stageStatus === "failed"
  ) {
    return (
      <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-red-100 text-red-700">
        <TriangleAlert className="h-3 w-3" />
      </span>
    );
  }

  return (
    <span className="h-5 w-5 shrink-0 rounded-full border border-[var(--panel-border)] bg-[#f4f7f6]" />
  );
}


function RunInformationValue({
  valueName,
  value,
}: {
  valueName: string;
  value: string;
}) {
  return (
    <div>
      <p className="text-[9px] font-semibold uppercase tracking-[0.13em] text-[var(--text-tertiary)]">
        {valueName}
      </p>

      <p className="mt-1 font-medium">
        {value}
      </p>
    </div>
  );
}