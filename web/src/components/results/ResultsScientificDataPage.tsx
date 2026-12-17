"use client";

import Link from "next/link";
import {
  ArrowLeft,
  BarChart3,
  CircuitBoard,
  Database,
  Download,
  Grid3X3,
  Info,
} from "lucide-react";
import { useState } from "react";

import { BackendConnectionStatusBadge } from "@/components/status/BackendConnectionStatusBadge";

const topographyGridDimension = 14;
const topographyCellCount =
  topographyGridDimension *
  topographyGridDimension;

interface TopographyCellFixture {
  cellIndex: number;
  rowIndex: number;
  columnIndex: number;

  xPositionMicrometers: number;
  yPositionMicrometers: number;

  groundTruthHeightNanometers: number;
  measuredHeightNanometers: number;
  heightErrorNanometers: number;

  elasticModulusGigapascals: number;
  adhesionForceNanonewtons: number;
}

interface HeightValidationMetrics {
  rootMeanSquareErrorNanometers: number;
  meanAbsoluteErrorNanometers: number;
  correlationCoefficient: number;
  maximumTrackingErrorNanometers: number;
}

interface SurfaceMorphologyMetrics {
  arithmeticMeanHeightNanometers: number;
  rootMeanSquareHeightNanometers: number;
  maximumHeightNanometers: number;
  developedInterfacialAreaRatioPercent: number;
}

