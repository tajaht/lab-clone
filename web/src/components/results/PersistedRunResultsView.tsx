"use client";

import {
  Activity,
  ArrowLeft,
  BarChart3,
  CircuitBoard,
  Database,
  Grid3X3,
  Info,
  LoaderCircle,
} from "lucide-react";
import Link from "next/link";
import {
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import { BackendConnectionStatusBadge } from "@/components/status/BackendConnectionStatusBadge";
import {
  fetchRunDataset,
  fetchRunSummary,
} from "@/lib/api/labCloneApiClient";
import type {
  RunDatasetResponse,
  RunSummaryResponse,
} from "@/lib/api/contracts";
import {
  buildPersistedAFMRunPresentation,
  type PersistedAFMRunPresentation,
  type PersistedAFMTopographyCell,
} from "@/lib/results/buildPersistedAFMRunPresentation";

import { LiteratureConstrainedAFMReferenceSection } from "@/components/results/LiteratureConstrainedAFMReferenceSection";


interface PersistedRunResultsViewProps {
  runIdentifier: string;
}


interface LoadedPersistedRun {
  runSummary: RunSummaryResponse;
  runDataset: RunDatasetResponse;
}


type HeatmapChannel =
  | "true-height"
  | "measured-height"
  | "height-error"
  | "elastic-modulus"
  | "adhesion-energy";


export function PersistedRunResultsView({
  runIdentifier,
}: PersistedRunResultsViewProps) {
  const [
    loadedPersistedRun,
    setLoadedPersistedRun,
  ] = useState<LoadedPersistedRun | null>(
    null,
  );

  const [
    persistedRunLoadingError,
    setPersistedRunLoadingError,
  ] = useState<string | null>(
    null,
  );

  const [
    selectedTopographyCellIndex,
    setSelectedTopographyCellIndex,
    ] = useState<number | null>(
    null,
    );

  useEffect(() => {
    let isComponentMounted = true;

    async function loadPersistedRun() {
      try {
        const [
          runSummary,
          runDataset,
        ] = await Promise.all([
          fetchRunSummary(
            runIdentifier,
          ),
          fetchRunDataset(
            runIdentifier,
          ),
        ]);

        if (!isComponentMounted) {
          return;
        }

        setLoadedPersistedRun({
          runSummary,
          runDataset,
        });
      } catch (
        persistedRunLoadFailure
      ) {
        if (!isComponentMounted) {
          return;
        }

        setPersistedRunLoadingError(
          persistedRunLoadFailure
            instanceof Error
            ? persistedRunLoadFailure.message
            : (
                "Unable to load the "
                + "persisted LabClone run."
              ),
        );
      }
    }

    void loadPersistedRun();

    return () => {
      isComponentMounted = false;
    };
  }, [runIdentifier]);

  const persistedRunPresentation =
    useMemo(
      () => {
        if (!loadedPersistedRun) {
          return null;
        }

        return (
          buildPersistedAFMRunPresentation(
            loadedPersistedRun
              .runSummary,

            loadedPersistedRun
              .runDataset,
          )
        );
      },
      [loadedPersistedRun],
    );

  if (persistedRunLoadingError) {
    return (
      <PersistedRunErrorView
        errorMessage={
          persistedRunLoadingError
        }
      />
    );
  }

  if (!persistedRunPresentation) {
    return (
        <PersistedRunLoadingView />
    );
    }

    const effectiveSelectedTopographyCellIndex =
    selectedTopographyCellIndex
    ?? Math.floor(
        persistedRunPresentation
        .topographyCells.length
        / 2,
    );

    const selectedTopographyCell =
    persistedRunPresentation
        .topographyCells[
        effectiveSelectedTopographyCellIndex
        ]
    ?? persistedRunPresentation
        .topographyCells[0];

  return (
    <main className="min-h-screen bg-[#edf3f1] text-[var(--text-primary)]">
      <PersistedResultsHeader
        persistedRunPresentation={
          persistedRunPresentation
        }
      />

      <section className="mx-auto max-w-[1700px] px-6 py-6">
        <div className="mb-5 flex items-start gap-3 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-xs leading-5 text-emerald-900">
          <Info className="mt-0.5 h-4 w-4 shrink-0" />

          <p>
            This dashboard is populated from a
            persisted LabClone AFM run. Scientific
            measurement channels come from Track C;
            HWM003 apparatus-position channels come
            from the Track A runtime replay.
          </p>
        </div>

        <MeasurementValidationSection
          persistedRunPresentation={
            persistedRunPresentation
          }
        />

        <SurfaceMorphologySection
          persistedRunPresentation={
            persistedRunPresentation
          }
        />

        <TopographySection
          persistedRunPresentation={
            persistedRunPresentation
          }
          selectedTopographyCellIndex={
            effectiveSelectedTopographyCellIndex
            }
          onSelectedTopographyCellIndexChange={
            setSelectedTopographyCellIndex
          }
        />

        <NanomechanicalPropertiesSection
          persistedRunPresentation={
            persistedRunPresentation
          }
          selectedTopographyCellIndex={
            effectiveSelectedTopographyCellIndex
            }
          onSelectedTopographyCellIndexChange={
            setSelectedTopographyCellIndex
          }
        />

        <LiteratureConstrainedAFMReferenceSection />

        <ScientificSignalsSection
          persistedRunPresentation={
            persistedRunPresentation
          }
        />

        <section className="mt-6 grid grid-cols-[0.85fr_1.15fr] gap-6">
          <SelectedDataContext
            selectedTopographyCell={
              selectedTopographyCell
            }
          />

          <RunDetails
            persistedRunPresentation={
              persistedRunPresentation
            }
          />
        </section>
      </section>
    </main>
  );
}


function PersistedResultsHeader({
  persistedRunPresentation,
}: {
  persistedRunPresentation:
    PersistedAFMRunPresentation;
}) {
  return (
    <header className="border-b border-[#343640] bg-[#20222b] text-white">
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
              {
                persistedRunPresentation
                  .runIdentifier
              }
            </p>
          </div>

          <span className="hidden rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs text-white/65 lg:inline-flex">
            AFM Contact Scan
          </span>
        </div>

        <BackendConnectionStatusBadge
          darkSurface
        />
      </div>
    </header>
  );
}


function MeasurementValidationSection({
  persistedRunPresentation,
}: {
  persistedRunPresentation:
    PersistedAFMRunPresentation;
}) {
  const validationMetrics =
    persistedRunPresentation
      .validationMetrics;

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
            row-relative height against the known
            sample ground truth.
          </p>
        </div>
      </div>

      <div className="mt-5 grid grid-cols-5 gap-4">
        <SummaryMetricCard
          metricName="RMSE"
          metricValue={
            validationMetrics
              .rowRelativeHeightRootMeanSquareErrorNanometers
              .toFixed(3)
          }
          metricUnit="nm"
          metricNote="Persisted Track C metric"
        />

        <SummaryMetricCard
          metricName="MAE"
          metricValue={
            validationMetrics
              .rowRelativeHeightMeanAbsoluteErrorNanometers
              .toFixed(3)
          }
          metricUnit="nm"
          metricNote="Persisted Track C metric"
        />

        <SummaryMetricCard
          metricName="Correlation"
          metricValue={
            validationMetrics
              .correlationCoefficient
              .toFixed(4)
          }
          metricNote="Calculated from persisted raster"
        />

        <SummaryMetricCard
          metricName="Maximum Tracking Error"
          metricValue={
            validationMetrics
              .maximumTrackingErrorNanometers
              .toFixed(3)
          }
          metricUnit="nm"
          metricNote="Calculated from persisted raster"
        />

        <SummaryMetricCard
          metricName="Mean |Feedback Error|"
          metricValue={
            validationMetrics
              .meanAbsoluteFeedbackErrorNanonewtons
              .toFixed(3)
          }
          metricUnit="nN"
          metricNote="Persisted Track C metric"
        />
      </div>
    </section>
  );
}


