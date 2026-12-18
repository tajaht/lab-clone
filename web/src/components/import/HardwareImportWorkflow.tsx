"use client";

import {
  ArrowRight,
  Box,
  Check,
//   CircuitBoard,
  Database,
  FileBox,
  LoaderCircle,
  UploadCloud,
} from "lucide-react";
import {
  useRouter,
} from "next/navigation";
import {
  useState,
} from "react";
import type {
  DragEvent,
} from "react";


const validatedDemoCadFileName =
  "EDU-AFM1_M-Step.step";

const validatedDemoComponentIdentifier =
  "cmp_edu_afm_001";


interface ImportProcessingStage {
  stageName: string;
  stageDescription: string;
}


const importProcessingStages:
  ImportProcessingStage[] = [
    {
      stageName:
        "Reading STEP assembly",
      stageDescription:
        "Validated EDU-AFM assembly metadata loaded.",
    },
    {
      stageName:
        "Recovering CAD occurrences",
      stageDescription:
        "85 CAD occurrences identified from the cached import.",
    },
    {
      stageName:
        "Normalizing geometry",
      stageDescription:
        "Part-local geometry and component-frame transforms restored.",
    },
    {
      stageName:
        "Preparing simulation representation",
      stageDescription:
        "CAD-derived simplified geometry and reviewed mechanics loaded.",
    },
    {
      stageName:
        "Preparing ML geometry package",
      stageDescription:
        "Track A geometry artifacts are available for mechanical interpretation.",
    },
  ];


type ImportState =
  | "ready"
  | "processing"
  | "complete";