const topographyCellFixtures: TopographyCellFixture[] =
  Array.from(
    {
      length: topographyCellCount,
    },
    (_, cellIndex) => {
      const rowIndex =
        Math.floor(
          cellIndex /
            topographyGridDimension,
        );

      const columnIndex =
        cellIndex %
        topographyGridDimension;

      const normalizedXPosition =
        (columnIndex /
          (topographyGridDimension - 1)) *
          2 -
        1;

      const normalizedYPosition =
        (rowIndex /
          (topographyGridDimension - 1)) *
          2 -
        1;

      const centralFeatureContribution =
        35 *
        Math.exp(
          -2.7 *
            (
              normalizedXPosition ** 2 +
              normalizedYPosition ** 2
            ),
        );

      const surfaceTextureContribution =
        7 *
        Math.sin(
          normalizedXPosition * 4.2,
        ) *
        Math.cos(
          normalizedYPosition * 3.4,
        );

      const groundTruthHeightNanometers =
        58 +
        centralFeatureContribution +
        surfaceTextureContribution;

      const deterministicMeasurementOffsetNanometers =
        3.1 *
          Math.sin(
            rowIndex * 0.83 +
              columnIndex * 0.51,
          ) +
        1.4 *
          Math.cos(
            columnIndex * 0.37,
          );

      const measuredHeightNanometers =
        groundTruthHeightNanometers +
        deterministicMeasurementOffsetNanometers;
      
      const elasticModulusGigapascals =
        2.4 +
        1.8 *
            Math.exp(
            -2.3 *
                (
                (normalizedXPosition - 0.22) ** 2 +
                (normalizedYPosition + 0.12) ** 2
                ),
            ) +
        0.35 *
            Math.sin(
            columnIndex * 0.55,
            ) *
            Math.cos(
            rowIndex * 0.31,
            );

        const adhesionForceNanonewtons =
        1.05 +
        0.45 *
            Math.exp(
            -2.0 *
                (
                (normalizedXPosition + 0.28) ** 2 +
                (normalizedYPosition - 0.18) ** 2
                ),
            ) +
        0.18 *
            Math.cos(
            rowIndex * 0.5 +
            columnIndex * 0.37,
            );

            return {
                cellIndex,
                rowIndex,
                columnIndex,

                xPositionMicrometers:
                    (columnIndex /
                    (topographyGridDimension - 1)) *
                    5,

                yPositionMicrometers:
                    (rowIndex /
                    (topographyGridDimension - 1)) *
                    5,

                groundTruthHeightNanometers,
                measuredHeightNanometers,

                heightErrorNanometers:
                    measuredHeightNanometers -
                    groundTruthHeightNanometers,

                elasticModulusGigapascals,
                adhesionForceNanonewtons,
            };
            },
        );

    const forceTraceFixtureValues = Array.from(
    {
        length: 48,
    },
    (_, sampleIndex) =>
        4.7 +
        0.32 *
        Math.sin(
            sampleIndex * 0.46,
        ) +
        0.12 *
        Math.cos(
            sampleIndex * 0.19,
        ),
    );

    const feedbackErrorTraceFixtureValues =
    Array.from(
        {
        length: 48,
        },
        (_, sampleIndex) =>
        0.28 *
            Math.sin(
            sampleIndex * 0.63,
            ) +
        0.08 *
            Math.cos(
            sampleIndex * 0.21,
            ),
    );


    const cantileverDeflectionTraceFixtureValues =
    Array.from(
        {
        length: 48,
        },
        (_, sampleIndex) =>
        82 +
        6.5 *
            Math.sin(
            sampleIndex * 0.42,
            ) +
        2.2 *
            Math.cos(
            sampleIndex * 0.18,
            ),
    );

    const heightValidationMetrics =
        calculateHeightValidationMetrics(
            topographyCellFixtures,
    );

    const surfaceMorphologyMetrics =
        calculateSurfaceMorphologyMetrics(
            topographyCellFixtures,
        );

    const meanAbsoluteFeedbackErrorNanonewtons =
        calculateMean(
            feedbackErrorTraceFixtureValues.map(
            (feedbackErrorNanonewtons) =>
                Math.abs(
                feedbackErrorNanonewtons,
                ),
            ),
        );

    const meanElasticModulusGigapascals =
    calculateMean(
        topographyCellFixtures.map(
        (topographyCellFixture) =>
            topographyCellFixture
            .elasticModulusGigapascals,
        ),
    );

    const meanAdhesionForceNanonewtons =
    calculateMean(
        topographyCellFixtures.map(
        (topographyCellFixture) =>
            topographyCellFixture
            .adhesionForceNanonewtons,
        ),
    );


  export function ResultsScientificDataPage() {
  const [
    selectedTopographyCellIndex,
    setSelectedTopographyCellIndex,
  ] = useState(
    Math.floor(
      topographyCellCount / 2,
    ),
  );

  const selectedTopographyCell =
    topographyCellFixtures[
      selectedTopographyCellIndex
    ];

  return (
    <main className="min-h-screen bg-[#edf3f1] text-[var(--text-primary)]">
      <ResultsHeader />

      <section className="mx-auto max-w-[1700px] px-6 py-6">
        <div className="mb-5 flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-5 text-amber-900">
          <Info className="mt-0.5 h-4 w-4 shrink-0" />

          <p>
            Height-derived validation and morphology
            metrics on this page are calculated from
            deterministic frontend fixtures. Elastic
            modulus, adhesion, and cantilever
            deflection remain presentation fixtures
            until the LabClone AFM dataset is
            connected.
        </p>
        </div>

        <RunSummarySection />

        <SurfaceMorphologySection />

        <section className="mt-6 rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
          <div className="flex items-center gap-2">
            <Grid3X3 className="h-4 w-4 text-[var(--accent-strong)]" />

            <div>
              <h2 className="text-sm font-semibold">
                Topography
              </h2>

              <p className="mt-1 text-xs text-[var(--text-secondary)]">
                Compare ground truth, simulated
                measurement, and resulting height
                error.
              </p>
            </div>
          </div>

          <div className="mt-5 grid grid-cols-3 gap-5">
            <ScientificHeatmapCard
                heatmapTitle="Ground Truth"
                heatmapSubtitle="Reference surface height"
                heatmapValueType="ground-truth"
                heatmapUnit="nm"
                selectedTopographyCellIndex={
                    selectedTopographyCellIndex
                }
                onSelectedTopographyCellIndexChange={
                    setSelectedTopographyCellIndex
                }
            />

            <ScientificHeatmapCard
                heatmapTitle="Measured Height"
                heatmapSubtitle="Presentation measurement fixture"
                heatmapValueType="measured"
                heatmapUnit="nm"
                selectedTopographyCellIndex={
                    selectedTopographyCellIndex
                }
                onSelectedTopographyCellIndexChange={
                    setSelectedTopographyCellIndex
                }
            />

            <ScientificHeatmapCard
                heatmapTitle="Error"
                heatmapSubtitle="Measured minus ground truth"
                heatmapValueType="error"
                heatmapUnit="nm"
                selectedTopographyCellIndex={
                    selectedTopographyCellIndex
                }
                onSelectedTopographyCellIndexChange={
                    setSelectedTopographyCellIndex
                }
            />
          </div>
        </section>

        <NanomechanicalPropertiesSection
            selectedTopographyCellIndex={
                selectedTopographyCellIndex
            }
            onSelectedTopographyCellIndexChange={
                setSelectedTopographyCellIndex
            }
        />        

        <section className="mt-6 grid grid-cols-3 gap-6">
          <ScientificTraceCard
            traceTitle="Tip-Sample Force"
            traceSubtitle="Presentation force trace"
            traceValues={
              forceTraceFixtureValues
            }
            traceUnit="nN"
            traceColor="#13aa87"
          />

          <ScientificTraceCard
            traceTitle="Feedback Error"
            traceSubtitle="Presentation feedback trace"
            traceValues={
              feedbackErrorTraceFixtureValues
            }
            traceUnit="nN"
            traceColor="#d8902f"
          />

          <ScientificTraceCard
            traceTitle="Cantilever Deflection"
            traceSubtitle="Presentation deflection trace"
            traceValues={
                cantileverDeflectionTraceFixtureValues
            }
            traceUnit="nm"
            traceColor="#5578c7"
            />
        </section>

        <section className="mt-6 grid grid-cols-[0.75fr_1.25fr] gap-6">
          <SelectedDataContext
            selectedTopographyCell={
              selectedTopographyCell
            }
          />

          <RunDetails />
        </section>
      </section>
    </main>
  );
}