function SurfaceMorphologySection({
  persistedRunPresentation,
}: {
  persistedRunPresentation:
    PersistedAFMRunPresentation;
}) {
  const morphologyMetrics =
    persistedRunPresentation
      .surfaceMorphologyMetrics;

  return (
    <section className="mt-6">
      <div>
        <h2 className="text-sm font-semibold">
          Surface Morphology
        </h2>

        <p className="mt-1 text-xs text-[var(--text-secondary)]">
          Areal parameters calculated from the
          persisted measured row-relative height
          raster.
        </p>
      </div>

      <div className="mt-4 grid grid-cols-4 gap-4">
        <SummaryMetricCard
          metricName="Sa"
          metricValue={
            morphologyMetrics
              .arithmeticMeanHeightNanometers
              .toFixed(3)
          }
          metricUnit="nm"
          metricNote="Arithmetic mean height"
        />

        <SummaryMetricCard
          metricName="Sq"
          metricValue={
            morphologyMetrics
              .rootMeanSquareHeightNanometers
              .toFixed(3)
          }
          metricUnit="nm"
          metricNote="Root mean square height"
        />

        <SummaryMetricCard
          metricName="Sz"
          metricValue={
            morphologyMetrics
              .maximumHeightRangeNanometers
              .toFixed(3)
          }
          metricUnit="nm"
          metricNote="Maximum height range"
        />

        <SummaryMetricCard
          metricName="Sdr"
          metricValue={
            morphologyMetrics
              .developedInterfacialAreaRatioPercent
              .toFixed(5)
          }
          metricUnit="%"
          metricNote="Developed interfacial area ratio"
        />
      </div>
    </section>
  );
}