export function HardwareImportWorkflow() {
  const router =
    useRouter();

  const [
    importState,
    setImportState,
  ] = useState<ImportState>(
    "ready",
  );

  const [
    completedProcessingStageCount,
    setCompletedProcessingStageCount,
  ] = useState(0);

  const [
    importErrorMessage,
    setImportErrorMessage,
  ] = useState<string | null>(
    null,
  );

  function handleDemoCadDragStart(
    event:
      DragEvent<HTMLDivElement>,
  ) {
    event.dataTransfer.effectAllowed =
      "copy";

    event.dataTransfer.setData(
      "application/x-labclone-demo-cad",
      validatedDemoCadFileName,
    );

    event.dataTransfer.setData(
      "text/plain",
      validatedDemoCadFileName,
    );
  }

  function handleImportDrop(
    event:
      DragEvent<HTMLDivElement>,
  ) {
    event.preventDefault();

    if (
      importState ===
      "processing"
    ) {
      return;
    }

    const demoCadFileName =
      event.dataTransfer.getData(
        "application/x-labclone-demo-cad",
      );

    const droppedBrowserFile =
      event.dataTransfer.files[0];

    if (
      demoCadFileName ===
      validatedDemoCadFileName
    ) {
      void runValidatedDemoImport();
      return;
    }

    if (droppedBrowserFile) {
      if (
        droppedBrowserFile.name ===
        validatedDemoCadFileName
      ) {
        void runValidatedDemoImport();
        return;
      }

      setImportErrorMessage(
        "This hackathon build currently "
        + "supports the provided validated "
        + `${validatedDemoCadFileName} `
        + "assembly for end-to-end import.",
      );

      return;
    }

    setImportErrorMessage(
      "Drag the validated EDU-AFM "
      + "CAD card into the import area.",
    );
  }

  async function runValidatedDemoImport() {
    if (
      importState ===
      "processing"
    ) {
      return;
    }

    setImportErrorMessage(
      null,
    );

    setImportState(
      "processing",
    );

    setCompletedProcessingStageCount(
      0,
    );

    for (
      let processingStageIndex = 0;
      processingStageIndex
      < importProcessingStages.length;
      processingStageIndex += 1
    ) {
      await waitForMilliseconds(
        550,
      );

      setCompletedProcessingStageCount(
        processingStageIndex + 1,
      );
    }

    sessionStorage.setItem(
      "labclone.importedComponentId",
      validatedDemoComponentIdentifier,
    );

    sessionStorage.setItem(
      "labclone.importedSourceCad",
      validatedDemoCadFileName,
    );

    setImportState(
      "complete",
    );
  }

  function openImportedWorkspace() {
    router.push(
      "/workspace",
    );
  }

  return (
    <div className="w-full">
      <div className="mx-auto mb-8 max-w-3xl text-center">
        <p className="text-xs font-semibold uppercase tracking-[0.22em] text-[var(--accent-strong)]">
          Hardware ingestion
        </p>

        <h1 className="mt-4 text-4xl font-semibold tracking-[-0.035em] sm:text-5xl">
          Turn scientific CAD into
          virtual hardware.
        </h1>

        <p className="mx-auto mt-5 max-w-2xl text-base leading-7 text-[var(--text-secondary)]">
          Import a scientific instrument
          assembly, recover its geometry and
          mechanical representation, and open
          the resulting component inside the
          LabClone engineering workspace.
        </p>
      </div>

      <div className="mx-auto grid max-w-[1250px] gap-6 lg:grid-cols-[0.88fr_1.12fr]">
        <section className="rounded-2xl border border-[var(--panel-border)] bg-white p-6 shadow-sm">
          <div className="flex items-center gap-2">
            <FileBox className="h-4 w-4 text-[var(--accent-strong)]" />

            <p className="text-xs font-semibold uppercase tracking-[0.15em] text-[var(--text-secondary)]">
              Validated Demo CAD
            </p>
          </div>

          <div
            draggable={
              importState ===
              "ready"
            }
            onDragStart={
              handleDemoCadDragStart
            }
            onDoubleClick={() => {
              if (
                importState ===
                "ready"
              ) {
                void runValidatedDemoImport();
              }
            }}
            className={[
              "mt-5 rounded-2xl border p-5 transition",
              importState === "ready"
                ? (
                    "cursor-grab border-[#a8d7cc] "
                    + "bg-[var(--accent-soft)] "
                    + "active:cursor-grabbing"
                  )
                : (
                    "border-[var(--panel-border)] "
                    + "bg-[#f8faf9]"
                  ),
            ].join("")}
          >
            <div className="flex items-start justify-between gap-4">
              <div className="flex items-start gap-4">
                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-white text-[var(--accent-strong)] shadow-sm">
                  <Box className="h-6 w-6" />
                </div>

                <div>
                  <p className="font-semibold">
                    {
                      validatedDemoCadFileName
                    }
                  </p>

                  <p className="mt-1 text-xs text-[var(--text-secondary)]">
                    EDU-AFM scientific
                    instrument assembly
                  </p>
                </div>
              </div>

              <span className="rounded-full border border-[#a8d7cc] bg-white px-2.5 py-1 text-[10px] font-medium text-[var(--accent-strong)]">
                STEP
              </span>
            </div>

            <div className="mt-5 grid grid-cols-2 gap-3 text-xs">
              <DemoCadMetadata
                metadataName="CAD occurrences"
                metadataValue="85"
              />

              <DemoCadMetadata
                metadataName="Assembly root"
                metadataValue="EDU-AFM1M"
              />

              <DemoCadMetadata
                metadataName="Units"
                metadataValue="SI meters"
              />

              <DemoCadMetadata
                metadataName="Import status"
                metadataValue="Validated"
              />
            </div>

            <div className="mt-5 border-t border-[#cce7e0] pt-4 text-xs leading-5 text-[var(--text-secondary)]">
              <strong className="text-[var(--text-primary)]">
                Drag this CAD card
              </strong>{" "}
              into the import area. You can
              also double-click the card.
            </div>
          </div>

          <div className="mt-5 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-[11px] leading-5 text-amber-900">
            The current hackathon prototype
            has been validated end-to-end for
            this EDU-AFM assembly. LabClone
            reuses the previously processed
            CAD artifacts during the
            demonstration rather than
            repeating the full conversion.
          </div>
        </section>

        <section className="rounded-2xl border border-[var(--panel-border)] bg-white p-6 shadow-sm">
          <div
            onDragOver={(
              event,
            ) => {
              event.preventDefault();

              event.dataTransfer.dropEffect =
                "copy";
            }}
            onDrop={
              handleImportDrop
            }
            className={[
              "flex min-h-[235px] flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 text-center transition",
              importState === "complete"
                ? (
                    "border-emerald-300 "
                    + "bg-emerald-50"
                  )
                : (
                    "border-[#b9cbc6] "
                    + "bg-[#f8fbfa]"
                  ),
            ].join("")}
          >
            {importState ===
            "ready" ? (
              <>
                <div className="flex h-14 w-14 items-center justify-center rounded-full bg-white text-[var(--accent-strong)] shadow-sm">
                  <UploadCloud className="h-6 w-6" />
                </div>

                <h2 className="mt-4 text-lg font-semibold">
                  Drop scientific CAD here
                </h2>

                <p className="mt-2 max-w-sm text-xs leading-5 text-[var(--text-secondary)]">
                  This demonstration accepts
                  the provided validated
                  EDU-AFM STEP assembly.
                </p>

                <p className="mt-4 text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
                  STEP / STP
                </p>
              </>
            ) : null}

            {importState ===
            "processing" ? (
              <>
                <LoaderCircle className="h-8 w-8 animate-spin text-[var(--accent-strong)]" />

                <h2 className="mt-4 text-lg font-semibold">
                  Preparing imported
                  instrument
                </h2>

                <p className="mt-2 text-xs text-[var(--text-secondary)]">
                  Replaying the cached
                  validated CAD processing
                  artifacts.
                </p>
              </>
            ) : null}

            {importState ===
            "complete" ? (
              <>
                <div className="flex h-14 w-14 items-center justify-center rounded-full bg-white text-emerald-700 shadow-sm">
                  <Check className="h-7 w-7" />
                </div>

                <h2 className="mt-4 text-lg font-semibold">
                  Instrument ready
                </h2>

                <p className="mt-2 text-xs text-[var(--text-secondary)]">
                  {
                    validatedDemoCadFileName
                  }{" "}
                  is ready to inspect in the
                  engineering workspace.
                </p>
              </>
            ) : null}
          </div>

          {importErrorMessage ? (
            <p className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs leading-5 text-red-700">
              {importErrorMessage}
            </p>
          ) : null}

          <div className="mt-6 space-y-3">
            {importProcessingStages.map(
              (
                processingStage,
                processingStageIndex,
              ) => {
                const isStageComplete =
                  completedProcessingStageCount
                  > processingStageIndex;

                const isStageActive =
                  importState ===
                    "processing"
                  && (
                    completedProcessingStageCount
                    === processingStageIndex
                  );

                return (
                  <ImportProcessingStageRow
                    key={
                      processingStage.stageName
                    }
                    processingStage={
                      processingStage
                    }
                    isStageComplete={
                      isStageComplete
                    }
                    isStageActive={
                      isStageActive
                    }
                  />
                );
              },
            )}
          </div>

          {importState ===
          "complete" ? (
            <button
              type="button"
              onClick={
                openImportedWorkspace
              }
              className="mt-6 flex w-full items-center justify-center gap-2 rounded-xl bg-[var(--text-primary)] px-5 py-3 text-sm font-semibold text-white transition hover:opacity-90"
            >
              Open Engineering Workspace
              <ArrowRight className="h-4 w-4" />
            </button>
          ) : null}
        </section>
      </div>

      <section className="mx-auto mt-6 max-w-[1250px] rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
        <div className="flex items-center gap-2">
          <Database className="h-4 w-4 text-[var(--accent-strong)]" />

          <h2 className="text-sm font-semibold">
            Cached import provenance
          </h2>
        </div>

        <div className="mt-4 grid gap-4 text-xs sm:grid-cols-2 lg:grid-cols-4">
          <DemoCadMetadata
            metadataName="Component"
            metadataValue="cmp_edu_afm_001"
          />

          <DemoCadMetadata
            metadataName="CAD-derived bodies"
            metadataValue="85"
          />

          <DemoCadMetadata
            metadataName="Browser representation"
            metadataValue="85-body OBJ"
          />

          <DemoCadMetadata
            metadataName="Mechanical runtime"
            metadataValue="MuJoCo-ready"
          />
        </div>
      </section>
    </div>
  );
}


