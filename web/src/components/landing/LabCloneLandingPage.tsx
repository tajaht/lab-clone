import type { ComponentType } from "react";

import {
  Box,
  BrainCircuit,
  CircuitBoard,
  Database,
  FlaskConical,
  ScanLine,
  Waypoints,
} from "lucide-react";

import { ConnectionStatusBadge } from "@/components/status/ConnectionStatusBadge";

interface PlatformPipelineStage {
  stageNumber: string;
  stageName: string;
  stageDescription: string;
  stageIcon: ComponentType<{
    className?: string;
  }>;
}

const platformPipelineStages: PlatformPipelineStage[] = [
  {
    stageNumber: "01",
    stageName: "Scientific CAD",
    stageDescription:
      "Import scientific hardware geometry and preserve its assembly structure.",
    stageIcon: Box,
  },
  {
    stageNumber: "02",
    stageName: "Mechanical Interpretation",
    stageDescription:
      "Infer and review articulation, motion axes, and mechanical relationships.",
    stageIcon: BrainCircuit,
  },
  {
    stageNumber: "03",
    stageName: "ScientificComponent",
    stageDescription:
      "Represent accepted hardware as LabClone's canonical scientific component.",
    stageIcon: CircuitBoard,
  },
  {
    stageNumber: "04",
    stageName: "Simulation",
    stageDescription:
      "Compile mechanical structure into an executable simulation environment.",
    stageIcon: Waypoints,
  },
  {
    stageNumber: "05",
    stageName: "Scientific Capability",
    stageDescription:
      "Attach domain-specific physics and scientific measurement behavior.",
    stageIcon: FlaskConical,
  },
  {
    stageNumber: "06",
    stageName: "Virtual Experiment",
    stageDescription:
      "Configure and execute a scientific experiment using the virtual instrument.",
    stageIcon: ScanLine,
  },
  {
    stageNumber: "07",
    stageName: "Scientific Data",
    stageDescription:
      "Retain numerical measurements, metadata, provenance, and validation metrics.",
    stageIcon: Database,
  },
];