function ResultsHeader() {
  return (
    <header className="border-b border-[#343640] bg-[#20222b] text-white">
      <div className="mx-auto flex max-w-[1700px] items-center justify-between gap-5 px-6 py-4">
        <div className="flex items-center gap-5">
          <Link
            href="/run"
            aria-label="Return to experiment running view"
            title="Return to experiment running view"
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
                Scientific Results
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

          <span className="hidden rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs text-white/65 lg:inline-flex">
            AFM Contact Scan
          </span>
        </div>

        <div className="flex items-center gap-3">
          <BackendConnectionStatusBadge
            darkSurface
            />

          <button
            type="button"
            disabled
            title="Dataset export will be enabled when a real RunResult dataset is connected."
            className="hidden items-center gap-2 rounded-full border border-white/15 bg-white/5 px-4 py-2 text-xs font-semibold text-white/40 md:flex"
          >
            <Download className="h-3.5 w-3.5" />
            Export Dataset
          </button>
        </div>
      </div>
    </header>
  );
}

function RunSummarySection() {
  return (
    <section>
      <div className="flex items-center gap-2">
        <BarChart3 className="h-4 w-4 text-[var(--accent-strong)]" />

        <div>
          <h1 className="text-xl font-semibold tracking-[-0.02em]">
            Measurement Validation
          </h1>

          <p className="mt-1 text-xs text-[var(--text-secondary)]">
            Quantitative comparison of measured
            height against the known sample
            ground truth.
          </p>
        </div>
      </div>

      <div className="mt-5 grid grid-cols-5 gap-4">
        <SummaryMetricCard
          metricName="RMSE"
          metricValue={
            heightValidationMetrics
              .rootMeanSquareErrorNanometers
              .toFixed(2)
          }
          metricUnit="nm"
          metricNote="Calculated from height fixture"
        />

        <SummaryMetricCard
          metricName="MAE"
          metricValue={
            heightValidationMetrics
              .meanAbsoluteErrorNanometers
              .toFixed(2)
          }
          metricUnit="nm"
          metricNote="Calculated from height fixture"
        />

        <SummaryMetricCard
          metricName="Correlation"
          metricValue={
            heightValidationMetrics
              .correlationCoefficient
              .toFixed(3)
          }
          metricNote="Calculated from height fixture"
        />

        <SummaryMetricCard
          metricName="Maximum Tracking Error"
          metricValue={
            heightValidationMetrics
              .maximumTrackingErrorNanometers
              .toFixed(2)
          }
          metricUnit="nm"
          metricNote="Calculated from height fixture"
        />

        <SummaryMetricCard
          metricName="Mean |Feedback Error|"
          metricValue={
            meanAbsoluteFeedbackErrorNanonewtons
              .toFixed(3)
          }
          metricUnit="nN"
          metricNote="Calculated from trace fixture"
        />
      </div>
    </section>
  );
}

function SurfaceMorphologySection() {
  return (
    <section className="mt-6">
      <div>
        <h2 className="text-sm font-semibold">
          Surface Morphology
        </h2>

        <p className="mt-1 text-xs text-[var(--text-secondary)]">
          Areal surface parameters calculated
          from the measured height fixture.
        </p>
      </div>

      <div className="mt-4 grid grid-cols-4 gap-4">
        <SummaryMetricCard
          metricName="Sa"
          metricValue={
            surfaceMorphologyMetrics
              .arithmeticMeanHeightNanometers
              .toFixed(2)
          }
          metricUnit="nm"
          metricNote="Arithmetic mean height"
        />

        <SummaryMetricCard
          metricName="Sq"
          metricValue={
            surfaceMorphologyMetrics
              .rootMeanSquareHeightNanometers
              .toFixed(2)
          }
          metricUnit="nm"
          metricNote="Root mean square height"
        />

        <SummaryMetricCard
          metricName="Sz"
          metricValue={
            surfaceMorphologyMetrics
              .maximumHeightNanometers
              .toFixed(2)
          }
          metricUnit="nm"
          metricNote="Maximum surface height range"
        />

        <SummaryMetricCard
          metricName="Sdr"
          metricValue={
            surfaceMorphologyMetrics
              .developedInterfacialAreaRatioPercent
              .toFixed(3)
          }
          metricUnit="%"
          metricNote="Developed interfacial area ratio"
        />
      </div>
    </section>
  );
}

