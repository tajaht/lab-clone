"use client";

import Link from "next/link";
import {
  useRouter,
  useSearchParams,
} from "next/navigation";
import { InterpretationConfigurationViewport } from "@/components/configuration/InterpretationConfigurationViewport";
import { OctScannerViewport } from "@/components/workspace/OctScannerViewport";
import {
  Box,
  ChevronDown,
  ChevronRight,
  CircuitBoard,
  FlaskConical,
} from "lucide-react";

import {
  useEffect,
  useState,
} from "react";

import { ConnectionStatusBadge } from "@/components/status/ConnectionStatusBadge";
import { EngineeringWorkspaceViewport } from "@/components/workspace/EngineeringWorkspaceViewport";
import { BackendConnectionStatusBadge } from "@/components/status/BackendConnectionStatusBadge";
import { ArticulationPredictionPanel } from "@/components/ml/ArticulationPredictionPanel";

interface PreviewWorkspaceComponent {
  componentIdentifier: string;
  componentName: string;
  componentCategory: "hardware" | "sample";
  previewJointType?: string;
  previewJointAxis?: string;
  previewConfidencePercent?: number;
}

const previewWorkspaceComponents: PreviewWorkspaceComponent[] = [
  {
    componentIdentifier: "base",
    componentName: "Base",
    componentCategory: "hardware",
    previewJointType: "Fixed",
  },
  {
    componentIdentifier: "stage-x",
    componentName: "Stage X",
    componentCategory: "hardware",
    previewJointType: "Prismatic",
    previewJointAxis: "[1, 0, 0]",
    previewConfidencePercent: 92,
  },
  {
    componentIdentifier: "stage-y",
    componentName: "Stage Y",
    componentCategory: "hardware",
    previewJointType: "Prismatic",
    previewJointAxis: "[0, 1, 0]",
    previewConfidencePercent: 91,
  },
  {
    componentIdentifier: "stage-z",
    componentName: "Stage Z",
    componentCategory: "hardware",
    previewJointType: "Prismatic",
    previewJointAxis: "[0, 0, 1]",
    previewConfidencePercent: 94,
  },
  {
    componentIdentifier: "cantilever",
    componentName: "Cantilever",
    componentCategory: "hardware",
    previewJointType: "Fixed",
  },
  {
    componentIdentifier: "sample-01",
    componentName: "Sample 01",
    componentCategory: "sample",
  },
];

const workflowStageNames = [
  "Import",
  "Interpret",
  "Compile",
  "Scene",
  "Configure",
  "Run",
  "Results",
];

