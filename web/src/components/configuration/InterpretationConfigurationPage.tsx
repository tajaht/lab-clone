"use client";

import Link from "next/link";
import {
  AlertTriangle,
  ArrowLeft,
  Check,
  CircuitBoard,
  Cpu,
  FlaskConical,
} from "lucide-react";
import { useState } from "react";
import {
  useSearchParams,
} from "next/navigation";

import { EngineeringWorkspaceViewport } from "@/components/workspace/EngineeringWorkspaceViewport";import { ConnectionStatusBadge } from "@/components/status/ConnectionStatusBadge";
import { InterpretationConfigurationViewport } from "@/components/configuration/InterpretationConfigurationViewport";
import { BackendConnectionStatusBadge } from "@/components/status/BackendConnectionStatusBadge";
import { RunIntegratedAFMExperimentButton } from "@/components/configuration/RunIntegratedAFMExperimentButton";

type PredictedAxis =
  | "x"
  | "y"
  | "z"
  | null;

type InterpretationReviewDecision =
  | "unreviewed"
  | "accepted"
  | "needs-review";

interface MechanicalInterpretationPresentationFixture {
  componentIdentifier: string;
  componentName: string;
  predictedJointType:
    | "Fixed"
    | "Prismatic";
  predictedAxis: PredictedAxis;
  predictionConfidencePercent: number;
}

interface ExperimentConfigurationPresentationFixture {
  scanSizeXMicrometers: number;
  scanSizeYMicrometers: number;
  resolutionXPixelCount: number;
  resolutionYPixelCount: number;
  scanSpeedMicrometersPerSecond: number;
  forceSetpointNanonewtons: number;
  proportionalGain: number;
  integralGain: number;
  derivativeGain: number;
}

const mechanicalInterpretationPresentationFixtures:
  MechanicalInterpretationPresentationFixture[] =
    [
      {
        componentIdentifier: "stage-x",
        componentName: "Stage X",
        predictedJointType: "Prismatic",
        predictedAxis: "x",
        predictionConfidencePercent: 92,
      },
      {
        componentIdentifier: "stage-y",
        componentName: "Stage Y",
        predictedJointType: "Prismatic",
        predictedAxis: "y",
        predictionConfidencePercent: 91,
      },
      {
        componentIdentifier: "stage-z",
        componentName: "Stage Z",
        predictedJointType: "Prismatic",
        predictedAxis: "z",
        predictionConfidencePercent: 94,
      },
      {
        componentIdentifier: "cantilever",
        componentName: "Cantilever",
        predictedJointType: "Fixed",
        predictedAxis: null,
        predictionConfidencePercent: 88,
      },
    ];

const initialExperimentConfigurationPresentationFixture:
  ExperimentConfigurationPresentationFixture = {
    scanSizeXMicrometers: 8,
    scanSizeYMicrometers: 4,
    resolutionXPixelCount: 81,
    resolutionYPixelCount: 41,
    scanSpeedMicrometersPerSecond: 2,
    forceSetpointNanonewtons: 1,
    proportionalGain: 0.1,
    integralGain: 5,
    derivativeGain: 0,
  };