function TopographySection({
  persistedRunPresentation,
  selectedTopographyCellIndex,
  onSelectedTopographyCellIndexChange,
}: {
  persistedRunPresentation:
    PersistedAFMRunPresentation;

  selectedTopographyCellIndex: number;

  onSelectedTopographyCellIndexChange: (
    selectedTopographyCellIndex: number,
  ) => void;
}) {
  return (
    <section className="mt-6 rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
      <div className="flex items-center gap-2">
        <Grid3X3 className="h-4 w-4 text-[var(--accent-strong)]" />

        <div>
          <h2 className="text-sm font-semibold">
            Topography
          </h2>

          <p className="mt-1 text-xs text-[var(--text-secondary)]">
            Real Track C row-relative ground truth,
            measured height, and height error.
          </p>
        </div>
      </div>

      <div className="mt-5 grid grid-cols-3 gap-5">
        <PersistedScientificHeatmapCard
          heatmapTitle="Ground Truth"
          heatmapSubtitle="True row-relative surface height"
          heatmapChannel="true-height"
          heatmapUnit="nm"
          persistedRunPresentation={
            persistedRunPresentation
          }
          selectedTopographyCellIndex={
            selectedTopographyCellIndex
          }
          onSelectedTopographyCellIndexChange={
            onSelectedTopographyCellIndexChange
          }
        />

        <PersistedScientificHeatmapCard
          heatmapTitle="Measured Height"
          heatmapSubtitle="Scanner-derived row-relative height"
          heatmapChannel="measured-height"
          heatmapUnit="nm"
          persistedRunPresentation={
            persistedRunPresentation
          }
          selectedTopographyCellIndex={
            selectedTopographyCellIndex
          }
          onSelectedTopographyCellIndexChange={
            onSelectedTopographyCellIndexChange
          }
        />

        <PersistedScientificHeatmapCard
          heatmapTitle="Error"
          heatmapSubtitle="Measured minus ground truth"
          heatmapChannel="height-error"
          heatmapUnit="nm"
          persistedRunPresentation={
            persistedRunPresentation
          }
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


function NanomechanicalPropertiesSection({
  persistedRunPresentation,
  selectedTopographyCellIndex,
  onSelectedTopographyCellIndexChange,
}: {
  persistedRunPresentation:
    PersistedAFMRunPresentation;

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
            Effective Hertz modulus is a real
            scientific output. Adhesion energy is
            shown as a sample input parameter and is
            not currently used by the Hertz-only
            interaction model.
          </p>
        </div>

        <div className="flex gap-3">
          <NanomechanicalSummaryBadge
            metricName="Mean modulus"
            metricValue={`${persistedRunPresentation.meanEffectiveElasticModulusGigapascals.toFixed(3)} GPa`}
          />

          {/* <NanomechanicalSummaryBadge
            metricName="Mean adhesion energy"
            metricValue={`${persistedRunPresentation.meanAdhesionEnergyJoulesPerSquareMeter.toFixed(3)} J/m²`}
          /> */}
        </div>
      </div>

      <div className="mt-10 grid grid-cols-2 gap-5">
        <PersistedScientificHeatmapCard
          heatmapTitle="Effective Elastic Modulus"
          heatmapSubtitle="Effective Hertz contact modulus"
          heatmapChannel="elastic-modulus"
          heatmapUnit="GPa"
          persistedRunPresentation={
            persistedRunPresentation
          }
          selectedTopographyCellIndex={
            selectedTopographyCellIndex
          }
          onSelectedTopographyCellIndexChange={
            onSelectedTopographyCellIndexChange
          }
        />

        {/* <PersistedScientificHeatmapCard
          heatmapTitle="Adhesion Energy Parameter"
          heatmapSubtitle="Sample-state input; not used by Hertz contact"
          heatmapChannel="adhesion-energy"
          heatmapUnit="J/m²"
          persistedRunPresentation={
            persistedRunPresentation
          }
          selectedTopographyCellIndex={
            selectedTopographyCellIndex
          }
          onSelectedTopographyCellIndexChange={
            onSelectedTopographyCellIndexChange
          }
        /> */}
      </div>
    </section>
  );
}


function ScientificSignalsSection({
  persistedRunPresentation,
}: {
  persistedRunPresentation:
    PersistedAFMRunPresentation;
}) {
  return (
    <section className="mt-6 grid grid-cols-3 gap-6">
      <ScientificTraceCard
        traceTitle="Tip-Sample Force"
        traceSubtitle="Persisted interaction-force raster progression"
        traceValues={
          persistedRunPresentation
            .tipSampleForceNanonewtons
        }
        traceUnit="nN"
        traceColor="#13aa87"
      />

      <ScientificTraceCard
        traceTitle="Feedback Error"
        traceSubtitle="Persisted force-feedback error"
        traceValues={
          persistedRunPresentation
            .feedbackErrorNanonewtons
        }
        traceUnit="nN"
        traceColor="#d8902f"
      />

      <ScientificTraceCard
        traceTitle="Cantilever Deflection"
        traceSubtitle="Persisted quasi-static cantilever response"
        traceValues={
          persistedRunPresentation
            .cantileverDeflectionNanometers
        }
        traceUnit="nm"
        traceColor="#5578c7"
      />
    </section>
  );
}


function PersistedScientificHeatmapCard({
  heatmapTitle,
  heatmapSubtitle,
  heatmapChannel,
  heatmapUnit,
  persistedRunPresentation,
  selectedTopographyCellIndex,
  onSelectedTopographyCellIndexChange,
}: {
  heatmapTitle: string;
  heatmapSubtitle: string;
  heatmapChannel: HeatmapChannel;
  heatmapUnit: string;

  persistedRunPresentation:
    PersistedAFMRunPresentation;

  selectedTopographyCellIndex: number;

  onSelectedTopographyCellIndexChange: (
    selectedTopographyCellIndex: number,
  ) => void;
}) {
  const rasterCanvasReference =
    useRef<HTMLCanvasElement | null>(
      null,
    );

  const scanWidthPixelCount =
    persistedRunPresentation
      .scanWidthPixelCount;

  const scanHeightPixelCount =
    Math.max(
      1,
      Math.round(
        persistedRunPresentation
          .topographyCells.length
        / scanWidthPixelCount,
      ),
    );

  const [
    minimumDisplayedValue,
    maximumDisplayedValue,
  ] = getHeatmapDisplayRange(
    persistedRunPresentation,
    heatmapChannel,
  );

  const xPositionsMicrometers =
    persistedRunPresentation
      .topographyCells.map(
        (topographyCell) =>
          topographyCell
            .xPositionMicrometers,
      );

  const yPositionsMicrometers =
    persistedRunPresentation
      .topographyCells.map(
        (topographyCell) =>
          topographyCell
            .yPositionMicrometers,
      );

  const minimumXPositionMicrometers =
    Math.min(
      ...xPositionsMicrometers,
    );

  const maximumXPositionMicrometers =
    Math.max(
      ...xPositionsMicrometers,
    );

  const minimumYPositionMicrometers =
    Math.min(
      ...yPositionsMicrometers,
    );

  const maximumYPositionMicrometers =
    Math.max(
      ...yPositionsMicrometers,
    );

  const physicalRasterWidthMicrometers =
    Math.max(
      maximumXPositionMicrometers
        - minimumXPositionMicrometers,
      Number.EPSILON,
    );

  const physicalRasterHeightMicrometers =
    Math.max(
      maximumYPositionMicrometers
        - minimumYPositionMicrometers,
      Number.EPSILON,
    );

  const selectedTopographyCell =
    persistedRunPresentation
      .topographyCells.find(
        (topographyCell) =>
          topographyCell.cellIndex
          === selectedTopographyCellIndex,
      );

  useEffect(() => {
    const rasterCanvas =
      rasterCanvasReference.current;

    if (!rasterCanvas) {
      return;
    }

    rasterCanvas.width =
      scanWidthPixelCount;

    rasterCanvas.height =
      scanHeightPixelCount;

    const rasterDrawingContext =
      rasterCanvas.getContext(
        "2d",
      );

    if (!rasterDrawingContext) {
      return;
    }

    rasterDrawingContext.clearRect(
      0,
      0,
      scanWidthPixelCount,
      scanHeightPixelCount,
    );

    for (
      const topographyCell
      of persistedRunPresentation
        .topographyCells
    ) {
      const displayedValue =
        getHeatmapCellValue(
          topographyCell,
          heatmapChannel,
        );

      const displayedRasterRowIndex =
        scanHeightPixelCount
        - 1
        - topographyCell.rowIndex;

      rasterDrawingContext.fillStyle =
        getHeatmapCellColor(
          displayedValue,
          minimumDisplayedValue,
          maximumDisplayedValue,
          heatmapChannel,
        );

      rasterDrawingContext.fillRect(
        topographyCell.columnIndex,
        displayedRasterRowIndex,
        1,
        1,
      );
    }
  }, [
    heatmapChannel,
    maximumDisplayedValue,
    minimumDisplayedValue,
    persistedRunPresentation,
    scanHeightPixelCount,
    scanWidthPixelCount,
  ]);

  const selectedDisplayedRowIndex =
    selectedTopographyCell
      ? (
          scanHeightPixelCount
          - 1
          - selectedTopographyCell
            .rowIndex
        )
      : null;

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

      <div className="mt-4 grid grid-cols-[34px_minmax(0,1fr)] gap-2">
        <div className="flex flex-col items-end justify-between py-1 text-[9px] text-[var(--text-tertiary)]">
          <span>
            {
              maximumYPositionMicrometers
                .toFixed(2)
            }
          </span>

          <span className="-rotate-90 whitespace-nowrap">
            Y (µm)
          </span>

          <span>
            {
              minimumYPositionMicrometers
                .toFixed(2)
            }
          </span>
        </div>

        <div>
          <button
            type="button"
            aria-label={`Inspect ${heatmapTitle} raster`}
            title="Click the raster to inspect a persisted AFM data point."
            onClick={(event) => {
              const rasterBounds =
                event.currentTarget
                  .getBoundingClientRect();

              const normalizedXPosition =
                Math.max(
                  0,
                  Math.min(
                    0.999999,
                    (
                      event.clientX
                      - rasterBounds.left
                    )
                    / rasterBounds.width,
                  ),
                );

              const normalizedYPosition =
                Math.max(
                  0,
                  Math.min(
                    0.999999,
                    (
                      event.clientY
                      - rasterBounds.top
                    )
                    / rasterBounds.height,
                  ),
                );

              const selectedColumnIndex =
                Math.floor(
                  normalizedXPosition
                  * scanWidthPixelCount,
                );

              const displayedRowIndex =
                Math.floor(
                  normalizedYPosition
                  * scanHeightPixelCount,
                );

              const selectedRowIndex =
                scanHeightPixelCount
                - 1
                - displayedRowIndex;

              const selectedCell =
                persistedRunPresentation
                  .topographyCells.find(
                    (topographyCell) =>
                      topographyCell
                        .rowIndex
                        === selectedRowIndex
                      && topographyCell
                        .columnIndex
                        === selectedColumnIndex,
                  );

              if (selectedCell) {
                onSelectedTopographyCellIndexChange(
                  selectedCell.cellIndex,
                );
              }
            }}
            className="relative block w-full overflow-hidden rounded-lg border border-[var(--panel-border)] bg-white"
            style={{
              aspectRatio:
                `${physicalRasterWidthMicrometers} / ${physicalRasterHeightMicrometers}`,
            }}
          >
            <canvas
              ref={
                rasterCanvasReference
              }
              className="absolute inset-0 h-full w-full"
              style={{
                imageRendering: "auto",
              }}
            />

            {(
              selectedTopographyCell
              && selectedDisplayedRowIndex
              !== null
            ) ? (
              <span
                className="pointer-events-none absolute h-2.5 w-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full border border-black bg-white/80 shadow-sm"
                style={{
                  left:
                    `${
                      (
                        selectedTopographyCell
                          .columnIndex
                        + 0.5
                      )
                      / scanWidthPixelCount
                      * 100
                    }%`,
                  top:
                    `${
                      (
                        selectedDisplayedRowIndex
                        + 0.5
                      )
                      / scanHeightPixelCount
                      * 100
                    }%`,
                }}
              />
            ) : null}
          </button>

          <div className="mt-1.5 flex items-center justify-between text-[9px] text-[var(--text-tertiary)]">
            <span>
              {
                minimumXPositionMicrometers
                  .toFixed(2)
              }
            </span>

            <span>
              X (µm)
            </span>

            <span>
              {
                maximumXPositionMicrometers
                  .toFixed(2)
              }
            </span>
          </div>
        </div>
      </div>

      <div className="mt-3 flex items-center gap-2 text-[9px] text-[var(--text-tertiary)]">
        <span className="tabular-nums">
          {
            minimumDisplayedValue
              .toFixed(3)
          }
        </span>

        <div
          className="h-2 flex-1 rounded-full border border-black/5"
          style={{
            background:
              getHeatmapColorbarBackground(
                heatmapChannel,
              ),
          }}
        />

        <span className="tabular-nums">
          {
            maximumDisplayedValue
              .toFixed(3)
          }
        </span>

        <span>
          {heatmapUnit}
        </span>
      </div>
    </article>
  );
}


function getHeatmapDisplayRange(
  persistedRunPresentation:
    PersistedAFMRunPresentation,
  heatmapChannel: HeatmapChannel,
): [number, number] {
  if (
    heatmapChannel === "true-height"
    || heatmapChannel
      === "measured-height"
  ) {
    const comparableHeightValues =
      persistedRunPresentation
        .topographyCells.flatMap(
          (topographyCell) => [
            topographyCell
              .trueHeightNanometers,
            topographyCell
              .measuredHeightNanometers,
          ],
        );

    return [
      Math.min(
        ...comparableHeightValues,
      ),
      Math.max(
        ...comparableHeightValues,
      ),
    ];
  }

  const channelValues =
    persistedRunPresentation
      .topographyCells.map(
        (topographyCell) =>
          getHeatmapCellValue(
            topographyCell,
            heatmapChannel,
          ),
      );

  if (
    heatmapChannel
    === "height-error"
  ) {
    const maximumAbsoluteError =
      Math.max(
        ...channelValues.map(
          (channelValue) =>
            Math.abs(
              channelValue,
            ),
        ),
        Number.EPSILON,
      );

    return [
      -maximumAbsoluteError,
      maximumAbsoluteError,
    ];
  }

  return [
    Math.min(
      ...channelValues,
    ),
    Math.max(
      ...channelValues,
    ),
  ];
}


function getHeatmapColorbarBackground(
  heatmapChannel: HeatmapChannel,
): string {
  if (
    heatmapChannel
    === "height-error"
  ) {
    return (
      "linear-gradient("
      + "90deg, "
      + "hsl(205 68% 46%), "
      + "hsl(0 0% 96%), "
      + "hsl(30 76% 46%)"
      + ")"
    );
  }

  if (
    heatmapChannel
    === "elastic-modulus"
  ) {
    return (
      "linear-gradient("
      + "90deg, "
      + "hsl(235 55% 90%), "
      + "hsl(180 55% 42%)"
      + ")"
    );
  }

  if (
    heatmapChannel
    === "adhesion-energy"
  ) {
    return (
      "linear-gradient("
      + "90deg, "
      + "hsl(55 70% 91%), "
      + "hsl(20 70% 43%)"
      + ")"
    );
  }

  return (
    "linear-gradient("
    + "90deg, "
    + "hsl(42 55% 18%), "
    + "hsl(34 83% 88%)"
    + ")"
    );
}

function getHeatmapCellValue(
  topographyCell:
    PersistedAFMTopographyCell,
  heatmapChannel:
    HeatmapChannel,
): number {
  if (
    heatmapChannel
    === "true-height"
  ) {
    return (
      topographyCell
        .trueHeightNanometers
    );
  }

  if (
    heatmapChannel
    === "measured-height"
  ) {
    return (
      topographyCell
        .measuredHeightNanometers
    );
  }

  if (
    heatmapChannel
    === "height-error"
  ) {
    return (
      topographyCell
        .heightErrorNanometers
    );
  }

  if (
    heatmapChannel
    === "elastic-modulus"
  ) {
    return (
      topographyCell
        .effectiveElasticModulusGigapascals
    );
  }

  return (
    topographyCell
      .adhesionEnergyJoulesPerSquareMeter
  );
}


function getHeatmapCellColor(
  displayedValue: number,
  minimumDisplayedValue: number,
  maximumDisplayedValue: number,
  heatmapChannel:
    HeatmapChannel,
): string {
  if (
    heatmapChannel
    === "height-error"
  ) {
    const maximumAbsoluteError =
      Math.max(
        Math.abs(
          minimumDisplayedValue,
        ),
        Math.abs(
          maximumDisplayedValue,
        ),
        Number.EPSILON,
      );

    const normalizedError =
      Math.max(
        -1,
        Math.min(
          1,
          displayedValue
          / maximumAbsoluteError,
        ),
      );

    if (normalizedError < 0) {
      return `hsl(205 68% ${
        94
        - Math.abs(
            normalizedError,
          )
        * 48
      }%)`;
    }

    return `hsl(30 76% ${
      94
      - normalizedError
      * 48
    }%)`;
  }

  const displayedValueRange =
    maximumDisplayedValue
    - minimumDisplayedValue;

  const normalizedValue =
    displayedValueRange === 0
      ? 0.5
      : Math.max(
          0,
          Math.min(
            1,
            (
              displayedValue
              - minimumDisplayedValue
            )
            / displayedValueRange,
          ),
        );

  if (
    heatmapChannel
    === "elastic-modulus"
  ) {
    return `hsl(${
      235
      - normalizedValue * 55
    } 55% ${
      90
      - normalizedValue * 48
    }%)`;
  }

  if (
    heatmapChannel
    === "adhesion-energy"
  ) {
    return `hsl(${
      55
      - normalizedValue * 35
    } 70% ${
      91
      - normalizedValue * 48
    }%)`;
  }

  return `hsl(${
    42
    - normalizedValue * 8
    } ${
    55
    + normalizedValue * 28
    }% ${
    18
    + normalizedValue * 70
    }%)`;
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
    maximumTraceValue
    - minimumTraceValue
    || 1;

  const tracePolylinePoints =
    traceValues
      .map(
        (
          traceValue,
          traceValueIndex,
        ) => {
          const xCoordinate =
            38
            + (
              traceValueIndex
              / Math.max(
                  traceValues.length - 1,
                  1,
                )
            )
            * 562;

          const yCoordinate =
            188
            - (
              (
                traceValue
                - minimumTraceValue
              )
              / traceValueRange
            )
            * 140;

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
          aria-label={`${traceTitle} trace`}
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
              3,
            )}{" "}
            {traceUnit}
          </text>

          <text
            x="42"
            y="208"
            fontSize="10"
            fill="#74827d"
          >
            Raster acquisition progression
          </text>
        </svg>
      </div>
    </article>
  );
}


