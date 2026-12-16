"use client";

import {
  Grid,
  OrbitControls,
} from "@react-three/drei";
import {
  Canvas,
  useFrame,
} from "@react-three/fiber";
import { useRef } from "react";
import type { Group } from "three";

export function ExperimentRunningViewport() {
  return (
    <div className="relative h-full min-h-[610px] w-full overflow-hidden bg-[#f5f8f7]">
      <div className="pointer-events-none absolute left-4 top-4 z-10 rounded-lg border border-[var(--panel-border)] bg-white/90 px-3 py-2 shadow-sm backdrop-blur">
        <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--text-tertiary)]">
          Execution view
        </p>

        <p className="mt-1 text-xs font-medium">
          AFM raster scan
        </p>

        <p className="mt-1 text-[10px] text-[var(--text-secondary)]">
          Frontend motion fixture
        </p>
      </div>

      <Canvas
        camera={{
          position: [4.8, 3.7, 5.4],
          fov: 40,
        }}
      >
        <ambientLight intensity={1.8} />

        <directionalLight
          position={[5, 8, 5]}
          intensity={2.2}
        />

        <AnimatedAfmExecutionFixture />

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
          target={[0, 1.05, 0]}
        />
      </Canvas>
    </div>
  );
}

function AnimatedAfmExecutionFixture() {
  const movingStageGroupReference =
    useRef<Group>(null);

  const cantileverTipGroupReference =
    useRef<Group>(null);

  useFrame(({ clock }) => {
    const elapsedAnimationTimeSeconds =
      clock.getElapsedTime();

    const rasterMotionPhase =
      elapsedAnimationTimeSeconds * 0.8;

    if (movingStageGroupReference.current) {
      movingStageGroupReference.current.position.x =
        Math.sin(rasterMotionPhase) * 0.7;

      movingStageGroupReference.current.position.z =
        Math.sin(
          rasterMotionPhase * 0.17,
        ) * 0.18;
    }

    if (cantileverTipGroupReference.current) {
      cantileverTipGroupReference.current.position.y =
        0.015 *
        Math.sin(
          elapsedAnimationTimeSeconds * 5,
        );
    }
  });

  return (
    <group>
      <mesh position={[0, 0.18, 0]}>
        <boxGeometry args={[3.8, 0.36, 2.6]} />

        <meshStandardMaterial
          color="#d3dcd9"
          roughness={0.72}
          metalness={0.05}
        />
      </mesh>

      <mesh position={[0, 0.52, 0]}>
        <boxGeometry args={[3.0, 0.28, 2.0]} />

        <meshStandardMaterial
          color="#c8d4d0"
          roughness={0.7}
          metalness={0.05}
        />
      </mesh>

      <group ref={movingStageGroupReference}>
        <mesh position={[0, 0.82, 0]}>
          <boxGeometry args={[2.25, 0.24, 1.5]} />

          <meshStandardMaterial
            color="#13aa87"
            roughness={0.68}
            metalness={0.04}
          />
        </mesh>

        <mesh position={[0, 1.0, 0]}>
          <boxGeometry args={[1.15, 0.08, 1.15]} />

          <meshStandardMaterial
            color="#dff1eb"
            roughness={0.78}
          />
        </mesh>

        <mesh position={[0, 1.055, 0]}>
          <boxGeometry args={[0.72, 0.025, 0.72]} />

          <meshStandardMaterial
            color="#6ccdb6"
            transparent
            opacity={0.55}
          />
        </mesh>
      </group>

      <mesh position={[0, 1.72, 0]}>
        <boxGeometry args={[0.62, 1.0, 0.62]} />

        <meshStandardMaterial
          color="#c5d1cd"
          roughness={0.7}
        />
      </mesh>

      <group
        ref={cantileverTipGroupReference}
        position={[0.7, 2.28, 0]}
      >
        <mesh>
          <boxGeometry args={[1.7, 0.1, 0.22]} />

          <meshStandardMaterial
            color="#aab9b4"
            roughness={0.6}
          />
        </mesh>

        <mesh position={[0.82, -0.18, 0]}>
          <coneGeometry
            args={[0.08, 0.28, 12]}
          />

          <meshStandardMaterial
            color="#556762"
            roughness={0.5}
          />
        </mesh>
      </group>
    </group>
  );
}