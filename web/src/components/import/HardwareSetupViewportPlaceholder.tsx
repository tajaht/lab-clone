"use client";

import {
  Grid,
  OrbitControls,
} from "@react-three/drei";
import { Canvas } from "@react-three/fiber";

interface HardwareSetupViewportPlaceholderProps {
  selectedPreviewPartIdentifier: string;
}

export function HardwareSetupViewportPlaceholder({
  selectedPreviewPartIdentifier,
}: HardwareSetupViewportPlaceholderProps) {
  return (
    <div className="h-full min-h-[520px] w-full overflow-hidden bg-[#eef3f1]">
      <Canvas
        camera={{
          position: [5, 4, 6],
          fov: 42,
        }}
      >
        <ambientLight intensity={1.7} />

        <directionalLight
          position={[4, 7, 5]}
          intensity={2.4}
        />

        <HardwareSetupPreviewAssembly
          selectedPreviewPartIdentifier={
            selectedPreviewPartIdentifier
          }
        />

        <Grid
          args={[14, 14]}
          position={[0, -0.01, 0]}
          cellSize={0.5}
          cellThickness={0.6}
          sectionSize={2}
          sectionThickness={1}
          fadeDistance={15}
          infiniteGrid
        />

        <axesHelper args={[1.25]} />

        <OrbitControls
          makeDefault
          target={[0, 1.2, 0]}
        />
      </Canvas>
    </div>
  );
}

interface HardwareSetupPreviewAssemblyProps {
  selectedPreviewPartIdentifier: string;
}

function HardwareSetupPreviewAssembly({
  selectedPreviewPartIdentifier,
}: HardwareSetupPreviewAssemblyProps) {
  return (
    <group>
      <PreviewPartMesh
        previewPartIdentifier="base"
        selectedPreviewPartIdentifier={
          selectedPreviewPartIdentifier
        }
        position={[0, 0.18, 0]}
        dimensions={[3.8, 0.36, 2.6]}
      />

      <PreviewPartMesh
        previewPartIdentifier="x-stage"
        selectedPreviewPartIdentifier={
          selectedPreviewPartIdentifier
        }
        position={[0, 0.53, 0]}
        dimensions={[3.0, 0.28, 2.0]}
      />

      <PreviewPartMesh
        previewPartIdentifier="y-stage"
        selectedPreviewPartIdentifier={
          selectedPreviewPartIdentifier
        }
        position={[0, 0.83, 0]}
        dimensions={[2.4, 0.28, 1.55]}
      />

      <PreviewPartMesh
        previewPartIdentifier="z-stage"
        selectedPreviewPartIdentifier={
          selectedPreviewPartIdentifier
        }
        position={[0, 1.48, 0]}
        dimensions={[0.72, 1.0, 0.72]}
      />

      <PreviewPartMesh
        previewPartIdentifier="cantilever"
        selectedPreviewPartIdentifier={
          selectedPreviewPartIdentifier
        }
        position={[0.65, 2.05, 0]}
        dimensions={[1.8, 0.12, 0.28]}
      />

      <PreviewPartMesh
        previewPartIdentifier="detector"
        selectedPreviewPartIdentifier={
          selectedPreviewPartIdentifier
        }
        position={[-1.1, 2.45, 0]}
        dimensions={[0.8, 0.7, 0.8]}
      />

      <PreviewPartMesh
        previewPartIdentifier="sample"
        selectedPreviewPartIdentifier={
          selectedPreviewPartIdentifier
        }
        position={[0.6, 1.03, 0]}
        dimensions={[0.8, 0.08, 0.8]}
      />
    </group>
  );
}

interface PreviewPartMeshProps {
  previewPartIdentifier: string;
  selectedPreviewPartIdentifier: string;
  position: [number, number, number];
  dimensions: [number, number, number];
}

function PreviewPartMesh({
  previewPartIdentifier,
  selectedPreviewPartIdentifier,
  position,
  dimensions,
}: PreviewPartMeshProps) {
  const isPreviewPartSelected =
    previewPartIdentifier ===
    selectedPreviewPartIdentifier;

  return (
    <mesh position={position}>
      <boxGeometry args={dimensions} />

      <meshStandardMaterial
        color={
          isPreviewPartSelected
            ? "#13aa87"
            : "#aebdb8"
        }
        roughness={0.65}
        metalness={0.1}
      />
    </mesh>
  );
}