function NanomechanicalPropertiesSection({
  selectedTopographyCellIndex,
  onSelectedTopographyCellIndexChange,
}: {
  selectedTopographyCellIndex: number;
  onSelectedTopographyCellIndexChange: (
    selectedTopographyCellIndex: number,
  ) => void;
}) {
  return (
    <section className="mt-6 rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
      <div className="flex items-start justify-between gap-6">
        <div>
          <h2 className="text-sm font-semibold">
            Nanomechanical Properties
          </h2>

          <p className="mt-1 text-xs text-[var(--text-secondary)]">
            Presentation fixtures awaiting the
            AFM capability modulus and adhesion
            channels.
          </p>
        </div>

        <div className="flex gap-3">
          <NanomechanicalSummaryBadge
            metricName="Mean modulus"
            metricValue={`${meanElasticModulusGigapascals.toFixed(2)} GPa`}
          />

          <NanomechanicalSummaryBadge
            metricName="Mean adhesion"
            metricValue={`${meanAdhesionForceNanonewtons.toFixed(2)} nN`}
          />
        </div>
      </div>

      <div className="mt-5 grid grid-cols-2 gap-5">
        <ScientificHeatmapCard
          heatmapTitle="Elastic Modulus"
          heatmapSubtitle="Presentation nanomechanical fixture"
          heatmapValueType="elastic-modulus"
          heatmapUnit="GPa"
          selectedTopographyCellIndex={
            selectedTopographyCellIndex
          }
          onSelectedTopographyCellIndexChange={
            onSelectedTopographyCellIndexChange
          }
        />

        <ScientificHeatmapCard
          heatmapTitle="Adhesion"
          heatmapSubtitle="Presentation pull-off force fixture"
          heatmapValueType="adhesion"
          heatmapUnit="nN"
          selectedTopographyCellIndex={
            selectedTopographyCellIndex
          }
          onSelectedTopographyCellIndexChange={
            onSelectedTopographyCellIndexChange
          }
        />
      </div>
    </section>
  );
}

function NanomechanicalSummaryBadge({
  metricName,
  metricValue,
}: {
  metricName: string;
  metricValue: string;
}) {
  return (
    <div className="rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] px-4 py-3">
      <p className="text-[9px] font-semibold uppercase tracking-[0.12em] text-[var(--text-tertiary)]">
        {metricName}
      </p>

      <p className="mt-1 text-sm font-semibold">
        {metricValue}
      </p>
    </div>
  );
}

function SummaryMetricCard({
  metricName,
  metricValue,
  metricUnit,
  metricNote,
}: {
  metricName: string;
  metricValue: string;
  metricUnit?: string;
  metricNote: string;
}) {
  return (
    <article className="rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
      <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
        {metricName}
      </p>

      <div className="mt-4 flex items-baseline gap-2">
        <span className="text-3xl font-semibold tracking-[-0.04em]">
          {metricValue}
        </span>

        {metricUnit ? (
          <span className="text-sm text-[var(--text-secondary)]">
            {metricUnit}
          </span>
        ) : null}
      </div>

      <p className="mt-3 text-[10px] text-[var(--text-tertiary)]">
        {metricNote}
      </p>
    </article>
  );
}

type HeatmapValueType =
  | "ground-truth"
  | "measured"
  | "error"
  | "elastic-modulus"
  | "adhesion";

function ScientificHeatmapCard({
  heatmapTitle,
  heatmapSubtitle,
  heatmapUnit,
  heatmapValueType,
  selectedTopographyCellIndex,
  onSelectedTopographyCellIndexChange,
}: {
  heatmapTitle: string;
  heatmapUnit: string;
  heatmapSubtitle: string;
  heatmapValueType: HeatmapValueType;
  selectedTopographyCellIndex: number;
  onSelectedTopographyCellIndexChange: (
    selectedTopographyCellIndex: number,
  ) => void;
}) {
  return (
    <article className="rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] p-4">
      <div>
        <h3 className="text-sm font-semibold">
          {heatmapTitle}
        </h3>

        <p className="mt-1 text-[10px] text-[var(--text-tertiary)]">
          {heatmapSubtitle}
        </p>
      </div>

      <div
        className="mt-4 grid aspect-square overflow-hidden rounded-lg border border-[var(--panel-border)] bg-white"
        style={{
          gridTemplateColumns: `repeat(${topographyGridDimension}, minmax(0, 1fr))`,
        }}
      >
        {topographyCellFixtures.map(
          (topographyCellFixture) => {
            const displayedValue =
              getDisplayedHeatmapValue(
                topographyCellFixture,
                heatmapValueType,
              );

            const isTopographyCellSelected =
              topographyCellFixture.cellIndex ===
              selectedTopographyCellIndex;

            return (
              <button
                key={
                  topographyCellFixture.cellIndex
                }
                type="button"
                aria-label={`Select row ${topographyCellFixture.rowIndex}, column ${topographyCellFixture.columnIndex}`}
                title={`${displayedValue.toFixed(2)} ${heatmapUnit}`}
                onClick={() => {
                  onSelectedTopographyCellIndexChange(
                    topographyCellFixture.cellIndex,
                  );
                }}
                className={
                  isTopographyCellSelected
                    ? "relative z-10 outline outline-2 outline-offset-[-2px] outline-[#17201d]"
                    : ""
                }
                style={{
                  backgroundColor:
                    getHeatmapCellColor(
                      displayedValue,
                      heatmapValueType,
                    ),
                }}
              />
            );
          },
        )}
      </div>

      <div className="mt-3 flex items-center justify-between text-[10px] text-[var(--text-tertiary)]">
        <span>0 µm</span>
        <span>{heatmapUnit}</span>
        <span>5 µm</span>
      </div>
    </article>
  );
}