export function EngineeringWorkspacePage() {
  const router =
    useRouter();

  const searchParameters =
    useSearchParams();

  const isGenericWorkspace =
    searchParameters.get(
      "mode",
    ) === "generic";

  useEffect(() => {
    if (isGenericWorkspace) {
      return;
    }

    const importedComponentIdentifier =
      sessionStorage.getItem(
        "labclone.importedComponentId",
      );

    if (
      importedComponentIdentifier
      !== "cmp_edu_afm_001"
    ) {
      router.replace(
        "/import",
      );
    }
  }, [
    isGenericWorkspace,
    router,
  ]);
  const [
    selectedComponentIdentifier,
    setSelectedComponentIdentifier,
  ] = useState("stage-x");

  const [
    isOctScannerPreviewVisible,
    setIsOctScannerPreviewVisible,
    ] = useState(false);

  const selectedWorkspaceComponent =
    previewWorkspaceComponents.find(
      (previewWorkspaceComponent) =>
        previewWorkspaceComponent.componentIdentifier ===
        selectedComponentIdentifier,
    ) ?? previewWorkspaceComponents[0];

  const hardwareComponents =
    previewWorkspaceComponents.filter(
      (previewWorkspaceComponent) =>
        previewWorkspaceComponent.componentCategory ===
        "hardware",
    );

  const sampleComponents =
    previewWorkspaceComponents.filter(
      (previewWorkspaceComponent) =>
        previewWorkspaceComponent.componentCategory ===
        "sample",
    );

  return (
    <main className="min-h-screen bg-[#edf3f1] text-[var(--text-primary)]">
      <header className="border-b border-[var(--panel-border)] bg-white">
        <div className="mx-auto flex max-w-[1600px] items-center justify-between gap-6 px-6 py-4">
          <div className="flex items-center gap-8">
            <Link
              href="/"
              className="flex items-center gap-3"
            >
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[var(--accent-soft)] text-[var(--accent-strong)]">
                <CircuitBoard className="h-5 w-5" />
              </div>

              <span className="text-sm font-semibold tracking-[0.15em]">
                LABCLONE
              </span>
            </Link>

            <div className="hidden h-7 w-px bg-[var(--panel-border)] sm:block" />

            <div className="hidden sm:block">
              <p className="text-[10px] uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
                Project
              </p>

              <p className="mt-0.5 text-sm font-medium">
                {isGenericWorkspace
                    ? "Generic Workspace"
                    : "EDU-AFM1"}
                </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Link
                href={
                    isGenericWorkspace
                    ? "/configure?mode=generic"
                    : "/configure"
                }
                className="hidden rounded-full bg-[var(--text-primary)] px-4 py-2 text-xs font-semibold text-white transition hover:opacity-90 sm:inline-flex"
                >
                Interpret & Configure →
                </Link>

            <div className="hidden items-center gap-2 md:flex">
                <ConnectionStatusBadge
                connectionLabel="Jetson Live"
                connectionStatus="not-connected"
                />

                <BackendConnectionStatusBadge
                darkSurface
                />
            </div>
            </div>
        </div>
      </header>

      <section className="mx-auto max-w-[1600px] px-6 py-6">
        {!isGenericWorkspace ? (
            <div className="mb-4 rounded-xl border border-[#b9d9d1] bg-[#f5fbf9] px-4 py-3">
                <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                    <p className="text-xs font-semibold text-[var(--text-primary)]">
                    EDU-AFM1_M-Step.step imported
                    </p>

                    <p className="mt-1 text-[11px] leading-5 text-[var(--text-secondary)]">
                    Loaded from the validated cached CAD
                    processing pipeline into component
                    cmp_edu_afm_001.
                    </p>
                </div>

                <div className="flex flex-wrap gap-2 text-[10px]">
                    <span className="rounded-full border border-[#b9d9d1] bg-white px-2.5 py-1">
                    85 CAD occurrences
                    </span>

                    <span className="rounded-full border border-[#b9d9d1] bg-white px-2.5 py-1">
                    CAD-derived geometry
                    </span>

                    <span className="rounded-full border border-[#b9d9d1] bg-white px-2.5 py-1">
                    MuJoCo-ready
                    </span>
                </div>
                </div>
            </div>
            ) : null}

        <ArticulationPredictionPanel
  componentIdentifier="cmp_cad_stage"
/>

{!isGenericWorkspace ? (
  <section className="mb-4 rounded-xl border border-[#cdd8d4] bg-white px-4 py-3 shadow-sm">
    <div className="flex flex-wrap items-center justify-between gap-4">
      <div>
        <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
          Additional imported hardware
        </p>

        <div className="mt-1 flex flex-wrap items-center gap-2">
          <p className="text-sm font-semibold text-[var(--text-primary)]">
            Thorlabs OCTG9 Scanner
          </p>

          <span className="rounded-full border border-[#b9d9d1] bg-[#f5fbf9] px-2.5 py-1 text-[10px] font-medium text-[var(--accent-strong)]">
            CAD ingestion proof
          </span>
        </div>

        <p className="mt-1 text-[11px] leading-5 text-[var(--text-secondary)]">
          GAN111C1-Scanner-Step.step was imported
          through the LabClone CAD pipeline as
          component cmp_thorlabs_octg9_scanner_001.
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-2 text-[10px]">
        <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
          40 CAD solids
        </span>

        <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
          Flat multi-solid STEP
        </span>

        <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
          SI normalized
        </span>

        <button
            type="button"
            onClick={() => {
                setIsOctScannerPreviewVisible(
                (
                    currentPreviewVisibility,
                ) =>
                    !currentPreviewVisibility,
                );
            }}
            className="rounded-full border border-[var(--accent)] bg-[var(--accent)] px-3 py-1 font-semibold text-white transition hover:opacity-90"
            >
            {isOctScannerPreviewVisible
                ? "Hide 3D preview"
                : "View OCT in 3D"}
            </button>

        <a
          href="/demo/thorlabs-oct/cad_manifest.json"
          target="_blank"
          rel="noreferrer"
          className="rounded-full border border-[var(--accent)] bg-white px-3 py-1 font-semibold text-[var(--accent-strong)] transition hover:bg-[var(--accent-soft)]"
        >
          View manifest
        </a>
      </div>
    </div>

    <p className="mt-2 border-t border-[var(--panel-border)] pt-2 text-[10px] leading-4 text-[var(--text-tertiary)]">
      Demonstrates second-vendor hardware ingestion.
      OCT scientific measurement physics and runtime
      integration are not implemented in this demo.
    </p>
  </section>
) : null}

{(
  !isGenericWorkspace
  && isOctScannerPreviewVisible
) ? (
  <section className="mb-4 rounded-xl border border-[var(--panel-border)] bg-white p-4 shadow-sm">
    <div className="mb-3 flex flex-wrap items-start justify-between gap-3">
      <div>
        <p className="text-sm font-semibold text-[var(--text-primary)]">
          Thorlabs OCTG9 Scanner
        </p>

        <p className="mt-1 text-[11px] text-[var(--text-secondary)]">
          CAD-derived 3D geometry from
          cmp_thorlabs_octg9_scanner_001.
        </p>
      </div>

      <div className="flex flex-wrap gap-2 text-[10px]">
        <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
          40 imported solids
        </span>

        <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
          Real vendor CAD
        </span>

        <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
          Geometry preview only
        </span>
      </div>
    </div>

    <OctScannerViewport />

    <p className="mt-3 text-[10px] leading-4 text-[var(--text-tertiary)]">
      Geometry was produced by the same LabClone
      STEP ingestion pipeline used for the EDU-AFM.
      OCT measurement physics and execution are not
      implemented in this demonstration.
    </p>
  </section>
) : null}

<div className="overflow-x-auto rounded-2xl border border-[var(--panel-border)] bg-white shadow-sm">
          <div
            className="grid min-h-[650px] min-w-[1100px]"
            style={{
                gridTemplateColumns:
                "250px minmax(0, 1fr) 300px",
            }}
            >
            <ComponentHierarchyPanel
              hardwareComponents={
                hardwareComponents
              }
              sampleComponents={
                sampleComponents
              }
              selectedComponentIdentifier={
                selectedComponentIdentifier
              }
              onSelectedComponentIdentifierChange={
                setSelectedComponentIdentifier
              }
            />

            <section className="flex min-w-0 flex-col border-x border-[var(--panel-border)]">
              <div className="flex items-center justify-between border-b border-[var(--panel-border)] px-5 py-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
                    3D Viewport
                  </p>

                  <p className="mt-1 text-xs text-[var(--text-tertiary)]">
                    Scientific hardware preview
                  </p>
                </div>

                <span className="rounded-full bg-[var(--accent-soft)] px-3 py-1.5 text-xs font-medium text-[var(--accent-strong)]">
                    {isGenericWorkspace
                        ? "Generic Component"
                        : "EDU-AFM1"}
                    </span>
              </div>

              {isGenericWorkspace ? (
                <InterpretationConfigurationViewport
                    selectedComponentIdentifier={
                    selectedComponentIdentifier
                    }
                    selectedPredictedAxis={
                    selectedComponentIdentifier
                    === "stage-x"
                        ? "x"
                        : selectedComponentIdentifier
                        === "stage-y"
                        ? "y"
                        : selectedComponentIdentifier
                            === "stage-z"
                            ? "z"
                            : null
                    }
                />
                ) : (
                <EngineeringWorkspaceViewport
                    selectedComponentIdentifier={
                    selectedComponentIdentifier
                    }
                />
                )}
            </section>

            <PropertiesPanel
              selectedWorkspaceComponent={
                selectedWorkspaceComponent
              }
            />
          </div>

          <WorkflowStatusBar />
        </div>
      </section>
    </main>
  );
}

