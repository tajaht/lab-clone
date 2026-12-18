"use client";

import {
  Grid,
  OrbitControls,
} from "@react-three/drei";
import { Canvas } from "@react-three/fiber";

type PredictedAxis =
  | "x"
  | "y"
  | "z"
  | null;

interface InterpretationConfigurationViewportProps {
  selectedComponentIdentifier: string;
  selectedPredictedAxis: PredictedAxis;
}

export function InterpretationConfigurationViewport({
  selectedComponentIdentifier,
  selectedPredictedAxis,
}: InterpretationConfigurationViewportProps) {
  return (
    <div className="relative h-full min-h-[610px] w-full overflow-hidden bg-[#f7faf9]">
      <div className="pointer-events-none absolute left-4 top-4 z-10 rounded-lg border border-[var(--panel-border)] bg-white/90 px-3 py-2 shadow-sm backdrop-blur">
        <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
          Selected component
        </p>

        <p className="mt-1 text-xs font-medium">
          {selectedComponentIdentifier}
        </p>

        <p className="mt-1 text-[10px] text-[var(--text-secondary)]">
          Predicted axis:{" "}
          {selectedPredictedAxis
            ? selectedPredictedAxis.toUpperCase()
            : "None"}
        </p>
      </div>

      <Canvas
        camera={{
          position: [4.5, 3.5, 5.2],
          fov: 40,
        }}
      >
        <ambientLight intensity={1.8} />

        <directionalLight
          position={[5, 8, 5]}
          intensity={2.2}
        />

        <InterpretationConfigurationPreviewAssembly
          selectedComponentIdentifier={
            selectedComponentIdentifier
          }
        />

        {selectedPredictedAxis ? (
          <PredictedAxisOverlay
            predictedAxis={
              selectedPredictedAxis
            }
          />
        ) : null}

        <ExperimentScanRegionPreview />

        <Grid
          args={[16, 16]}
          position={[0, -0.01, 0]}
          cellSize={0.5}
          cellThickness={0.45}
          sectionSize={2}
          sectionThickness={0.8}
          fadeDistance={16}
          infiniteGrid
        />

        <axesHelper args={[1.2]} />

        <OrbitControls
          makeDefault
          target={[0, 1.1, 0]}
        />
      </Canvas>
    </div>
  );
}

interface InterpretationConfigurationPreviewAssemblyProps {
  selectedComponentIdentifier: string;
}

function InterpretationConfigurationPreviewAssembly({
  selectedComponentIdentifier,
}: InterpretationConfigurationPreviewAssemblyProps) {
  return (
    <group>
      <PreviewComponentMesh
        componentIdentifier="base"
        selectedComponentIdentifier={
          selectedComponentIdentifier
        }
        position={[0, 0.18, 0]}
        dimensions={[3.8, 0.36, 2.6]}
      />

      <PreviewComponentMesh
        componentIdentifier="stage-x"
        selectedComponentIdentifier={
          selectedComponentIdentifier
        }
        position={[0, 0.53, 0]}
        dimensions={[3.0, 0.28, 2.0]}
      />

      <PreviewComponentMesh
        componentIdentifier="stage-y"
        selectedComponentIdentifier={
          selectedComponentIdentifier
        }
        position={[0, 0.83, 0]}
        dimensions={[2.4, 0.28, 1.55]}
      />

      <PreviewComponentMesh
        componentIdentifier="stage-z"
        selectedComponentIdentifier={
          selectedComponentIdentifier
        }
        position={[0, 1.48, 0]}
        dimensions={[0.72, 1.0, 0.72]}
      />

      <PreviewComponentMesh
        componentIdentifier="cantilever"
        selectedComponentIdentifier={
          selectedComponentIdentifier
        }
        position={[0.65, 2.05, 0]}
        dimensions={[1.8, 0.12, 0.28]}
      />

      <PreviewComponentMesh
        componentIdentifier="sample-01"
        selectedComponentIdentifier={
          selectedComponentIdentifier
        }
        position={[0.6, 1.03, 0]}
        dimensions={[0.8, 0.08, 0.8]}
      />
    </group>
  );
}

interface PreviewComponentMeshProps {
  componentIdentifier: string;
  selectedComponentIdentifier: string;
  position: [number, number, number];
  dimensions: [number, number, number];
}

function PreviewComponentMesh({
  componentIdentifier,
  selectedComponentIdentifier,
  position,
  dimensions,
}: PreviewComponentMeshProps) {
  const isComponentSelected =
    componentIdentifier ===
    selectedComponentIdentifier;

  return (
    <mesh position={position}>
      <boxGeometry args={dimensions} />

      <meshStandardMaterial
        color={
          isComponentSelected
            ? "#13aa87"
            : "#c3cfcb"
        }
        roughness={0.7}
        metalness={0.06}
      />
    </mesh>
  );
}

interface PredictedAxisOverlayProps {
  predictedAxis: Exclude<
    PredictedAxis,
    null
  >;
}

function PredictedAxisOverlay({
  predictedAxis,
}: PredictedAxisOverlayProps) {
  const axisOverlayDimensionsByAxis: Record<
    Exclude<PredictedAxis, null>,
    [number, number, number]
  > = {
    x: [2.8, 0.045, 0.045],
    y: [0.045, 2.8, 0.045],
    z: [0.045, 0.045, 2.8],
  };

  return (
    <mesh position={[0, 1.3, 0]}>
      <boxGeometry
        args={
          axisOverlayDimensionsByAxis[
            predictedAxis
          ]
        }
      />

      <meshStandardMaterial
        color="#13aa87"
        emissive="#08775f"
        emissiveIntensity={0.35}
      />
    </mesh>
  );
}

function ExperimentScanRegionPreview() {
  return (
    <mesh position={[0.6, 1.09, 0]}>
      <boxGeometry args={[0.65, 0.025, 0.65]} />

      <meshStandardMaterial
        color="#48bca2"
        transparent
        opacity={0.32}
      />
    </mesh>
  );
}