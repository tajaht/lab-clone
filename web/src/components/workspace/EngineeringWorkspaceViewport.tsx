"use client";

import {
  Grid,
  OrbitControls,
} from "@react-three/drei";
import { Canvas } from "@react-three/fiber";

interface EngineeringWorkspaceViewportProps {
  selectedComponentIdentifier: string;
}

export function EngineeringWorkspaceViewport({
  selectedComponentIdentifier,
}: EngineeringWorkspaceViewportProps) {
  return (
    <div className="h-full min-h-[560px] w-full overflow-hidden bg-[#f8faf9]">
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

        <EngineeringWorkspacePreviewAssembly
          selectedComponentIdentifier={
            selectedComponentIdentifier
          }
        />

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

interface EngineeringWorkspacePreviewAssemblyProps {
  selectedComponentIdentifier: string;
}

function EngineeringWorkspacePreviewAssembly({
  selectedComponentIdentifier,
}: EngineeringWorkspacePreviewAssemblyProps) {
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
            : "#c1ceca"
        }
        roughness={0.72}
        metalness={0.06}
      />
    </mesh>
  );
}