export function LabCloneLandingPage() {
  return (
    <main className="min-h-screen bg-[var(--application-background)] text-[var(--text-primary)]">
      <section className="labclone-hero-grid bg-[var(--hero-background)] text-[var(--hero-text)]">
        <header className="mx-auto flex max-w-[1500px] items-center justify-between gap-6 px-6 py-5 lg:px-10">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-white/10 bg-white/5">
              <CircuitBoard className="h-5 w-5 text-[var(--accent)]" />
            </div>

            <div>
              <p className="text-sm font-semibold tracking-[0.18em]">
                LABCLONE
              </p>

              <p className="text-xs text-[var(--hero-muted)]">
                Scientific digital twin platform
              </p>
            </div>
          </div>

          <div className="hidden items-center gap-2 md:flex">
            <ConnectionStatusBadge
              connectionLabel="Jetson"
              connectionStatus="not-connected"
              darkSurface
            />

            <ConnectionStatusBadge
              connectionLabel="Backend"
              connectionStatus="not-connected"
              darkSurface
            />
          </div>
        </header>

        <div className="mx-auto grid max-w-[1500px] gap-12 px-6 pb-20 pt-14 lg:grid-cols-[0.9fr_1.1fr] lg:items-center lg:px-10 lg:pb-28 lg:pt-20">
          <div className="max-w-2xl">
            <p className="mb-5 text-xs font-semibold uppercase tracking-[0.24em] text-[var(--accent)]">
              Executable virtual laboratories
            </p>

            <h1 className="max-w-xl text-4xl font-semibold leading-[1.04] tracking-[-0.035em] sm:text-5xl lg:text-6xl">
              Turn scientific hardware into executable virtual laboratory components.
            </h1>

            <p className="mt-7 max-w-xl text-base leading-7 text-[var(--hero-muted)] sm:text-lg">
              LabClone connects scientific CAD, mechanical interpretation,
              simulation, domain-specific physics, experiment execution,
              and structured scientific measurements in one workflow.
            </p>

            <div className="mt-8 flex flex-wrap gap-3">
              <button
                type="button"
                disabled
                title="Engineering Workspace will be enabled in a later milestone."
                className="rounded-full bg-[var(--accent)] px-5 py-2.5 text-sm font-semibold text-[#07130f] opacity-80"
              >
                Open Workspace
              </button>

              <button
                type="button"
                disabled
                title="Hardware Import will be enabled in the next frontend milestone."
                className="rounded-full border border-white/15 bg-white/5 px-5 py-2.5 text-sm font-medium text-white opacity-70"
              >
                Import Hardware
              </button>
            </div>

            <p className="mt-4 text-xs leading-5 text-[var(--hero-muted)]">
              Navigation actions are intentionally disabled until their
              corresponding LabClone workflows are implemented.
            </p>
          </div>

          <LandingWorkspacePreview />
        </div>
      </section>

      <section
        id="platform-pipeline"
        className="border-t border-[var(--panel-border)] bg-[var(--application-background)]"
      >
        <div className="mx-auto max-w-[1500px] px-6 py-20 lg:px-10 lg:py-24">
          <div className="max-w-3xl">
            <p className="text-xs font-semibold uppercase tracking-[0.22em] text-[var(--accent-strong)]">
              Platform workflow
            </p>

            <h2 className="mt-4 text-3xl font-semibold tracking-[-0.025em] sm:text-4xl">
              From hardware representation to scientific data
            </h2>

            <p className="mt-4 max-w-2xl text-base leading-7 text-[var(--text-secondary)]">
              Each stage contributes a distinct layer of information while
              preserving a causal path from physical hardware to simulated
              scientific measurement.
            </p>
          </div>

          <div className="mt-12 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            {platformPipelineStages.map((platformPipelineStage) => {
              const StageIcon = platformPipelineStage.stageIcon;

              return (
                <article
                  key={platformPipelineStage.stageNumber}
                  className="group min-h-56 rounded-2xl border border-[var(--panel-border)] bg-[var(--surface-primary)] p-5 transition-transform duration-200 hover:-translate-y-1"
                >
                  <div className="flex items-start justify-between gap-4">
                    <span className="text-xs font-semibold tracking-[0.16em] text-[var(--text-tertiary)]">
                      {platformPipelineStage.stageNumber}
                    </span>

                    <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[var(--accent-soft)] text-[var(--accent-strong)]">
                      <StageIcon className="h-4 w-4" />
                    </div>
                  </div>

                  <h3 className="mt-10 text-lg font-semibold tracking-[-0.015em]">
                    {platformPipelineStage.stageName}
                  </h3>

                  <p className="mt-3 text-sm leading-6 text-[var(--text-secondary)]">
                    {platformPipelineStage.stageDescription}
                  </p>
                </article>
              );
            })}
          </div>
        </div>
      </section>
    </main>
  );
}

