"use client";

import {
  BrainCircuit,
  TriangleAlert,
} from "lucide-react";
import {
  useEffect,
  useState,
} from "react";

import type {
  ArticulationPredictionSetResponse,
} from "@/lib/api/contracts";
import {
  fetchArticulationPrediction,
} from "@/lib/api/labCloneApiClient";


interface ArticulationPredictionPanelProps {
  componentIdentifier: string;
}


export function ArticulationPredictionPanel({
  componentIdentifier,
}: ArticulationPredictionPanelProps) {
  const [
    articulationPredictionSet,
    setArticulationPredictionSet,
  ] =
    useState<ArticulationPredictionSetResponse | null>(
      null,
    );

  const [
    predictionLoadError,
    setPredictionLoadError,
  ] = useState<string | null>(
    null,
  );

  useEffect(() => {
    let isRequestActive = true;

    async function loadArticulationPrediction() {
        try {
        const loadedArticulationPredictionSet =
            await fetchArticulationPrediction(
            componentIdentifier,
            );

        if (!isRequestActive) {
            return;
        }

        setArticulationPredictionSet(
            loadedArticulationPredictionSet,
        );

        setPredictionLoadError(
            null,
        );

        return;
        } catch {
        // Fall through to the bundled
        // precomputed Jetson prediction.
        }

        try {
        const fallbackResponse =
            await fetch(
            "/demo/ml/cmp_cad_stage-articulation.json",
            {
                cache: "no-store",
            },
            );

        if (!fallbackResponse.ok) {
            throw new Error(
            "Bundled Track B prediction "
            + "could not be loaded.",
            );
        }

        const fallbackPrediction =
            (
            await fallbackResponse.json()
            ) as ArticulationPredictionSetResponse;

        if (!isRequestActive) {
            return;
        }

        setArticulationPredictionSet(
            fallbackPrediction,
        );

        setPredictionLoadError(
            null,
        );
        } catch (
        fallbackPredictionFailure
        ) {
        if (!isRequestActive) {
            return;
        }

        const errorMessage =
            fallbackPredictionFailure
            instanceof Error
            ? fallbackPredictionFailure
                .message
            : (
                "Unknown articulation "
                + "prediction loading failure."
                );

        setPredictionLoadError(
            errorMessage,
        );
        }
    }

    void loadArticulationPrediction();

    return () => {
        isRequestActive = false;
    };
    }, [
    componentIdentifier,
    ]);

  if (predictionLoadError) {
    return (
      <section className="mb-4 flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-5 text-amber-900">
        <TriangleAlert className="mt-0.5 h-4 w-4 shrink-0" />

        <div>
          <p className="font-semibold">
            Track B prediction artifact
            unavailable
          </p>

          <p className="mt-1">
            {predictionLoadError}
          </p>
        </div>
      </section>
    );
  }

  if (!articulationPredictionSet) {
    return (
      <section className="mb-4 rounded-xl border border-[var(--panel-border)] bg-white px-4 py-3 text-xs text-[var(--text-secondary)]">
        Loading persisted Track B
        articulation prediction...
      </section>
    );
  }

  const articulationPrediction =
    articulationPredictionSet
      .predictions[0];

  if (!articulationPrediction) {
    return (
      <section className="mb-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900">
        The persisted Track B prediction
        set contains no candidate
        relationships.
      </section>
    );
  }

  const confidencePercent =
    articulationPrediction
      .confidence
      * 100;

  const axisDescription =
    articulationPrediction.axis
      ? `[${articulationPrediction.axis
          .map(
            (
              axisComponent,
            ) =>
              axisComponent
                .toFixed(3),
          )
          .join(", ")}]`
      : "Not predicted by current model";

  return (
    <section className="mb-4 rounded-2xl border border-[#badfd6] bg-[#f5fbf9] p-5 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-[var(--accent-soft)] text-[var(--accent-strong)]">
            <BrainCircuit className="h-5 w-5" />
          </div>

          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--accent-strong)]">
              Mechanical Interpretation Evidence
            </p>

            <h2 className="mt-1 text-base font-semibold">
              Jetson articulation inference
            </h2>

            <p className="mt-1 text-xs leading-5 text-[var(--text-secondary)]">
              Persisted
              ArticulationPredictionSet for{" "}
              {
                articulationPredictionSet
                  .component_id
              }.
            </p>
          </div>
        </div>

        <span className="rounded-full border border-[#9ed1c4] bg-white px-3 py-1.5 text-xs font-medium text-[var(--accent-strong)]">
          ML prediction
        </span>
      </div>

      <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <PredictionValue
          valueName="Candidate Part A"
          value={
            articulationPrediction
              .parent_part
          }
        />

        <PredictionValue
          valueName="Candidate Part B"
          value={
            articulationPrediction
              .child_part
          }
        />

        <PredictionValue
          valueName="Predicted Relationship"
          value={
            capitalizeJointType(
              articulationPrediction
                .joint_type,
            )
          }
        />

        <PredictionValue
          valueName="Confidence"
          value={`${confidencePercent.toFixed(
            1,
          )}%`}
        />

        <PredictionValue
          valueName="Axis"
          value={axisDescription}
        />

        <PredictionValue
          valueName="Model"
          value={
            articulationPrediction
              .model_name
          }
        />

        <PredictionValue
          valueName="Checkpoint"
          value={
            articulationPrediction
              .checkpoint
          }
        />

        <PredictionValue
          valueName="Review State"
          value="Prediction only"
        />
      </div>

      <p className="mt-5 border-t border-[#d6e9e4] pt-4 text-[10px] leading-4 text-[var(--text-tertiary)]">
        This v003 Jetson prediction demonstrates
        learned articulation inference on explicit
        CAD part geometry. Candidate A/B labels
        reflect deterministic serialization order,
        not inferred mechanical hierarchy. The
        EDU-AFM MAX311D internal XYZ mechanism is
        separately represented using reviewed
        kinematic evidence because those internal
        carriages are not separate CAD occurrences.
        </p>
    </section>
  );
}


function PredictionValue({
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

      <p className="mt-1 break-words text-xs font-medium">
        {value}
      </p>
    </div>
  );
}


function capitalizeJointType(
  jointType:
    | "fixed"
    | "prismatic"
    | "revolute",
): string {
  return (
    jointType
      .charAt(0)
      .toUpperCase()
    + jointType.slice(1)
  );
}