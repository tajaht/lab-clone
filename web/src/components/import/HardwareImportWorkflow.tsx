"use client";

import { useState } from "react";

import { HardwareImportDropzone } from "@/components/import/HardwareImportDropzone";
import { HardwareSetupWorkspace } from "@/components/import/HardwareSetupWorkspace";

export function HardwareImportWorkflow() {
  const [
    selectedHardwareFile,
    setSelectedHardwareFile,
  ] = useState<File | null>(null);

  const [
    isHardwareSetupWorkspaceVisible,
    setIsHardwareSetupWorkspaceVisible,
  ] = useState(false);

  if (
    selectedHardwareFile &&
    isHardwareSetupWorkspaceVisible
  ) {
    return (
      <HardwareSetupWorkspace
        sourceHardwareFileName={
          selectedHardwareFile.name
        }
        onReturnToHardwareFileSelection={() => {
          setIsHardwareSetupWorkspaceVisible(
            false,
          );
        }}
      />
    );
  }

  return (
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
        <HardwareImportDropzone
          selectedHardwareFile={
            selectedHardwareFile
          }
          onSelectedHardwareFileChange={
            setSelectedHardwareFile
          }
          onContinueToHardwareSetup={() => {
            setIsHardwareSetupWorkspaceVisible(
              true,
            );
          }}
        />
      </div>
    </div>
  );
}