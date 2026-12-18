"use client";

import {
  Box,
  ChevronDown,
  ChevronRight,
  FileBox,
  Info,
  RotateCcw,
} from "lucide-react";
import { useState } from "react";

import { HardwareSetupViewportPlaceholder } from "@/components/import/HardwareSetupViewportPlaceholder";

interface HardwareSetupWorkspaceProps {
  sourceHardwareFileName: string;
  onReturnToHardwareFileSelection: () => void;
}

interface PreviewAssemblyPart {
  previewPartIdentifier: string;
  previewPartName: string;
  indentationLevel: number;
}

const previewAssemblyParts: PreviewAssemblyPart[] = [
  {
    previewPartIdentifier: "base",
    previewPartName: "Base",
    indentationLevel: 1,
  },
  {
    previewPartIdentifier: "x-stage",
    previewPartName: "X Stage",
    indentationLevel: 1,
  },
  {
    previewPartIdentifier: "y-stage",
    previewPartName: "Y Stage",
    indentationLevel: 1,
  },
  {
    previewPartIdentifier: "z-stage",
    previewPartName: "Z Stage",
    indentationLevel: 1,
  },
  {
    previewPartIdentifier: "cantilever",
    previewPartName: "Cantilever",
    indentationLevel: 1,
  },
  {
    previewPartIdentifier: "detector",
    previewPartName: "Detector",
    indentationLevel: 1,
  },
  {
    previewPartIdentifier: "sample",
    previewPartName: "Sample",
    indentationLevel: 1,
  },
];

export function HardwareSetupWorkspace({
  sourceHardwareFileName,
  onReturnToHardwareFileSelection,
}: HardwareSetupWorkspaceProps) {
  const [
    selectedPreviewPartIdentifier,
    setSelectedPreviewPartIdentifier,
  ] = useState("base");

  return (
    <div className="mx-auto w-full max-w-[1500px]">
      <div className="mb-5 flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
        <Info className="mt-0.5 h-4 w-4 shrink-0" />

        <p className="leading-6">
          Backend CAD parsing is not connected yet.
          The assembly hierarchy and 3D geometry
          shown below are a frontend presentation
          fixture and are not derived from{" "}
          <strong>{sourceHardwareFileName}</strong>.
        </p>
      </div>

      <div className="overflow-hidden rounded-2xl border border-[var(--panel-border)] bg-white shadow-sm">
        <div className="grid min-h-[620px] lg:grid-cols-[270px_minmax(0,1fr)]">
          <aside className="border-r border-[var(--panel-border)] bg-[#f7f9f8]">
            <div className="border-b border-[var(--panel-border)] px-5 py-4">
              <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
                Assembly
              </p>

              <div className="mt-3 flex items-center gap-2 text-sm font-medium">
                <ChevronDown className="h-4 w-4 text-[var(--text-secondary)]" />

                <Box className="h-4 w-4 text-[var(--accent-strong)]" />

                <span>
                  EDU-AFM1 Preview
                </span>
              </div>
            </div>

            <div className="p-3">
              {previewAssemblyParts.map(
                (previewAssemblyPart) => {
                  const isPreviewPartSelected =
                    previewAssemblyPart.previewPartIdentifier ===
                    selectedPreviewPartIdentifier;

                  return (
                    <button
                      key={
                        previewAssemblyPart.previewPartIdentifier
                      }
                      type="button"
                      onClick={() => {
                        setSelectedPreviewPartIdentifier(
                          previewAssemblyPart.previewPartIdentifier,
                        );
                      }}
                      className={[
                        "flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm transition",
                        isPreviewPartSelected
                          ? "bg-[var(--accent-soft)] font-medium text-[var(--accent-strong)]"
                          : "text-[var(--text-secondary)] hover:bg-white hover:text-[var(--text-primary)]",
                      ].join(" ")}
                    >
                      <ChevronRight className="h-3.5 w-3.5 opacity-40" />

                      <span>
                        {
                          previewAssemblyPart.previewPartName
                        }
                      </span>
                    </button>
                  );
                },
              )}
            </div>

            <div className="mt-auto border-t border-[var(--panel-border)] p-4">
              <div className="flex items-center gap-2 text-xs text-[var(--text-secondary)]">
                <FileBox className="h-4 w-4" />

                <span className="truncate">
                  {sourceHardwareFileName}
                </span>
              </div>
            </div>
          </aside>

          <section className="flex min-w-0 flex-col">
            <div className="flex items-center justify-between gap-4 border-b border-[var(--panel-border)] px-5 py-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[var(--text-secondary)]">
                  3D CAD View
                </p>

                <p className="mt-1 text-xs text-[var(--text-tertiary)]">
                  Frontend presentation fixture
                </p>
              </div>

              <button
                type="button"
                onClick={
                  onReturnToHardwareFileSelection
                }
                className="flex items-center gap-2 rounded-full border border-[var(--panel-border)] px-3 py-2 text-xs font-medium text-[var(--text-secondary)] transition hover:bg-[var(--surface-secondary)] hover:text-[var(--text-primary)]"
              >
                <RotateCcw className="h-3.5 w-3.5" />
                Change File
              </button>
            </div>

            <div className="min-h-0 flex-1">
              <HardwareSetupViewportPlaceholder
                selectedPreviewPartIdentifier={
                  selectedPreviewPartIdentifier
                }
              />
            </div>

            <div className="border-t border-[var(--panel-border)] bg-white px-5 py-4">
              <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
                <div className="flex flex-wrap gap-x-6 gap-y-2 text-xs text-[var(--text-secondary)]">
                  <StatusValue
                    statusLabel="Parts"
                    statusValue="7 preview"
                  />

                  <StatusValue
                    statusLabel="Units"
                    statusValue="Awaiting backend"
                  />

                  <StatusValue
                    statusLabel="Meshes"
                    statusValue="Preview fixture"
                  />

                  <StatusValue
                    statusLabel="Status"
                    statusValue="UI ready"
                  />
                </div>

                <button
                  type="button"
                  disabled
                  title="ML input preparation will be enabled after real CAD parsing is connected."
                  className="rounded-full bg-[var(--text-primary)] px-5 py-2.5 text-sm font-semibold text-white opacity-40"
                >
                  Prepare ML Input →
                </button>
              </div>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}

interface StatusValueProps {
  statusLabel: string;
  statusValue: string;
}

function StatusValue({
  statusLabel,
  statusValue,
}: StatusValueProps) {
  return (
    <span>
      <span className="font-medium text-[var(--text-primary)]">
        {statusLabel}:
      </span>{" "}
      {statusValue}
    </span>
  );
}