function getDisplayedHeatmapValue(
  topographyCellFixture: TopographyCellFixture,
  heatmapValueType: HeatmapValueType,
) {
  if (
    heatmapValueType ===
    "ground-truth"
  ) {
    return topographyCellFixture
      .groundTruthHeightNanometers;
  }

  if (
    heatmapValueType ===
    "measured"
  ) {
    return topographyCellFixture
      .measuredHeightNanometers;
  }

  if (
    heatmapValueType ===
    "elastic-modulus"
  ) {
    return topographyCellFixture
      .elasticModulusGigapascals;
  }

  if (
    heatmapValueType ===
    "adhesion"
  ) {
    return topographyCellFixture
      .adhesionForceNanonewtons;
  }

  return topographyCellFixture
    .heightErrorNanometers;
}

function getHeatmapCellColor(
  displayedValue: number,
  heatmapValueType: HeatmapValueType,
) {
  if (
    heatmapValueType ===
    "error"
  ) {
    const maximumAbsoluteErrorNanometers =
      5;

    const normalizedErrorMagnitude =
      Math.min(
        Math.abs(displayedValue) /
          maximumAbsoluteErrorNanometers,
        1,
      );

    if (displayedValue >= 0) {
      return `hsl(30 72% ${
        92 -
        normalizedErrorMagnitude * 48
      }%)`;
    }

    return `hsl(205 65% ${
      92 -
      normalizedErrorMagnitude * 45
    }%)`;
  }

  if (
    heatmapValueType ===
    "elastic-modulus"
  ) {
    const normalizedElasticModulus =
      Math.max(
        0,
        Math.min(
          1,
          (displayedValue - 2.0) /
            2.5,
        ),
      );

    return `hsl(${
      235 -
      normalizedElasticModulus * 55
    } 55% ${
      90 -
      normalizedElasticModulus * 48
    }%)`;
  }

  if (
    heatmapValueType ===
    "adhesion"
  ) {
    const normalizedAdhesion =
      Math.max(
        0,
        Math.min(
          1,
          (displayedValue - 0.8) /
            1.0,
        ),
      );

    return `hsl(${
      55 -
      normalizedAdhesion * 35
    } 70% ${
      91 -
      normalizedAdhesion * 48
    }%)`;
  }

  const minimumHeightNanometers = 45;
  const maximumHeightNanometers = 100;

  const normalizedHeight =
    Math.max(
      0,
      Math.min(
        1,
        (displayedValue -
          minimumHeightNanometers) /
          (
            maximumHeightNanometers -
            minimumHeightNanometers
          ),
      ),
    );

  return `hsl(${
    188 -
    normalizedHeight * 32
  } 58% ${
    88 -
    normalizedHeight * 46
  }%)`;
}

function ScientificTraceCard({
  traceTitle,
  traceSubtitle,
  traceValues,
  traceUnit,
  traceColor,
}: {
  traceTitle: string;
  traceSubtitle: string;
  traceValues: number[];
  traceUnit: string;
  traceColor: string;
}) {
  const minimumTraceValue =
    Math.min(...traceValues);

  const maximumTraceValue =
    Math.max(...traceValues);

  const traceValueRange =
    maximumTraceValue -
      minimumTraceValue || 1;

  const tracePolylinePoints =
    traceValues
      .map(
        (
          traceValue,
          traceValueIndex,
        ) => {
          const xCoordinate =
            38 +
            (traceValueIndex /
              (traceValues.length - 1)) *
              562;

          const yCoordinate =
            188 -
            ((traceValue -
              minimumTraceValue) /
              traceValueRange) *
              140;

          return `${xCoordinate},${yCoordinate}`;
        },
      )
      .join(" ");

  return (
    <article className="rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
      <div>
        <h2 className="text-sm font-semibold">
          {traceTitle}
        </h2>

        <p className="mt-1 text-xs text-[var(--text-secondary)]">
          {traceSubtitle}
        </p>
      </div>

      <div className="mt-5 overflow-hidden rounded-xl border border-[var(--panel-border)] bg-[#fbfcfc]">
        <svg
          viewBox="0 0 640 220"
          role="img"
          aria-label={`${traceTitle} presentation trace`}
          className="w-full"
        >
          {[48, 83, 118, 153, 188].map(
            (gridLineYCoordinate) => (
              <line
                key={
                  gridLineYCoordinate
                }
                x1="38"
                x2="600"
                y1={
                  gridLineYCoordinate
                }
                y2={
                  gridLineYCoordinate
                }
                stroke="#e1e8e5"
                strokeWidth="1"
              />
            ),
          )}

          <line
            x1="38"
            x2="38"
            y1="40"
            y2="188"
            stroke="#b8c5c1"
            strokeWidth="1"
          />

          <line
            x1="38"
            x2="600"
            y1="188"
            y2="188"
            stroke="#b8c5c1"
            strokeWidth="1"
          />

          <polyline
            points={
              tracePolylinePoints
            }
            fill="none"
            stroke={traceColor}
            strokeWidth="3"
            strokeLinejoin="round"
            strokeLinecap="round"
          />

          <text
            x="42"
            y="28"
            fontSize="10"
            fill="#74827d"
          >
            {maximumTraceValue.toFixed(
              2,
            )}{" "}
            {traceUnit}
          </text>

          <text
            x="42"
            y="208"
            fontSize="10"
            fill="#74827d"
          >
            Scan progression
          </text>
        </svg>
      </div>
    </article>
  );
}

