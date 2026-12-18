"use client";

import {
  Suspense,
} from "react";
import {
  useSearchParams,
} from "next/navigation";

import { PersistedRunResultsView } from "@/components/results/PersistedRunResultsView";
import { ResultsScientificDataPage } from "@/components/results/ResultsScientificDataPage";


export default function ResultsPage() {
  return (
    <Suspense
      fallback={
        <ResultsRouteLoadingFallback />
      }
    >
      <ResultsRouteContent />
    </Suspense>
  );
}


function ResultsRouteContent() {
  const searchParameters =
    useSearchParams();

  const runIdentifier =
    searchParameters.get(
      "run_id",
    );

  if (runIdentifier) {
    return (
      <PersistedRunResultsView
        runIdentifier={
          runIdentifier
        }
      />
    );
  }

  return (
    <ResultsScientificDataPage />
  );
}


function ResultsRouteLoadingFallback() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#edf3f1] text-[var(--text-primary)]">
      <div className="rounded-xl border border-[var(--panel-border)] bg-white px-5 py-4 text-sm shadow-sm">
        Loading LabClone results...
      </div>
    </main>
  );
}