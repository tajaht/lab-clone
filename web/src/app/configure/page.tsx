import {
  Suspense,
} from "react";

import { InterpretationConfigurationPage } from "@/components/configuration/InterpretationConfigurationPage";


export default function ConfigurePage() {
  return (
    <Suspense
      fallback={
        <ConfigureLoadingFallback />
      }
    >
      <InterpretationConfigurationPage />
    </Suspense>
  );
}


function ConfigureLoadingFallback() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#edf3f1] text-[var(--text-primary)]">
      <div className="rounded-xl border border-[var(--panel-border)] bg-white px-5 py-4 text-sm shadow-sm">
        Loading LabClone configuration...
      </div>
    </main>
  );
}