function SelectedDataContext({
  selectedTopographyCell,
}: {
  selectedTopographyCell:
    PersistedAFMTopographyCell;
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
            Select any heatmap cell to inspect its
            persisted scientific and apparatus state.
          </p>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-2 gap-x-6 gap-y-5">
        <DataContextValue
          valueName="X"
          value={`${selectedTopographyCell.xPositionMicrometers.toFixed(3)} µm`}
        />

        <DataContextValue
          valueName="Y"
          value={`${selectedTopographyCell.yPositionMicrometers.toFixed(3)} µm`}
        />

        <DataContextValue
          valueName="Ground Truth"
          value={`${selectedTopographyCell.trueHeightNanometers.toFixed(4)} nm`}
        />

        <DataContextValue
          valueName="Measured Height"
          value={`${selectedTopographyCell.measuredHeightNanometers.toFixed(4)} nm`}
        />

        <DataContextValue
          valueName="Height Error"
          value={`${selectedTopographyCell.heightErrorNanometers.toFixed(4)} nm`}
        />

        <DataContextValue
          valueName="Effective Modulus"
          value={`${selectedTopographyCell.effectiveElasticModulusGigapascals.toFixed(4)} GPa`}
        />

        <DataContextValue
          valueName="Adhesion Energy"
          value={`${selectedTopographyCell.adhesionEnergyJoulesPerSquareMeter.toFixed(4)} J/m²`}
        />

        <DataContextValue
          valueName="Tip-Sample Force"
          value={`${selectedTopographyCell.tipSampleForceNanonewtons.toFixed(4)} nN`}
        />

        <DataContextValue
          valueName="Feedback Error"
          value={`${selectedTopographyCell.feedbackErrorNanonewtons.toFixed(4)} nN`}
        />

        <DataContextValue
          valueName="Cantilever Deflection"
          value={`${selectedTopographyCell.cantileverDeflectionNanometers.toFixed(4)} nm`}
        />

        <DataContextValue
          valueName="Actual Scanner Z"
          value={`${selectedTopographyCell.actualScannerZNanometers.toFixed(4)} nm`}
        />

        <DataContextValue
          valueName="Requested Scanner Z"
          value={`${selectedTopographyCell.requestedScannerZNanometers.toFixed(4)} nm`}
        />

        <DataContextValue
          valueName="Commanded Scanner Z"
          value={`${selectedTopographyCell.commandedScannerZNanometers.toFixed(4)} nm`}
        />

        <DataContextValue
          valueName="HWM003 World X"
          value={`${selectedTopographyCell.hwm003WorldXMicrometers.toFixed(4)} µm`}
        />

        <DataContextValue
          valueName="HWM003 World Y"
          value={`${selectedTopographyCell.hwm003WorldYMicrometers.toFixed(4)} µm`}
        />

        <DataContextValue
          valueName="HWM003 World Z"
          value={`${selectedTopographyCell.hwm003WorldZMicrometers.toFixed(4)} µm`}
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


function RunDetails({
  persistedRunPresentation,
}: {
  persistedRunPresentation:
    PersistedAFMRunPresentation;
}) {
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
                scientific models, and apparatus
                integration metadata.
              </p>
            </div>

            <span className="text-xs font-medium text-[var(--accent-strong)]">
              Details
            </span>
          </div>
        </summary>

        <div className="mt-6 grid grid-cols-4 gap-x-8 gap-y-6 border-t border-[var(--panel-border)] pt-6">
          <RunDetailValue
            detailName="Run"
            detailValue={
              persistedRunPresentation
                .runIdentifier
            }
          />

          <RunDetailValue
            detailName="Experiment"
            detailValue={
              persistedRunPresentation
                .experimentIdentifier
            }
          />

          <RunDetailValue
            detailName="Component"
            detailValue={
              persistedRunPresentation
                .componentIdentifier
            }
          />

          <RunDetailValue
            detailName="Capability"
            detailValue={
              persistedRunPresentation
                .capabilityName
            }
          />

          <RunDetailValue
            detailName="Scan"
            detailValue={`${persistedRunPresentation.scanWidthMicrometers.toFixed(2)} × ${persistedRunPresentation.scanHeightMicrometers.toFixed(2)} µm`}
          />

          <RunDetailValue
            detailName="Resolution"
            detailValue={`${persistedRunPresentation.scanWidthPixelCount} × ${persistedRunPresentation.scanHeightPixelCount} px`}
          />

          <RunDetailValue
            detailName="Force Setpoint"
            detailValue={
              persistedRunPresentation
                .forceSetpointNanonewtons
                !== null
                ? `${persistedRunPresentation.forceSetpointNanonewtons.toFixed(3)} nN`
                : "Not recorded"
            }
          />

          <RunDetailValue
            detailName="Pixel Dwell"
            detailValue={
              persistedRunPresentation
                .pixelDwellTimeMilliseconds
                !== null
                ? `${persistedRunPresentation.pixelDwellTimeMilliseconds.toFixed(3)} ms`
                : "Not recorded"
            }
          />

          <RunDetailValue
            detailName="Nominal X Scan Speed"
            detailValue={
              persistedRunPresentation
                .nominalXScanSpeedMicrometersPerSecond
                !== null
                ? `${persistedRunPresentation.nominalXScanSpeedMicrometersPerSecond.toFixed(3)} µm/s`
                : "Not recorded"
            }
          />

          <RunDetailValue
            detailName="Contact Model"
            detailValue={
              persistedRunPresentation
                .contactModel
            }
          />

          <RunDetailValue
            detailName="Cantilever Model"
            detailValue={
              persistedRunPresentation
                .cantileverModel
            }
          />

          <RunDetailValue
            detailName="Scanner Model"
            detailValue={
              persistedRunPresentation
                .scannerModel
            }
          />

          <RunDetailValue
            detailName="Raster Execution"
            detailValue={
              persistedRunPresentation
                .rasterExecutionMode
            }
          />

          <RunDetailValue
            detailName="Apparatus Coupling"
            detailValue={
              persistedRunPresentation
                .apparatusCouplingMode
            }
          />

          <RunDetailValue
            detailName="Sample Support"
            detailValue={
              persistedRunPresentation
                .mechanicalSampleSupportBodyIdentifier
            }
          />

          <RunDetailValue
            detailName="Sample Frame"
            detailValue={
              persistedRunPresentation
                .sampleFrameAttachment
            }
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
      <p className="text-[9px] font-semibold uppercase tracking-[0.13em] text-[var(--text-tertiary)]">
        {detailName}
      </p>

      <p className="mt-1.5 break-words text-xs font-medium">
        {detailValue}
      </p>
    </div>
  );
}


function PersistedRunLoadingView() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#edf3f1]">
      <div className="flex items-center gap-3 rounded-xl border border-[var(--panel-border)] bg-white px-5 py-4 shadow-sm">
        <LoaderCircle className="h-5 w-5 animate-spin text-[var(--accent-strong)]" />

        <span className="text-sm">
          Loading persisted scientific run...
        </span>
      </div>
    </main>
  );
}


function PersistedRunErrorView({
  errorMessage,
}: {
  errorMessage: string;
}) {
  return (
    <main className="min-h-screen bg-[#edf3f1] px-6 py-10">
      <div className="mx-auto max-w-3xl rounded-2xl border border-red-200 bg-white p-6 shadow-sm">
        <Activity className="h-5 w-5 text-red-600" />

        <h1 className="mt-3 text-lg font-semibold">
          Unable to load persisted run
        </h1>

        <p className="mt-3 text-sm leading-6 text-red-700">
          {errorMessage}
        </p>

        <Link
          href="/configure"
          className="mt-5 inline-flex text-sm font-semibold text-[var(--accent-strong)]"
        >
          Return to configuration
        </Link>
      </div>
    </main>
  );
}