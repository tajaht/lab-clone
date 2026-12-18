import {
  Suspense,
} from "react";

import { EngineeringWorkspacePage } from "@/components/workspace/EngineeringWorkspacePage";


export default function WorkspacePage() {
  return (
    <Suspense
      fallback={
        <WorkspaceLoadingFallback />
      }
    >
      <EngineeringWorkspacePage />
    </Suspense>
  );
}


function WorkspaceLoadingFallback() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#edf3f1] text-[var(--text-primary)]">
      <div className="rounded-xl border border-[var(--panel-border)] bg-white px-5 py-4 text-sm shadow-sm">
        Loading LabClone workspace...
      </div>
    </main>
  );
}