export function InterpretationConfigurationPage() {

    const searchParameters =
    useSearchParams();

    const isGenericConfiguration =
        searchParameters.get(
        "mode",
        ) === "generic";

    const [
    selectedComponentIdentifier,
    setSelectedComponentIdentifier,
  ] = useState("stage-x");

  const [
    reviewDecisionByComponentIdentifier,
    setReviewDecisionByComponentIdentifier,
  ] = useState<
    Record<
      string,
      InterpretationReviewDecision
    >
  >({});

  const [
    experimentConfigurationPresentationFixture,
    setExperimentConfigurationPresentationFixture,
  ] =
    useState<ExperimentConfigurationPresentationFixture>(
      initialExperimentConfigurationPresentationFixture,
    );

  const selectedMechanicalInterpretation =
    mechanicalInterpretationPresentationFixtures.find(
      (mechanicalInterpretationPresentationFixture) =>
        mechanicalInterpretationPresentationFixture.componentIdentifier ===
        selectedComponentIdentifier,
    ) ??
    mechanicalInterpretationPresentationFixtures[0];

  const acceptedInterpretationCount =
    Object.values(
      reviewDecisionByComponentIdentifier,
    ).filter(
      (reviewDecision) =>
        reviewDecision === "accepted",
    ).length;

  function updateExperimentConfigurationValue<
    ConfigurationFieldName extends keyof ExperimentConfigurationPresentationFixture,
  >(
    configurationFieldName: ConfigurationFieldName,
    configurationFieldValue:
      ExperimentConfigurationPresentationFixture[ConfigurationFieldName],
  ) {
    setExperimentConfigurationPresentationFixture(
      (
        currentExperimentConfigurationPresentationFixture,
      ) => ({
        ...currentExperimentConfigurationPresentationFixture,
        [configurationFieldName]:
          configurationFieldValue,
      }),
    );
  }

  function setSelectedInterpretationReviewDecision(
    reviewDecision: InterpretationReviewDecision,
  ) {
    setReviewDecisionByComponentIdentifier(
      (
        currentReviewDecisionByComponentIdentifier,
      ) => ({
        ...currentReviewDecisionByComponentIdentifier,
        [selectedComponentIdentifier]:
          reviewDecision,
      }),
    );
  }

  return (
    <main className="min-h-screen bg-[#edf3f1] text-[var(--text-primary)]">
      <header className="border-b border-[var(--panel-border)] bg-white">
        <div className="mx-auto flex max-w-[1700px] items-center justify-between gap-5 px-6 py-4">
          <div className="flex items-center gap-5">
            <Link
                href={
                    isGenericConfiguration
                    ? "/workspace?mode=generic"
                    : "/workspace"
                }
                aria-label="Return to Engineering Workspace"
              title="Return to Engineering Workspace"
              className="flex h-9 w-9 items-center justify-center rounded-full border border-[var(--panel-border)] text-[var(--text-secondary)] transition hover:bg-[var(--surface-secondary)]"
            >
              <ArrowLeft className="h-4 w-4" />
            </Link>

            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-[var(--accent-soft)] text-[var(--accent-strong)]">
                <CircuitBoard className="h-5 w-5" />
              </div>

              <div>
                <p className="text-sm font-semibold tracking-[0.14em]">
                  LABCLONE
                </p>

                <p className="text-xs text-[var(--text-secondary)]">
                  Interpret & Configure
                </p>
              </div>
            </div>

            <div className="hidden h-7 w-px bg-[var(--panel-border)] sm:block" />

            <div className="hidden sm:block">
              <p className="text-[10px] uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
                Project
              </p>

              <p className="mt-0.5 text-sm font-medium">
                EDU-AFM1
              </p>
            </div>
          </div>

          <div className="hidden items-center gap-2 md:flex">
            <ConnectionStatusBadge
              connectionLabel="Jetson"
              connectionStatus="not-connected"
            />

            <BackendConnectionStatusBadge
            />
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-[1700px] px-6 py-6">
        <div className="mb-4 flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-5 text-amber-900">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />

          <p>
            Mechanical interpretation values on
            this page remain frontend presentation
            fixtures and are not yet Jetson
            inference results. AFM experiment
            parameters in the configuration panel
            are now used by the integrated backend
            experiment when Run Experiment is
            selected.
            </p>
        </div>

        <div className="overflow-x-auto rounded-2xl border border-[var(--panel-border)] bg-white shadow-sm">
          <div
            className="grid min-h-[720px] min-w-[1250px]"
            style={{
              gridTemplateColumns:
                "320px minmax(0, 1fr) 350px",
            }}
          >
            <InterpretationReviewPanel
              selectedComponentIdentifier={
                selectedComponentIdentifier
              }
              onSelectedComponentIdentifierChange={
                setSelectedComponentIdentifier
              }
              reviewDecisionByComponentIdentifier={
                reviewDecisionByComponentIdentifier
              }
              selectedMechanicalInterpretation={
                selectedMechanicalInterpretation
              }
              onReviewDecisionChange={
                setSelectedInterpretationReviewDecision
              }
            />

            <section className="flex min-w-0 flex-col border-x border-[var(--panel-border)]">
              <div className="flex items-center justify-between gap-4 border-b border-[var(--panel-border)] px-5 py-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
                    Interpretation & Experiment Preview
                  </p>

                  <p className="mt-1 text-xs text-[var(--text-tertiary)]">
                    Mechanical overlay and AFM scan
                    region
                  </p>
                </div>

                <span className="rounded-full bg-[var(--accent-soft)] px-3 py-1.5 text-xs font-medium text-[var(--accent-strong)]">
                  EDU-AFM1
                </span>
              </div>

              {isGenericConfiguration ? (
                <InterpretationConfigurationViewport
                    selectedComponentIdentifier={
                    selectedComponentIdentifier
                    }
                    selectedPredictedAxis={
                    selectedMechanicalInterpretation
                        .predictedAxis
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

            <ExperimentConfigurationPanel
              experimentConfigurationPresentationFixture={
                experimentConfigurationPresentationFixture
              }
              onExperimentConfigurationValueChange={
                updateExperimentConfigurationValue
              }
            />
          </div>

          <ConfigurationReadinessBar
            acceptedInterpretationCount={
              acceptedInterpretationCount
            }
            totalInterpretationCount={
              mechanicalInterpretationPresentationFixtures.length
            }
          />
        </div>
      </section>
    </main>
  );
}

interface InterpretationReviewPanelProps {
  selectedComponentIdentifier: string;
  onSelectedComponentIdentifierChange: (
    selectedComponentIdentifier: string,
  ) => void;
  reviewDecisionByComponentIdentifier: Record<
    string,
    InterpretationReviewDecision
  >;
  selectedMechanicalInterpretation:
    MechanicalInterpretationPresentationFixture;
  onReviewDecisionChange: (
    reviewDecision: InterpretationReviewDecision,
  ) => void;
}

function InterpretationReviewPanel({
  selectedComponentIdentifier,
  onSelectedComponentIdentifierChange,
  reviewDecisionByComponentIdentifier,
  selectedMechanicalInterpretation,
  onReviewDecisionChange,
}: InterpretationReviewPanelProps) {
  const selectedReviewDecision =
    reviewDecisionByComponentIdentifier[
      selectedComponentIdentifier
    ] ?? "unreviewed";

  return (
    <aside className="bg-[#f8faf9]">
      <div className="border-b border-[var(--panel-border)] px-5 py-4">
        <div className="flex items-center gap-2">
          <Cpu className="h-4 w-4 text-[var(--accent-strong)]" />

          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
            Hardware Interpretation
          </p>
        </div>

        <p className="mt-2 text-xs leading-5 text-[var(--text-tertiary)]">
          Review predicted mechanical
          relationships before experiment
          configuration.
        </p>
      </div>

      <div className="border-b border-[var(--panel-border)] p-3">
        <div className="space-y-2">
          {mechanicalInterpretationPresentationFixtures.map(
            (
              mechanicalInterpretationPresentationFixture,
            ) => {
              const isInterpretationSelected =
                mechanicalInterpretationPresentationFixture.componentIdentifier ===
                selectedComponentIdentifier;

              const reviewDecision =
                reviewDecisionByComponentIdentifier[
                  mechanicalInterpretationPresentationFixture
                    .componentIdentifier
                ] ?? "unreviewed";

              return (
                <button
                  key={
                    mechanicalInterpretationPresentationFixture.componentIdentifier
                  }
                  type="button"
                  onClick={() => {
                    onSelectedComponentIdentifierChange(
                      mechanicalInterpretationPresentationFixture.componentIdentifier,
                    );
                  }}
                  className={[
                    "w-full rounded-xl border p-3 text-left transition",
                    isInterpretationSelected
                      ? "border-[#a9d9cd] bg-[var(--accent-soft)]"
                      : "border-transparent hover:border-[var(--panel-border)] hover:bg-white",
                  ].join(" ")}
                >
                  <div className="flex items-center justify-between gap-3">
                    <span className="text-sm font-medium">
                      {
                        mechanicalInterpretationPresentationFixture.componentName
                      }
                    </span>

                    <ReviewDecisionIndicator
                      reviewDecision={
                        reviewDecision
                      }
                    />
                  </div>

                  <div className="mt-2 flex items-center justify-between text-xs text-[var(--text-secondary)]">
                    <span>
                      {
                        mechanicalInterpretationPresentationFixture.predictedJointType
                      }
                    </span>

                    <span>
                      {
                        mechanicalInterpretationPresentationFixture.predictionConfidencePercent
                      }
                      %
                    </span>
                  </div>
                </button>
              );
            },
          )}
        </div>
      </div>

      <div className="p-5">
        <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
          Selected prediction
        </p>

        <h2 className="mt-2 text-lg font-semibold">
          {
            selectedMechanicalInterpretation.componentName
          }
        </h2>

        <div className="mt-5 space-y-4">
          <InterpretationProperty
            propertyName="Joint Type"
            propertyValue={
              selectedMechanicalInterpretation.predictedJointType
            }
          />

          <InterpretationProperty
            propertyName="Predicted Axis"
            propertyValue={
              selectedMechanicalInterpretation.predictedAxis
                ? selectedMechanicalInterpretation.predictedAxis.toUpperCase()
                : "None"
            }
          />

          <InterpretationProperty
            propertyName="Confidence"
            propertyValue={`${selectedMechanicalInterpretation.predictionConfidencePercent}%`}
          />

          <InterpretationProperty
            propertyName="Source"
            propertyValue="Frontend fixture"
          />
        </div>

        <div className="mt-6 grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={() => {
              onReviewDecisionChange(
                "accepted",
              );
            }}
            className={[
              "flex items-center justify-center gap-2 rounded-lg border px-3 py-2 text-xs font-medium transition",
              selectedReviewDecision ===
              "accepted"
                ? "border-[#8dcfbe] bg-[var(--accent-soft)] text-[var(--accent-strong)]"
                : "border-[var(--panel-border)] bg-white",
            ].join(" ")}
          >
            <Check className="h-3.5 w-3.5" />
            Accept
          </button>

          <button
            type="button"
            onClick={() => {
              onReviewDecisionChange(
                "needs-review",
              );
            }}
            className={[
              "rounded-lg border px-3 py-2 text-xs font-medium transition",
              selectedReviewDecision ===
              "needs-review"
                ? "border-amber-300 bg-amber-50 text-amber-800"
                : "border-[var(--panel-border)] bg-white",
            ].join(" ")}
          >
            Needs Review
          </button>
        </div>
      </div>
    </aside>
  );
}

function ReviewDecisionIndicator({
  reviewDecision,
}: {
  reviewDecision: InterpretationReviewDecision;
}) {
  if (reviewDecision === "accepted") {
    return (
      <span className="flex h-5 w-5 items-center justify-center rounded-full bg-[var(--accent)] text-white">
        <Check className="h-3 w-3" />
      </span>
    );
  }

  if (
    reviewDecision === "needs-review"
  ) {
    return (
      <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
    );
  }

  return (
    <span className="h-2.5 w-2.5 rounded-full bg-neutral-300" />
  );
}

function InterpretationProperty({
  propertyName,
  propertyValue,
}: {
  propertyName: string;
  propertyValue: string;
}) {
  return (
    <div>
      <p className="text-[10px] font-semibold uppercase tracking-[0.13em] text-[var(--text-tertiary)]">
        {propertyName}
      </p>

      <p className="mt-1 text-sm font-medium">
        {propertyValue}
      </p>
    </div>
  );
}

interface ExperimentConfigurationPanelProps {
  experimentConfigurationPresentationFixture:
    ExperimentConfigurationPresentationFixture;
  onExperimentConfigurationValueChange: <
    ConfigurationFieldName extends keyof ExperimentConfigurationPresentationFixture,
  >(
    configurationFieldName: ConfigurationFieldName,
    configurationFieldValue:
      ExperimentConfigurationPresentationFixture[ConfigurationFieldName],
  ) => void;
}

function ExperimentConfigurationPanel({
  experimentConfigurationPresentationFixture,
  onExperimentConfigurationValueChange,
}: ExperimentConfigurationPanelProps) {
  return (
    <aside className="bg-white">
      <div className="border-b border-[var(--panel-border)] px-5 py-4">
        <div className="flex items-center gap-2">
          <FlaskConical className="h-4 w-4 text-[var(--accent-strong)]" />

          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
            Experiment Configuration
          </p>
        </div>

        <p className="mt-2 text-xs leading-5 text-[var(--text-tertiary)]">
        Parameters used by the integrated
        Track A + Track C AFM experiment.
        </p>
      </div>

      <div className="space-y-7 p-5">
        <ConfigurationSection
          sectionName="Scan"
        >
          <ConfigurationNumberField
            fieldLabel="Scan size X"
            fieldUnit="µm"
            fieldValue={
              experimentConfigurationPresentationFixture.scanSizeXMicrometers
            }
            onFieldValueChange={(
              fieldValue,
            ) => {
              onExperimentConfigurationValueChange(
                "scanSizeXMicrometers",
                fieldValue,
              );
            }}
          />

          <ConfigurationNumberField
            fieldLabel="Scan size Y"
            fieldUnit="µm"
            fieldValue={
              experimentConfigurationPresentationFixture.scanSizeYMicrometers
            }
            onFieldValueChange={(
              fieldValue,
            ) => {
              onExperimentConfigurationValueChange(
                "scanSizeYMicrometers",
                fieldValue,
              );
            }}
          />

          <ConfigurationNumberField
            fieldLabel="Resolution X"
            fieldUnit="px"
            fieldValue={
              experimentConfigurationPresentationFixture.resolutionXPixelCount
            }
            onFieldValueChange={(
              fieldValue,
            ) => {
              onExperimentConfigurationValueChange(
                "resolutionXPixelCount",
                fieldValue,
              );
            }}
          />

          <ConfigurationNumberField
            fieldLabel="Resolution Y"
            fieldUnit="px"
            fieldValue={
              experimentConfigurationPresentationFixture.resolutionYPixelCount
            }
            onFieldValueChange={(
              fieldValue,
            ) => {
              onExperimentConfigurationValueChange(
                "resolutionYPixelCount",
                fieldValue,
              );
            }}
          />

          <ConfigurationNumberField
            fieldLabel="Scan speed"
            fieldUnit="µm/s"
            fieldValue={
              experimentConfigurationPresentationFixture.scanSpeedMicrometersPerSecond
            }
            onFieldValueChange={(
              fieldValue,
            ) => {
              onExperimentConfigurationValueChange(
                "scanSpeedMicrometersPerSecond",
                fieldValue,
              );
            }}
          />
        </ConfigurationSection>

        <ConfigurationSection
          sectionName="Force Control"
        >
          <ConfigurationNumberField
            fieldLabel="Force setpoint"
            fieldUnit="nN"
            fieldValue={
              experimentConfigurationPresentationFixture.forceSetpointNanonewtons
            }
            onFieldValueChange={(
              fieldValue,
            ) => {
              onExperimentConfigurationValueChange(
                "forceSetpointNanonewtons",
                fieldValue,
              );
            }}
          />
        </ConfigurationSection>

        <ConfigurationSection
        sectionName="PID"
        >
        <ConfigurationNumberField
            fieldLabel="P"
            fieldValue={
            experimentConfigurationPresentationFixture.proportionalGain
            }
            fieldStep={0.01}
            onFieldValueChange={(
            fieldValue,
            ) => {
            onExperimentConfigurationValueChange(
                "proportionalGain",
                fieldValue,
            );
            }}
        />

        <ConfigurationNumberField
            fieldLabel="I"
            fieldValue={
            experimentConfigurationPresentationFixture.integralGain
            }
            fieldStep={0.01}
            onFieldValueChange={(
            fieldValue,
            ) => {
            onExperimentConfigurationValueChange(
                "integralGain",
                fieldValue,
            );
            }}
        />

        <ConfigurationNumberField
            fieldLabel="D"
            fieldValue={
            experimentConfigurationPresentationFixture.derivativeGain
            }
            fieldStep={0.01}
            onFieldValueChange={(
            fieldValue,
            ) => {
            onExperimentConfigurationValueChange(
                "derivativeGain",
                fieldValue,
            );
            }}
        />
        </ConfigurationSection>

        <RunIntegratedAFMExperimentButton
            experimentConfiguration={
                experimentConfigurationPresentationFixture
            }
        />

        <Link
        href="/run"
        className="flex w-full items-center justify-center rounded-full border border-[var(--accent)] bg-white px-5 py-3 text-sm font-semibold text-[var(--accent-strong)] transition hover:bg-[var(--accent-soft)]"
        >
        Preview Running Mode →
        </Link>

        <p className="text-center text-[10px] leading-4 text-[var(--text-tertiary)]">
        Opens the frontend monitoring presentation
        fixture without executing an AFM experiment.
        </p>
      </div>
    </aside>
  );
}

function ConfigurationSection({
  sectionName,
  children,
}: {
  sectionName: string;
  children: React.ReactNode;
}) {
  return (
    <section>
      <h3 className="text-xs font-semibold uppercase tracking-[0.14em] text-[var(--text-secondary)]">
        {sectionName}
      </h3>

      <div className="mt-3 space-y-3">
        {children}
      </div>
    </section>
  );
}

interface ConfigurationNumberFieldProps {
  fieldLabel: string;
  fieldUnit?: string;
  fieldValue: number;
  fieldStep?: number;
  onFieldValueChange: (
    fieldValue: number,
  ) => void;
}

function ConfigurationNumberField({
  fieldLabel,
  fieldUnit,
  fieldValue,
  fieldStep = 1,
  onFieldValueChange,
}: ConfigurationNumberFieldProps) {
  return (
    <label className="grid grid-cols-[1fr_115px] items-center gap-3">
      <span className="text-xs text-[var(--text-secondary)]">
        {fieldLabel}
      </span>

      <div className="flex overflow-hidden rounded-lg border border-[var(--panel-border)] bg-[#f9fbfa]">
        <input
          type="number"
          value={fieldValue}
          step={fieldStep}
          onChange={(event) => {
            onFieldValueChange(
              Number(
                event.target.value,
              ),
            );
          }}
          className="min-w-0 flex-1 bg-transparent px-3 py-2 text-right text-xs outline-none"
        />

        {fieldUnit ? (
          <span className="flex items-center border-l border-[var(--panel-border)] px-2 text-[10px] text-[var(--text-tertiary)]">
            {fieldUnit}
          </span>
        ) : null}
      </div>
    </label>
  );
}

function ConfigurationReadinessBar({
  acceptedInterpretationCount,
  totalInterpretationCount,
}: {
  acceptedInterpretationCount: number;
  totalInterpretationCount: number;
}) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-4 border-t border-[var(--panel-border)] bg-[#f8faf9] px-5 py-4">
      <div className="flex flex-wrap items-center gap-x-7 gap-y-2 text-xs">
        <span>
          <strong>
            Presentation review:
          </strong>{" "}
          {acceptedInterpretationCount}/
          {totalInterpretationCount} accepted
        </span>

        <span>
          <strong>Component:</strong>{" "}
          cmp_edu_afm_001
        </span>

        <span>
          <strong>Capability:</strong>{" "}
          AFM contact mode
        </span>

        <span>
          <strong>Execution:</strong>{" "}
          Track A + Track C
        </span>
      </div>

      <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-medium text-emerald-800">
        Integrated execution enabled
      </span>
    </div>
  );
}