function DemoCadMetadata({
  metadataName,
  metadataValue,
}: {
  metadataName: string;
  metadataValue: string;
}) {
  return (
    <div>
      <p className="text-[9px] font-semibold uppercase tracking-[0.13em] text-[var(--text-tertiary)]">
        {metadataName}
      </p>

      <p className="mt-1 font-medium">
        {metadataValue}
      </p>
    </div>
  );
}


function ImportProcessingStageRow({
  processingStage,
  isStageComplete,
  isStageActive,
}: {
  processingStage:
    ImportProcessingStage;
  isStageComplete: boolean;
  isStageActive: boolean;
}) {
  return (
    <div className="flex items-start gap-3">
      <div
        className={[
          "mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border",
          isStageComplete
            ? (
                "border-emerald-500 "
                + "bg-emerald-500 "
                + "text-white"
              )
            : isStageActive
              ? (
                  "border-[var(--accent)] "
                  + "bg-[var(--accent-soft)] "
                  + "text-[var(--accent-strong)]"
                )
              : (
                  "border-[var(--panel-border)] "
                  + "bg-white "
                  + "text-[var(--text-tertiary)]"
                ),
        ].join("")}
      >
        {isStageComplete ? (
          <Check className="h-3 w-3" />
        ) : isStageActive ? (
          <LoaderCircle className="h-3 w-3 animate-spin" />
        ) : null}
      </div>

      <div>
        <p className="text-xs font-medium">
          {processingStage.stageName}
        </p>

        <p className="mt-0.5 text-[10px] leading-4 text-[var(--text-tertiary)]">
          {
            processingStage.stageDescription
          }
        </p>
      </div>
    </div>
  );
}


function waitForMilliseconds(
  durationMilliseconds: number,
): Promise<void> {
  return new Promise(
    (
      resolve,
    ) => {
      window.setTimeout(
        resolve,
        durationMilliseconds,
      );
    },
  );
}