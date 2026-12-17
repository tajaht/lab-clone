import Link from "next/link";
import {
  Activity,
  ArrowLeft,
  CircuitBoard,
  Gauge,
  ScanLine,
} from "lucide-react";

import { ExperimentRunningViewport } from "@/components/run/ExperimentRunningViewport";
import { ConnectionStatusBadge } from "@/components/status/ConnectionStatusBadge";

const experimentRunProgressPercent = 47;

const partialHeightMapFixtureValues = Array.from(
  {
    length: 144,
  },
  (_, heightMapCellIndex) => {
    const heightMapRowIndex =
      Math.floor(
        heightMapCellIndex / 12,
      );

    const heightMapColumnIndex =
      heightMapCellIndex % 12;

    return (
      Math.sin(
        heightMapColumnIndex * 0.55,
      ) +
      Math.cos(
        heightMapRowIndex * 0.48,
      ) +
      2
    ) / 4;
  },
);

export function ExperimentRunningPage() {
  return (
    <main className="min-h-screen bg-[#eaf0ee] text-[var(--text-primary)]">
      <header className="border-b border-[#333640] bg-[#20222b] text-white">
        <div className="mx-auto flex max-w-[1700px] items-center justify-between gap-5 px-6 py-4">
          <div className="flex items-center gap-5">
            <Link
              href="/configure"
              aria-label="Return to experiment configuration"
              title="Return to experiment configuration"
              className="flex h-9 w-9 items-center justify-center rounded-full border border-white/15 text-white/70 transition hover:bg-white/10 hover:text-white"
            >
              <ArrowLeft className="h-4 w-4" />
            </Link>

            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-white/5 text-[#32c7a5]">
                <CircuitBoard className="h-5 w-5" />
              </div>

              <div>
                <p className="text-sm font-semibold tracking-[0.14em]">
                  LABCLONE
                </p>

                <p className="text-xs text-white/55">
                  AFM Experiment
                </p>
              </div>
            </div>

            <div className="hidden h-7 w-px bg-white/15 sm:block" />

            <div className="hidden sm:block">
              <p className="text-[10px] uppercase tracking-[0.14em] text-white/45">
                Run
              </p>

              <p className="mt-0.5 text-sm font-medium">
                run_0007
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden items-center gap-2 lg:flex">
              <ConnectionStatusBadge
                connectionLabel="Backend"
                connectionStatus="not-connected"
                darkSurface
              />
            </div>

            <div className="flex items-center gap-2 rounded-full border border-[#32c7a5]/30 bg-[#32c7a5]/10 px-3 py-1.5 text-xs text-[#5de0c0]">
              <span className="h-2 w-2 rounded-full bg-[#32c7a5]" />

              Presentation Running{" "}
              {experimentRunProgressPercent}%
            </div>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-[1700px] px-6 py-6">
        <div className="mb-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-5 text-amber-900">
          This page is a frontend presentation
          fixture. Motion, progress, and measurement
          values are not currently produced by the
          LabClone backend or AFM capability.
        </div>

        <div className="overflow-x-auto rounded-2xl border border-[var(--panel-border)] bg-white shadow-sm">
          <div
            className="grid min-h-[720px] min-w-[1280px]"
            style={{
              gridTemplateColumns:
                "290px minmax(0, 1fr) 390px",
            }}
          >
            <ExperimentSummaryPanel />

            <section className="flex min-w-0 flex-col border-x border-[var(--panel-border)]">
              <div className="flex items-center justify-between gap-4 border-b border-[var(--panel-border)] bg-white px-5 py-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
                    3D AFM View
                  </p>

                  <p className="mt-1 text-xs text-[var(--text-tertiary)]">
                    Stage motion and tip/sample
                    relationship
                  </p>
                </div>

                <span className="rounded-full bg-[var(--accent-soft)] px-3 py-1.5 text-xs font-medium text-[var(--accent-strong)]">
                  Raster Scan
                </span>
              </div>

              <div className="min-h-0 flex-1">
                <ExperimentRunningViewport />
              </div>
            </section>

            <LiveMeasurementPanel />
          </div>

          <ExperimentProgressBar />
        </div>
      </section>
    </main>
  );
}

function ExperimentSummaryPanel() {
  return (
    <aside className="bg-[#f8faf9]">
      <div className="border-b border-[var(--panel-border)] px-5 py-4">
        <div className="flex items-center gap-2">
          <ScanLine className="h-4 w-4 text-[var(--accent-strong)]" />

          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
            Experiment
          </p>
        </div>

        <p className="mt-2 text-xs leading-5 text-[var(--text-tertiary)]">
          Current AFM execution parameters
        </p>
      </div>

      <div className="space-y-7 p-5">
        <ExperimentParameterGroup
          parameterGroupName="Scan"
        >
          <ExperimentParameter
            parameterName="Area"
            parameterValue="5 × 5 µm"
          />

          <ExperimentParameter
            parameterName="Resolution"
            parameterValue="128 × 128"
          />

          <ExperimentParameter
            parameterName="Scan speed"
            parameterValue="20 µm/s"
          />
        </ExperimentParameterGroup>

        <ExperimentParameterGroup
          parameterGroupName="Force Control"
        >
          <ExperimentParameter
            parameterName="Setpoint"
            parameterValue="5 nN"
          />
        </ExperimentParameterGroup>

        <ExperimentParameterGroup
          parameterGroupName="PID"
        >
          <ExperimentParameter
            parameterName="P"
            parameterValue="0.80"
          />

          <ExperimentParameter
            parameterName="I"
            parameterValue="0.15"
          />

          <ExperimentParameter
            parameterName="D"
            parameterValue="0.02"
          />
        </ExperimentParameterGroup>

        <div className="rounded-xl border border-[var(--panel-border)] bg-white p-4">
          <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
            Execution source
          </p>

          <p className="mt-2 text-sm font-medium">
            Frontend presentation fixture
          </p>

          <p className="mt-2 text-xs leading-5 text-[var(--text-secondary)]">
            Backend orchestration has not yet
            replaced this monitoring preview.
          </p>
        </div>
      </div>
    </aside>
  );
}

function ExperimentParameterGroup({
  parameterGroupName,
  children,
}: {
  parameterGroupName: string;
  children: React.ReactNode;
}) {
  return (
    <section>
      <h2 className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
        {parameterGroupName}
      </h2>

      <div className="mt-3 space-y-3">
        {children}
      </div>
    </section>
  );
}

function ExperimentParameter({
  parameterName,
  parameterValue,
}: {
  parameterName: string;
  parameterValue: string;
}) {
  return (
    <div className="flex items-center justify-between gap-4 text-sm">
      <span className="text-[var(--text-secondary)]">
        {parameterName}
      </span>

      <span className="font-medium">
        {parameterValue}
      </span>
    </div>
  );
}

function LiveMeasurementPanel() {
  return (
    <aside className="bg-white">
      <div className="border-b border-[var(--panel-border)] px-5 py-4">
        <div className="flex items-center gap-2">
          <Activity className="h-4 w-4 text-[var(--accent-strong)]" />

          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
            Live Measurement
          </p>
        </div>

        <p className="mt-2 text-xs leading-5 text-[var(--text-tertiary)]">
          Presentation-only partial AFM channels
        </p>
      </div>

      <div className="space-y-5 p-5">
        <section>
          <div className="mb-3 flex items-center justify-between">
            <div>
              <p className="text-xs font-medium">
                Partial Height Image
              </p>

              <p className="mt-1 text-[10px] text-[var(--text-tertiary)]">
                Presentation fixture
              </p>
            </div>

            <span className="text-xs font-medium text-[var(--accent-strong)]">
              {experimentRunProgressPercent}%
            </span>
          </div>

          <PartialHeightMapFixture />
        </section>

        <div className="grid grid-cols-2 gap-3">
          <LiveMeasurementMetric
            measurementName="Force"
            measurementValue="4.9"
            measurementUnit="nN"
          />

          <LiveMeasurementMetric
            measurementName="Deflection"
            measurementValue="82"
            measurementUnit="nm"
          />

          <LiveMeasurementMetric
            measurementName="Feedback Error"
            measurementValue="0.31"
            measurementUnit="nN"
          />

          <LiveMeasurementMetric
            measurementName="Scan Line"
            measurementValue="60"
            measurementUnit="/ 128"
          />
        </div>

        <div className="rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] p-4">
          <div className="flex items-center gap-2">
            <Gauge className="h-4 w-4 text-[var(--accent-strong)]" />

            <span className="text-xs font-semibold">
              Run progress
            </span>
          </div>

          <div className="mt-4 h-2 overflow-hidden rounded-full bg-[#dfe7e4]">
            <div
              className="h-full rounded-full bg-[var(--accent)]"
              style={{
                width: `${experimentRunProgressPercent}%`,
              }}
            />
          </div>

          <div className="mt-2 flex justify-between text-[10px] text-[var(--text-tertiary)]">
            <span>
              60 / 128 scan lines
            </span>

            <span>
              {experimentRunProgressPercent}%
            </span>
          </div>
        </div>
      </div>
    </aside>
  );
}

function PartialHeightMapFixture() {
  const completedHeightMapCellCount =
    Math.floor(
      partialHeightMapFixtureValues.length *
        (experimentRunProgressPercent / 100),
    );

  return (
    <div className="overflow-hidden rounded-xl border border-[var(--panel-border)] bg-[#eef3f1] p-3">
      <div className="grid aspect-square grid-cols-12 gap-[1px] overflow-hidden rounded-lg bg-white">
        {partialHeightMapFixtureValues.map(
          (
            normalizedHeightValue,
            heightMapCellIndex,
          ) => {
            const hasHeightMapCellBeenScanned =
              heightMapCellIndex <
              completedHeightMapCellCount;

            const cellLightnessPercent =
              88 -
              normalizedHeightValue * 46;

            return (
              <div
                key={heightMapCellIndex}
                className={
                  hasHeightMapCellBeenScanned
                    ? ""
                    : "bg-[#edf2f0]"
                }
                style={
                  hasHeightMapCellBeenScanned
                    ? {
                        backgroundColor: `hsl(165 55% ${cellLightnessPercent}%)`,
                      }
                    : undefined
                }
              />
            );
          },
        )}
      </div>
    </div>
  );
}

function LiveMeasurementMetric({
  measurementName,
  measurementValue,
  measurementUnit,
}: {
  measurementName: string;
  measurementValue: string;
  measurementUnit: string;
}) {
  return (
    <div className="rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] p-4">
      <p className="text-[10px] font-semibold uppercase tracking-[0.12em] text-[var(--text-tertiary)]">
        {measurementName}
      </p>

      <div className="mt-3 flex items-baseline gap-1">
        <span className="text-2xl font-semibold tracking-[-0.03em]">
          {measurementValue}
        </span>

        <span className="text-xs text-[var(--text-secondary)]">
          {measurementUnit}
        </span>
      </div>
    </div>
  );
}

function ExperimentProgressBar() {
  return (
    <div className="border-t border-[var(--panel-border)] bg-[#f8faf9] px-5 py-4">
      <div className="flex items-center gap-5">
        <span className="text-xs font-semibold text-[var(--accent-strong)]">
          Presentation Running
        </span>

        <div className="h-2 flex-1 overflow-hidden rounded-full bg-[#dce5e2]">
          <div
            className="h-full rounded-full bg-[var(--accent)]"
            style={{
              width: `${experimentRunProgressPercent}%`,
            }}
          />
        </div>

        <span className="text-xs font-semibold">
          {experimentRunProgressPercent}%
        </span>

        <Link
          href="/results"
          className="rounded-full border border-[var(--accent)] bg-white px-4 py-2 text-xs font-semibold text-[var(--accent-strong)] transition hover:bg-[var(--accent-soft)]"
        >
          Preview Results →
        </Link>
      </div>
    </div>
  );
}