function SelectedDataContext({
  selectedTopographyCell,
}: {
  selectedTopographyCell: TopographyCellFixture;
}) {
  return (
    <section className="rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
      <div className="flex items-center gap-2">
        <Database className="h-4 w-4 text-[var(--accent-strong)]" />

        <div>
          <h2 className="text-sm font-semibold">
            Selected Data Context
          </h2>

          <p className="mt-1 text-xs text-[var(--text-secondary)]">
            Select any topography cell to
            inspect its local values.
          </p>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-2 gap-x-6 gap-y-5">
        <DataContextValue
          valueName="X"
          value={`${selectedTopographyCell.xPositionMicrometers.toFixed(2)} µm`}
        />

        <DataContextValue
          valueName="Y"
          value={`${selectedTopographyCell.yPositionMicrometers.toFixed(2)} µm`}
        />

        <DataContextValue
          valueName="Ground Truth"
          value={`${selectedTopographyCell.groundTruthHeightNanometers.toFixed(2)} nm`}
        />

        <DataContextValue
          valueName="Measured Height"
          value={`${selectedTopographyCell.measuredHeightNanometers.toFixed(2)} nm`}
        />

        <DataContextValue
          valueName="Height Error"
          value={`${selectedTopographyCell.heightErrorNanometers.toFixed(2)} nm`}
        />

        <DataContextValue
            valueName="Elastic Modulus"
            value={`${selectedTopographyCell.elasticModulusGigapascals.toFixed(2)} GPa`}
        />

            <DataContextValue
            valueName="Adhesion"
            value={`${selectedTopographyCell.adhesionForceNanonewtons.toFixed(2)} nN`}
        />
        <DataContextValue
          valueName="Source"
          value="Presentation fixture"
        />
      </div>
    </section>
  );
}

function DataContextValue({
  valueName,
  value,
}: {
  valueName: string;
  value: string;
}) {
  return (
    <div>
      <p className="text-[10px] font-semibold uppercase tracking-[0.13em] text-[var(--text-tertiary)]">
        {valueName}
      </p>

      <p className="mt-1.5 text-sm font-medium">
        {value}
      </p>
    </div>
  );
}

function RunDetails() {
  return (
    <section className="rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
      <details open>
        <summary className="cursor-pointer list-none">
          <div className="flex items-center justify-between gap-4">
            <div>
              <h2 className="text-sm font-semibold">
                Run Details
              </h2>

              <p className="mt-1 text-xs text-[var(--text-secondary)]">
                Experiment configuration,
                model metadata, and provenance.
              </p>
            </div>

            <span className="text-xs font-medium text-[var(--accent-strong)]">
              Details
            </span>
          </div>
        </summary>

        <div className="mt-6 grid grid-cols-4 gap-x-8 gap-y-6 border-t border-[var(--panel-border)] pt-6">
          <RunDetailValue
            detailName="Scan"
            detailValue="5 × 5 µm"
          />

          <RunDetailValue
            detailName="Resolution"
            detailValue="128 × 128"
          />

          <RunDetailValue
            detailName="Scan Speed"
            detailValue="20 µm/s"
          />

          <RunDetailValue
            detailName="Force Setpoint"
            detailValue="5 nN"
          />

          <RunDetailValue
            detailName="PID"
            detailValue="0.80 / 0.15 / 0.02"
          />

          <RunDetailValue
            detailName="Component"
            detailValue="EDU-AFM1 preview"
          />

          <RunDetailValue
            detailName="Physics Model"
            detailValue="Not connected"
          />

          <RunDetailValue
            detailName="Run Source"
            detailValue="Frontend fixture"
          />

          <RunDetailValue
            detailName="Dataset"
            detailValue="No backend dataset"
          />

          <RunDetailValue
            detailName="Run ID"
            detailValue="run_0007"
          />

          <RunDetailValue
            detailName="Capability"
            detailValue="AFM preview"
          />

          <RunDetailValue
            detailName="Provenance"
            detailValue="Presentation only"
          />
        </div>
      </details>
    </section>
  );
}