interface ComponentHierarchyPanelProps {
  hardwareComponents: PreviewWorkspaceComponent[];
  sampleComponents: PreviewWorkspaceComponent[];
  selectedComponentIdentifier: string;
  onSelectedComponentIdentifierChange: (
    selectedComponentIdentifier: string,
  ) => void;
}

function ComponentHierarchyPanel({
  hardwareComponents,
  sampleComponents,
  selectedComponentIdentifier,
  onSelectedComponentIdentifierChange,
}: ComponentHierarchyPanelProps) {
  return (
    <aside className="bg-[#f8faf9]">
      <div className="border-b border-[var(--panel-border)] px-5 py-4">
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
          Components
        </p>
      </div>

      <div className="p-3">
        <div className="mb-2 flex items-center gap-2 px-2 py-2 text-sm font-semibold">
          <ChevronDown className="h-4 w-4 text-[var(--text-secondary)]" />
          <Box className="h-4 w-4 text-[var(--accent-strong)]" />
          AFM
        </div>

        <div className="space-y-1">
          {hardwareComponents.map(
            (workspaceComponent) => (
              <ComponentHierarchyButton
                key={
                  workspaceComponent.componentIdentifier
                }
                workspaceComponent={
                  workspaceComponent
                }
                selectedComponentIdentifier={
                  selectedComponentIdentifier
                }
                onSelectedComponentIdentifierChange={
                  onSelectedComponentIdentifierChange
                }
              />
            ),
          )}
        </div>

        <div className="mb-2 mt-7 flex items-center gap-2 px-2 py-2 text-xs font-semibold uppercase tracking-[0.14em] text-[var(--text-secondary)]">
          <FlaskConical className="h-4 w-4" />
          Sample
        </div>

        <div className="space-y-1">
          {sampleComponents.map(
            (workspaceComponent) => (
              <ComponentHierarchyButton
                key={
                  workspaceComponent.componentIdentifier
                }
                workspaceComponent={
                  workspaceComponent
                }
                selectedComponentIdentifier={
                  selectedComponentIdentifier
                }
                onSelectedComponentIdentifierChange={
                  onSelectedComponentIdentifierChange
                }
              />
            ),
          )}
        </div>
      </div>
    </aside>
  );
}

