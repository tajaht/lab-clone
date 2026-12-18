"use client";

import {
  FileBox,
  UploadCloud,
  X,
} from "lucide-react";
import {
  ChangeEvent,
  DragEvent,
  useRef,
  useState,
} from "react";

interface HardwareImportDropzoneProps {
  selectedHardwareFile: File | null;
  onSelectedHardwareFileChange: (
    selectedHardwareFile: File | null,
  ) => void;
  onContinueToHardwareSetup: () => void;
}

const supportedHardwareFileExtensions = [
  ".step",
  ".stp",
];

export function HardwareImportDropzone({
  selectedHardwareFile,
  onSelectedHardwareFileChange,
  onContinueToHardwareSetup,
}: HardwareImportDropzoneProps) {
  const hardwareFileInputReference =
    useRef<HTMLInputElement | null>(null);

  const [
    isHardwareFileBeingDraggedOverDropzone,
    setIsHardwareFileBeingDraggedOverDropzone,
  ] = useState(false);

  const [
    hardwareFileValidationMessage,
    setHardwareFileValidationMessage,
  ] = useState<string | null>(null);

  function validateAndSelectHardwareFile(
    candidateHardwareFile: File,
  ) {
    const normalizedHardwareFileName =
      candidateHardwareFile.name.toLowerCase();

    const hasSupportedHardwareFileExtension =
      supportedHardwareFileExtensions.some(
        (supportedHardwareFileExtension) =>
          normalizedHardwareFileName.endsWith(
            supportedHardwareFileExtension,
          ),
      );

    if (!hasSupportedHardwareFileExtension) {
      onSelectedHardwareFileChange(null);

      setHardwareFileValidationMessage(
        "LabClone currently accepts STEP hardware files with .step or .stp extensions.",
      );

      return;
    }

    onSelectedHardwareFileChange(
      candidateHardwareFile,
    );

    setHardwareFileValidationMessage(null);
  }

  function handleHardwareFileInputChange(
    event: ChangeEvent<HTMLInputElement>,
  ) {
    const candidateHardwareFile =
      event.target.files?.[0];

    if (!candidateHardwareFile) {
      return;
    }

    validateAndSelectHardwareFile(
      candidateHardwareFile,
    );
  }

  function handleHardwareFileDrop(
    event: DragEvent<HTMLDivElement>,
  ) {
    event.preventDefault();

    setIsHardwareFileBeingDraggedOverDropzone(
      false,
    );

    const candidateHardwareFile =
      event.dataTransfer.files?.[0];

    if (!candidateHardwareFile) {
      return;
    }

    validateAndSelectHardwareFile(
      candidateHardwareFile,
    );
  }

  function clearSelectedHardwareFile() {
    onSelectedHardwareFileChange(null);
    setHardwareFileValidationMessage(null);

    if (hardwareFileInputReference.current) {
      hardwareFileInputReference.current.value = "";
    }
  }

  return (
    <div className="w-full max-w-2xl">
      <input
        ref={hardwareFileInputReference}
        type="file"
        accept=".step,.stp"
        onChange={handleHardwareFileInputChange}
        className="hidden"
      />

      <div
        onDragEnter={(event) => {
          event.preventDefault();

          setIsHardwareFileBeingDraggedOverDropzone(
            true,
          );
        }}
        onDragOver={(event) => {
          event.preventDefault();

          setIsHardwareFileBeingDraggedOverDropzone(
            true,
          );
        }}
        onDragLeave={() => {
          setIsHardwareFileBeingDraggedOverDropzone(
            false,
          );
        }}
        onDrop={handleHardwareFileDrop}
        className={[
          "flex min-h-[310px] flex-col items-center justify-center rounded-2xl border-2 border-dashed px-8 py-12 text-center transition-colors",
          isHardwareFileBeingDraggedOverDropzone
            ? "border-[var(--accent)] bg-[var(--accent-soft)]"
            : "border-[#bdcac6] bg-white",
        ].join(" ")}
      >
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-[var(--accent-soft)] text-[var(--accent-strong)]">
          <UploadCloud className="h-6 w-6" />
        </div>

        <h2 className="mt-6 text-xl font-semibold tracking-[-0.02em]">
          Drop STEP file here
        </h2>

        <p className="mt-2 max-w-sm text-sm leading-6 text-[var(--text-secondary)]">
          Import a scientific hardware assembly
          for LabClone hardware preparation.
        </p>

        <button
          type="button"
          onClick={() => {
            hardwareFileInputReference.current?.click();
          }}
          className="mt-6 rounded-full bg-[var(--accent)] px-5 py-2.5 text-sm font-semibold text-[#07130f] transition hover:bg-[#1ab994]"
        >
          Browse files
        </button>

        <p className="mt-4 text-xs text-[var(--text-tertiary)]">
          Supported formats: STEP (.step, .stp)
        </p>
      </div>

      {hardwareFileValidationMessage ? (
        <div className="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {hardwareFileValidationMessage}
        </div>
      ) : null}

      {selectedHardwareFile ? (
        <>
          <div className="mt-4 flex items-center justify-between gap-4 rounded-xl border border-[var(--panel-border)] bg-white px-4 py-3">
            <div className="flex min-w-0 items-center gap-3">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-[var(--accent-soft)] text-[var(--accent-strong)]">
                <FileBox className="h-5 w-5" />
              </div>

              <div className="min-w-0">
                <p className="truncate text-sm font-medium">
                  {selectedHardwareFile.name}
                </p>

                <p className="mt-0.5 text-xs text-[var(--text-secondary)]">
                  {formatHardwareFileSize(
                    selectedHardwareFile.size,
                  )}
                </p>
              </div>
            </div>

            <button
              type="button"
              aria-label="Remove selected hardware file"
              title="Remove selected hardware file"
              onClick={clearSelectedHardwareFile}
              className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-[var(--text-secondary)] transition hover:bg-[var(--surface-secondary)]"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          <div className="mt-6 flex justify-end">
            <button
              type="button"
              onClick={onContinueToHardwareSetup}
              className="rounded-full bg-[var(--text-primary)] px-5 py-2.5 text-sm font-semibold text-white transition hover:opacity-90"
            >
              Continue to Hardware Setup
            </button>
          </div>
        </>
      ) : null}

      <div className="mt-5 text-center">
        <p className="text-xs leading-5 text-[var(--text-secondary)]">
          STEP assemblies will be normalized into
          LabClone&apos;s canonical unit conventions
          when the hardware import backend is connected.
        </p>
      </div>
    </div>
  );
}

function formatHardwareFileSize(
  hardwareFileSizeInBytes: number,
) {
  const bytesPerKilobyte = 1024;
  const bytesPerMegabyte =
    bytesPerKilobyte * 1024;

  if (
    hardwareFileSizeInBytes >=
    bytesPerMegabyte
  ) {
    return `${(
      hardwareFileSizeInBytes /
      bytesPerMegabyte
    ).toFixed(1)} MB`;
  }

  if (
    hardwareFileSizeInBytes >=
    bytesPerKilobyte
  ) {
    return `${(
      hardwareFileSizeInBytes /
      bytesPerKilobyte
    ).toFixed(1)} KB`;
  }

  return `${hardwareFileSizeInBytes} bytes`;
}