function RunDetailValue({
  detailName,
  detailValue,
}: {
  detailName: string;
  detailValue: string;
}) {
  return (
    <div>
      <p className="text-[10px] font-semibold uppercase tracking-[0.13em] text-[var(--text-tertiary)]">
        {detailName}
      </p>

      <p className="mt-1.5 text-xs font-medium">
        {detailValue}
      </p>
    </div>
  );
}

function calculateMean(
  numericValues: number[],
) {
  if (numericValues.length === 0) {
    return 0;
  }

  return (
    numericValues.reduce(
      (
        accumulatedValue,
        numericValue,
      ) =>
        accumulatedValue +
        numericValue,
      0,
    ) /
    numericValues.length
  );
}

function calculateHeightValidationMetrics(
  topographyCells: TopographyCellFixture[],
): HeightValidationMetrics {
  const heightErrorsNanometers =
    topographyCells.map(
      (topographyCell) =>
        topographyCell.heightErrorNanometers,
    );

  const groundTruthHeightsNanometers =
    topographyCells.map(
      (topographyCell) =>
        topographyCell
          .groundTruthHeightNanometers,
    );

  const measuredHeightsNanometers =
    topographyCells.map(
      (topographyCell) =>
        topographyCell
          .measuredHeightNanometers,
    );

  const meanSquaredError =
    calculateMean(
      heightErrorsNanometers.map(
        (heightErrorNanometers) =>
          heightErrorNanometers ** 2,
      ),
    );

  const meanAbsoluteErrorNanometers =
    calculateMean(
      heightErrorsNanometers.map(
        (heightErrorNanometers) =>
          Math.abs(
            heightErrorNanometers,
          ),
      ),
    );

  const maximumTrackingErrorNanometers =
    Math.max(
      ...heightErrorsNanometers.map(
        (heightErrorNanometers) =>
          Math.abs(
            heightErrorNanometers,
          ),
      ),
    );

  return {
    rootMeanSquareErrorNanometers:
      Math.sqrt(
        meanSquaredError,
      ),

    meanAbsoluteErrorNanometers,

    correlationCoefficient:
      calculatePearsonCorrelation(
        groundTruthHeightsNanometers,
        measuredHeightsNanometers,
      ),

    maximumTrackingErrorNanometers,
  };
}

function calculatePearsonCorrelation(
  firstNumericSeries: number[],
  secondNumericSeries: number[],
) {
  if (
    firstNumericSeries.length === 0 ||
    firstNumericSeries.length !==
      secondNumericSeries.length
  ) {
    return 0;
  }

  const firstSeriesMean =
    calculateMean(
      firstNumericSeries,
    );

  const secondSeriesMean =
    calculateMean(
      secondNumericSeries,
    );

  let covarianceNumerator = 0;
  let firstVarianceSum = 0;
  let secondVarianceSum = 0;

  firstNumericSeries.forEach(
    (
      firstSeriesValue,
      seriesValueIndex,
    ) => {
      const firstDeviation =
        firstSeriesValue -
        firstSeriesMean;

      const secondDeviation =
        secondNumericSeries[
          seriesValueIndex
        ] -
        secondSeriesMean;

      covarianceNumerator +=
        firstDeviation *
        secondDeviation;

      firstVarianceSum +=
        firstDeviation ** 2;

      secondVarianceSum +=
        secondDeviation ** 2;
    },
  );

  const correlationDenominator =
    Math.sqrt(
      firstVarianceSum *
        secondVarianceSum,
    );

  if (
    correlationDenominator === 0
  ) {
    return 0;
  }

  return (
    covarianceNumerator /
    correlationDenominator
  );
}

function calculateSurfaceMorphologyMetrics(
  topographyCells: TopographyCellFixture[],
): SurfaceMorphologyMetrics {
  const measuredHeightsNanometers =
    topographyCells.map(
      (topographyCell) =>
        topographyCell
          .measuredHeightNanometers,
    );

  const meanHeightNanometers =
    calculateMean(
      measuredHeightsNanometers,
    );

  const centeredHeightValuesNanometers =
    measuredHeightsNanometers.map(
      (measuredHeightNanometers) =>
        measuredHeightNanometers -
        meanHeightNanometers,
    );

  const arithmeticMeanHeightNanometers =
    calculateMean(
      centeredHeightValuesNanometers.map(
        (
          centeredHeightNanometers,
        ) =>
          Math.abs(
            centeredHeightNanometers,
          ),
      ),
    );

  const rootMeanSquareHeightNanometers =
    Math.sqrt(
      calculateMean(
        centeredHeightValuesNanometers.map(
          (
            centeredHeightNanometers,
          ) =>
            centeredHeightNanometers ** 2,
        ),
      ),
    );

  const maximumHeightNanometers =
    Math.max(
      ...measuredHeightsNanometers,
    ) -
    Math.min(
      ...measuredHeightsNanometers,
    );

  return {
    arithmeticMeanHeightNanometers,
    rootMeanSquareHeightNanometers,
    maximumHeightNanometers,

    developedInterfacialAreaRatioPercent:
      calculateDevelopedInterfacialAreaRatioPercent(
        topographyCells,
      ),
  };
}

