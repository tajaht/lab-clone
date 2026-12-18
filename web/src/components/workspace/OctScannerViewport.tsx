"use client";

import {
  Suspense,
  useMemo,
} from "react";

import {
  Bounds,
  Grid,
  OrbitControls,
} from "@react-three/drei";

import {
  Canvas,
  useLoader,
} from "@react-three/fiber";

import {
  Mesh,
  MeshStandardMaterial,
} from "three";

import {
  OBJLoader,
} from "three/examples/jsm/loaders/OBJLoader.js";


export function OctScannerViewport() {
  return (
    <div className="h-[420px] overflow-hidden rounded-xl border border-[var(--panel-border)] bg-[#edf3f1]">
      <Canvas
        camera={{
          position: [
            1.6,
            1.1,
            1.6,
          ],
          fov: 42,
        }}
        shadows
      >
        <ambientLight
          intensity={1.8}
        />

        <directionalLight
          position={[
            3,
            5,
            4,
          ]}
          intensity={2.0}
        />

        <directionalLight
          position={[
            -3,
            2,
            -2,
          ]}
          intensity={1.0}
        />

        <Suspense fallback={null}>
          <Bounds
            fit
            clip
            observe
            margin={1.25}
          >
            <OctScannerCadModel />
          </Bounds>
        </Suspense>

        <Grid
          infiniteGrid
          fadeDistance={6}
          fadeStrength={2}
          cellSize={0.1}
          sectionSize={0.5}
        />

        <OrbitControls
          makeDefault
        />
      </Canvas>
    </div>
  );
}


function OctScannerCadModel() {
  const importedOctScannerObject =
    useLoader(
      OBJLoader,
      (
        "/demo/thorlabs-oct/"
        + "octg9-scanner-cad-derived.obj"
      ),
    );

  const displayOctScannerObject =
    useMemo(
      () => {
        const clonedOctScannerObject =
          importedOctScannerObject.clone(
            true,
          );

        const octScannerMaterial =
          new MeshStandardMaterial({
            color: "#d8dddb",
            roughness: 0.68,
            metalness: 0.08,
          });

        clonedOctScannerObject.traverse(
          (
            objectChild,
          ) => {
            if (
              objectChild
              instanceof Mesh
            ) {
              objectChild.material =
                octScannerMaterial;

              objectChild.castShadow =
                true;

              objectChild.receiveShadow =
                true;
            }
          },
        );

        return clonedOctScannerObject;
      },
      [
        importedOctScannerObject,
      ],
    );

  return (
    <primitive
      object={
        displayOctScannerObject
      }
    />
  );
}