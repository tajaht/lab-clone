"use client";

import Link from "next/link";
import {
  Suspense,
} from "react";
import {
  useSearchParams,
} from "next/navigation";

import { IntegratedAFMExperimentRunPage } from "@/components/run/IntegratedAFMExperimentRunPage";


export default function IntegratedRunPage() {
  return (
    <Suspense
      fallback={
        <IntegratedRunRouteLoadingFallback />
      }
    >
      <IntegratedRunRouteContent />
    </Suspense>
  );
}


function IntegratedRunRouteContent() {
  const searchParameters =
    useSearchParams();

  const experimentIdentifier =
    searchParameters.get(
      "experiment_id",
    );

  if (!experimentIdentifier) {
    return (
      <MissingIntegratedExperimentView />
    );
  }

  return (
    <IntegratedAFMExperimentRunPage
      experimentIdentifier={
        experimentIdentifier
      }
    />
  );
}


function IntegratedRunRouteLoadingFallback() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#edf3f1] text-[var(--text-primary)]">
      <div className="rounded-xl border border-[var(--panel-border)] bg-white px-5 py-4 text-sm shadow-sm">
        Loading integrated experiment execution...
      </div>
    </main>
  );
}


function MissingIntegratedExperimentView() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#edf3f1] px-6 text-[var(--text-primary)]">
      <section className="w-full max-w-lg rounded-2xl border border-[var(--panel-border)] bg-white p-6 shadow-sm">
        <h1 className="text-lg font-semibold">
          No experiment selected
        </h1>

        <p className="mt-3 text-sm leading-6 text-[var(--text-secondary)]">
          Integrated execution requires a
          configured LabClone experiment.
          Start the experiment from the
          Interpret & Configure page.
        </p>

        <Link
          href="/configure"
          className="mt-5 inline-flex rounded-lg bg-[var(--text-primary)] px-4 py-2 text-sm font-semibold text-white"
        >
          Return to Configuration
        </Link>
      </section>
    </main>
  );
}