function LandingWorkspacePreview() {
  return (
    <div className="overflow-hidden rounded-2xl border border-[var(--preview-border)] bg-[var(--preview-surface)] text-[var(--preview-text)] shadow-[0_28px_90px_rgba(0,0,0,0.32)]">
      <div className="flex items-center justify-between border-b border-[var(--preview-border)] px-4 py-3">
        <div>
          <p className="text-xs font-semibold tracking-[0.12em]">
            LABCLONE
          </p>

          <p className="mt-0.5 text-[10px] text-[var(--preview-muted)]">
            EDU-AFM1
          </p>
        </div>

        <div className="flex items-center gap-4 text-[10px] text-[var(--preview-muted)]">
          <span className="flex items-center gap-1.5">
            <span className="h-1.5 w-1.5 rounded-full bg-neutral-400" />
            Jetson
          </span>

          <span className="flex items-center gap-1.5">
            <span className="h-1.5 w-1.5 rounded-full bg-neutral-400" />
            Backend
          </span>
        </div>
      </div>

      <div className="grid min-h-[430px] grid-cols-[0.72fr_1.75fr_0.9fr]">
        <div className="border-r border-[var(--preview-border)] bg-[var(--preview-surface-secondary)] p-4">
          <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--preview-muted)]">
            Lab Scene
          </p>

          <div className="mt-6 space-y-2">
            <PreviewHierarchyRow
              label="AFM"
              emphasized
            />

            <PreviewHierarchyRow label="Base" />
            <PreviewHierarchyRow label="Stage X" />
            <PreviewHierarchyRow label="Stage Y" />
            <PreviewHierarchyRow label="Stage Z" />
            <PreviewHierarchyRow label="Cantilever" />
            <PreviewHierarchyRow label="Sample 01" />
          </div>
        </div>

        <div className="flex min-w-0 flex-col bg-[var(--preview-surface)]">
          <div className="flex items-center justify-between border-b border-[var(--preview-border)] px-4 py-3">
            <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--preview-muted)]">
              Workspace
            </p>

            <span className="rounded-full border border-[var(--preview-border)] bg-[var(--preview-surface-secondary)] px-2 py-1 text-[9px] text-[var(--preview-muted)]">
              Scene Preview
            </span>
          </div>

          <div className="labclone-preview-grid relative flex flex-1 items-center justify-center overflow-hidden">
            <div className="absolute bottom-4 left-4 flex gap-2 text-[9px]">
              <span className="text-red-500">X</span>
              <span className="text-green-600">Y</span>
              <span className="text-blue-500">Z</span>
            </div>

            <div className="relative h-52 w-64">
              <div className="absolute bottom-5 left-1/2 h-7 w-56 -translate-x-1/2 rounded-md border border-[#becac6] bg-[#d9e2df]" />

              <div className="absolute bottom-12 left-1/2 h-5 w-44 -translate-x-1/2 rounded border border-[#b8c6c1] bg-[#cfdbd7]" />

              <div className="absolute bottom-17 left-1/2 h-5 w-36 -translate-x-1/2 rounded border border-[#afc0ba] bg-[#c5d3cf]" />

              <div className="absolute bottom-22 left-1/2 h-16 w-8 -translate-x-1/2 rounded border border-[#9eb4ac] bg-[#b6cac3]" />

              <div className="absolute bottom-[8.8rem] left-1/2 h-2 w-24 -translate-x-1/2 rounded-full bg-[var(--accent)]" />

              <div className="absolute bottom-[7.8rem] left-[calc(50%+2.5rem)] h-9 w-[2px] bg-[var(--accent)]" />

              <div className="absolute bottom-[5.15rem] left-1/2 h-2 w-32 -translate-x-1/2 rounded-full border border-[var(--accent)]/40 bg-[var(--accent)]/10" />
            </div>
          </div>
        </div>

        <div className="border-l border-[var(--preview-border)] bg-[var(--preview-surface-secondary)] p-4">
          <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-[var(--preview-muted)]">
            Inspector
          </p>

          <div className="mt-6 space-y-5">
            <PreviewProperty
              propertyName="Component"
              propertyValue="EDU-AFM1"
            />

            <PreviewProperty
              propertyName="Joint"
              propertyValue="Prismatic"
            />

            <PreviewProperty
              propertyName="Axis"
              propertyValue="[1, 0, 0]"
            />

            <PreviewProperty
              propertyName="Confidence"
              propertyValue="92%"
            />
          </div>
        </div>
      </div>
    </div>
  );
}

interface PreviewHierarchyRowProps {
  label: string;
  emphasized?: boolean;
}

function PreviewHierarchyRow({
  label,
  emphasized = false,
}: PreviewHierarchyRowProps) {
  return (
    <div
      className={
        emphasized
          ? "rounded-md bg-[var(--accent-soft)] px-2 py-1.5 text-[10px] font-medium text-[var(--accent-strong)]"
          : "px-2 py-1 text-[10px] text-[var(--preview-muted)]"
      }
    >
      {label}
    </div>
  );
}

interface PreviewPropertyProps {
  propertyName: string;
  propertyValue: string;
}

function PreviewProperty({
  propertyName,
  propertyValue,
}: PreviewPropertyProps) {
  return (
    <div>
      <p className="text-[9px] uppercase tracking-[0.12em] text-[var(--preview-muted)]">
        {propertyName}
      </p>

      <p className="mt-1 text-xs font-medium text-[var(--preview-text)]">
        {propertyValue}
      </p>
    </div>
  );
}