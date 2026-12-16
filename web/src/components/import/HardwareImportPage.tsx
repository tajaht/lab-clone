import Link from "next/link";
import {
  ArrowLeft,
  CircuitBoard,
} from "lucide-react";

import { ConnectionStatusBadge } from "@/components/status/ConnectionStatusBadge";
import { HardwareImportDropzone } from "@/components/import/HardwareImportDropzone";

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
              className="flex h-9 w-9 items-center justify-center rounded-full border border-[var(--panel-border)] text-[var(--text-secondary)] transition hover:bg-[var(--surface-secondary)] hover:text-[var(--text-primary)]"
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
            <ConnectionStatusBadge
              connectionLabel="Backend"
              connectionStatus="not-connected"
            />

            <ConnectionStatusBadge
              connectionLabel="Jetson"
              connectionStatus="not-connected"
            />
          </div>
        </div>
      </header>

      <section className="mx-auto flex min-h-[calc(100vh-74px)] max-w-[1500px] items-center justify-center px-6 py-16 lg:px-10">
        <div className="w-full">
          <div className="mx-auto mb-10 max-w-2xl text-center">
            <p className="text-xs font-semibold uppercase tracking-[0.22em] text-[var(--accent-strong)]">
              Hardware setup
            </p>

            <h1 className="mt-4 text-4xl font-semibold tracking-[-0.035em] sm:text-5xl">
              Import Scientific Hardware
            </h1>

            <p className="mx-auto mt-5 max-w-xl text-base leading-7 text-[var(--text-secondary)]">
              Begin with the physical geometry of
              the scientific instrument. LabClone
              will use the imported assembly as the
              starting point for mechanical
              interpretation and simulation.
            </p>
          </div>

          <div className="flex justify-center">
            <HardwareImportDropzone />
          </div>
        </div>
      </section>
    </main>
  );
}