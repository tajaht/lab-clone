import Link from "next/link";
import {
  ArrowLeft,
  CircuitBoard,
} from "lucide-react";

import { ConnectionStatusBadge } from "@/components/status/ConnectionStatusBadge";
import { HardwareImportWorkflow } from "@/components/import/HardwareImportWorkflow";
import { BackendConnectionStatusBadge } from "@/components/status/BackendConnectionStatusBadge";

export function HardwareImportPage() {
  return (
    <main className="min-h-screen bg-[#edf3f1] text-[var(--text-primary)]">
      <header className="border-b border-[var(--panel-border)] bg-white">
        <div className="mx-auto flex max-w-[1500px] items-center justify-between gap-6 px-6 py-4 lg:px-10">
          <div className="flex items-center gap-6">
            <Link
              href="/"
              aria-label="Return to LabClone home"
              title="Return to LabClone home"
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
                  Import Scientific Hardware
                </p>
              </div>
            </div>
          </div>

          <div className="hidden items-center gap-2 md:flex">
            <BackendConnectionStatusBadge
            />

            <ConnectionStatusBadge
              connectionLabel="Jetson"
              connectionStatus="not-connected"
            />
          </div>
        </div>
      </header>

      <section className="mx-auto flex min-h-[calc(100vh-74px)] max-w-[1500px] items-center px-6 py-10 lg:px-10">
        <HardwareImportWorkflow />
      </section>
    </main>
  );
}