interface ComponentHierarchyButtonProps {
  workspaceComponent: PreviewWorkspaceComponent;
  selectedComponentIdentifier: string;
  onSelectedComponentIdentifierChange: (
    selectedComponentIdentifier: string,
  ) => void;
}

function ComponentHierarchyButton({
  workspaceComponent,
  selectedComponentIdentifier,
  onSelectedComponentIdentifierChange,
}: ComponentHierarchyButtonProps) {
  const isComponentSelected =
    workspaceComponent.componentIdentifier ===
    selectedComponentIdentifier;

  return (
    <button
      type="button"
      onClick={() => {
        onSelectedComponentIdentifierChange(
          workspaceComponent.componentIdentifier,
        );
      }}
      className={[
        "flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm transition",
        isComponentSelected
          ? "bg-[var(--accent-soft)] font-medium text-[var(--accent-strong)]"
          : "text-[var(--text-secondary)] hover:bg-white hover:text-[var(--text-primary)]",
      ].join(" ")}
    >
      <ChevronRight className="h-3.5 w-3.5 opacity-35" />

      {workspaceComponent.componentName}
    </button>
  );
}

interface PropertiesPanelProps {
  selectedWorkspaceComponent: PreviewWorkspaceComponent;
}

function PropertiesPanel({
  selectedWorkspaceComponent,
}: PropertiesPanelProps) {
  return (
    <aside className="bg-white">
      <div className="border-b border-[var(--panel-border)] px-5 py-4">
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
          Properties
        </p>
      </div>

      <div className="space-y-7 p-5">
        <PropertyValue
          propertyName="Component"
          propertyValue={
            selectedWorkspaceComponent.componentName
          }
        />

        <PropertyValue
          propertyName="Identifier"
          propertyValue={
            selectedWorkspaceComponent.componentIdentifier
          }
        />

        {selectedWorkspaceComponent.previewJointType ? (
          <PropertyValue
            propertyName="Joint"
            propertyValue={
              selectedWorkspaceComponent.previewJointType
            }
          />
        ) : null}

        {selectedWorkspaceComponent.previewJointAxis ? (
          <PropertyValue
            propertyName="Axis"
            propertyValue={
              selectedWorkspaceComponent.previewJointAxis
            }
          />
        ) : null}

        {selectedWorkspaceComponent.previewConfidencePercent !==
        undefined ? (
          <div>
            <PropertyValue
              propertyName="Confidence"
              propertyValue={`${selectedWorkspaceComponent.previewConfidencePercent}%`}
            />

            <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-[#e2e9e6]">
              <div
                className="h-full rounded-full bg-[var(--accent)]"
                style={{
                  width: `${selectedWorkspaceComponent.previewConfidencePercent}%`,
                }}
              />
            </div>

            <p className="mt-2 text-[10px] leading-4 text-[var(--text-tertiary)]">
              Frontend fixture only. This is not a Jetson inference result.
            </p>
          </div>
        ) : null}
      </div>
    </aside>
  );
}

interface PropertyValueProps {
  propertyName: string;
  propertyValue: string;
}

function PropertyValue({
  propertyName,
  propertyValue,
}: PropertyValueProps) {
  return (
    <div>
      <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
        {propertyName}
      </p>

      <p className="mt-1.5 text-sm font-medium">
        {propertyValue}
      </p>
    </div>
  );
}

function WorkflowStatusBar() {
  return (
    <div className="border-t border-[var(--panel-border)] bg-[#f8faf9] px-5 py-4">
      <div className="flex flex-wrap items-center gap-x-7 gap-y-3">
        {workflowStageNames.map(
          (workflowStageName, workflowStageIndex) => {
            const isCompletedPreviewStage =
              workflowStageIndex <= 3;

            const isConfigurationStage =
              workflowStageName === "Configure";

            if (isConfigurationStage) {
              return (
                <Link
                    key={workflowStageName}
                    href="/configure"
                    className="flex items-center gap-2 rounded-full border border-[var(--accent)] bg-white px-3 py-1.5 text-xs font-semibold text-[var(--accent-strong)] shadow-sm transition hover:bg-[var(--accent-soft)]"
                    >
                    <span>{workflowStageName}</span>

                    <span aria-hidden="true">
                        →
                    </span>
                </Link>
              );
            }

            return (
              <div
                key={workflowStageName}
                className="flex items-center gap-2 text-xs"
              >
                <span
                  className={
                    isCompletedPreviewStage
                      ? "font-medium text-[var(--accent-strong)]"
                      : "text-[var(--text-secondary)]"
                  }
                >
                  {workflowStageName}
                </span>

                {isCompletedPreviewStage ? (
                  <span className="text-[var(--accent)]">
                    ✓
                  </span>
                ) : null}
              </div>
            );
          },
        )}
      </div>
    </div>
  );
}