interface SurfaceCoordinatePoint {
  xMicrometers: number;
  yMicrometers: number;
  zMicrometers: number;
}

function calculateDevelopedInterfacialAreaRatioPercent(
  topographyCells: TopographyCellFixture[],
) {
  const horizontalSpacingMicrometers =
    5 /
    (topographyGridDimension - 1);

  const verticalSpacingMicrometers =
    5 /
    (topographyGridDimension - 1);

  let developedSurfaceAreaSquareMicrometers =
    0;

  for (
    let rowIndex = 0;
    rowIndex <
    topographyGridDimension - 1;
    rowIndex += 1
  ) {
    for (
      let columnIndex = 0;
      columnIndex <
      topographyGridDimension - 1;
      columnIndex += 1
    ) {
      const upperLeftCell =
        topographyCells[
          rowIndex *
            topographyGridDimension +
          columnIndex
        ];

      const upperRightCell =
        topographyCells[
          rowIndex *
            topographyGridDimension +
          columnIndex +
          1
        ];

      const lowerLeftCell =
        topographyCells[
          (rowIndex + 1) *
            topographyGridDimension +
          columnIndex
        ];

      const lowerRightCell =
        topographyCells[
          (rowIndex + 1) *
            topographyGridDimension +
          columnIndex +
          1
        ];

      const upperLeftPoint =
        createSurfaceCoordinatePoint(
          upperLeftCell,
        );

      const upperRightPoint =
        createSurfaceCoordinatePoint(
          upperRightCell,
        );

      const lowerLeftPoint =
        createSurfaceCoordinatePoint(
          lowerLeftCell,
        );

      const lowerRightPoint =
        createSurfaceCoordinatePoint(
          lowerRightCell,
        );

      developedSurfaceAreaSquareMicrometers +=
        calculateTriangleArea(
          upperLeftPoint,
          upperRightPoint,
          lowerRightPoint,
        );

      developedSurfaceAreaSquareMicrometers +=
        calculateTriangleArea(
          upperLeftPoint,
          lowerRightPoint,
          lowerLeftPoint,
        );
    }
  }

  const projectedSurfaceAreaSquareMicrometers =
    (
      topographyGridDimension -
      1
    ) *
    (
      topographyGridDimension -
      1
    ) *
    horizontalSpacingMicrometers *
    verticalSpacingMicrometers;

  return (
    (
      developedSurfaceAreaSquareMicrometers /
        projectedSurfaceAreaSquareMicrometers -
      1
    ) *
    100
  );
}

function createSurfaceCoordinatePoint(
  topographyCell: TopographyCellFixture,
): SurfaceCoordinatePoint {
  return {
    xMicrometers:
      topographyCell
        .xPositionMicrometers,

    yMicrometers:
      topographyCell
        .yPositionMicrometers,

    zMicrometers:
      topographyCell
        .measuredHeightNanometers /
      1000,
  };
}

function calculateTriangleArea(
  firstPoint: SurfaceCoordinatePoint,
  secondPoint: SurfaceCoordinatePoint,
  thirdPoint: SurfaceCoordinatePoint,
) {
  const firstEdgeX =
    secondPoint.xMicrometers -
    firstPoint.xMicrometers;

  const firstEdgeY =
    secondPoint.yMicrometers -
    firstPoint.yMicrometers;

  const firstEdgeZ =
    secondPoint.zMicrometers -
    firstPoint.zMicrometers;

  const secondEdgeX =
    thirdPoint.xMicrometers -
    firstPoint.xMicrometers;

  const secondEdgeY =
    thirdPoint.yMicrometers -
    firstPoint.yMicrometers;

  const secondEdgeZ =
    thirdPoint.zMicrometers -
    firstPoint.zMicrometers;

  const crossProductX =
    firstEdgeY *
      secondEdgeZ -
    firstEdgeZ *
      secondEdgeY;

  const crossProductY =
    firstEdgeZ *
      secondEdgeX -
    firstEdgeX *
      secondEdgeZ;

  const crossProductZ =
    firstEdgeX *
      secondEdgeY -
    firstEdgeY *
      secondEdgeX;

  return (
    0.5 *
    Math.sqrt(
      crossProductX ** 2 +
      crossProductY ** 2 +
      crossProductZ ** 2,
    )
  );
}