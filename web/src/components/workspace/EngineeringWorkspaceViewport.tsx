"use client";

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
  Suspense,
  useEffect,
  useMemo,
} from "react";
import {
  Color,
  Group,
  Mesh,
  MeshStandardMaterial,
} from "three";
import { OBJLoader } from "three/examples/jsm/loaders/OBJLoader.js";


interface EngineeringWorkspaceViewportProps {
  selectedComponentIdentifier: string;
}


export function EngineeringWorkspaceViewport({
  selectedComponentIdentifier,
}: EngineeringWorkspaceViewportProps) {
  return (
    <div
      data-selected-component={
        selectedComponentIdentifier
      }
      className="h-full min-h-[520px] w-full bg-[#eef3f1]"
    >
      <Canvas
        camera={{
          position: [
            1.4,
            1.0,
            1.6,
          ],
          fov: 38,
          near: 0.001,
          far: 100,
        }}
      >
        <color
          attach="background"
          args={["#eef3f1"]}
        />

        <ambientLight
          intensity={1.6}
        />

        <directionalLight
          position={[
            2.5,
            4,
            3,
          ]}
          intensity={2.5}
        />

        <directionalLight
          position={[
            -3,
            1.5,
            -2,
          ]}
          intensity={1.2}
        />

        <Suspense fallback={null}>
          <Bounds
            fit
            clip
            observe
            margin={1.15}
          >
            <CadDerivedEduAfmAssembly />
          </Bounds>
        </Suspense>

        <Grid
          position={[
            0,
            -0.24,
            0,
          ]}
          args={[
            4,
            4,
          ]}
          cellSize={0.05}
          cellThickness={0.6}
          cellColor="#c9d5d1"
          sectionSize={0.25}
          sectionThickness={1}
          sectionColor="#9fb3ad"
          fadeDistance={4}
          fadeStrength={1}
          infiniteGrid
        />

        <OrbitControls
          makeDefault
          enableDamping
          dampingFactor={0.08}
        />
      </Canvas>
    </div>
  );
}


function CadDerivedEduAfmAssembly() {
  const loadedObject = useLoader(
    OBJLoader,
    "/demo/edu-afm/edu-afm-cad-derived.obj",
  );

  const displayObject = useMemo(
    () => loadedObject.clone(true),
    [
      loadedObject,
    ],
  );

  useEffect(() => {
    const defaultHardwareMaterial =
      new MeshStandardMaterial({
        color: new Color(
          "#aeb9b5",
        ),
        roughness: 0.58,
        metalness: 0.22,
      });

    displayObject.traverse(
      (
        sceneObject,
      ) => {
        if (
          sceneObject instanceof Mesh
        ) {
          sceneObject.material =
            defaultHardwareMaterial;

          sceneObject.castShadow = true;
          sceneObject.receiveShadow = true;
        }
      },
    );

    return () => {
      defaultHardwareMaterial.dispose();
    };
  }, [
    displayObject,
  ]);

  return (
    <group
        rotation={[
            0,
            0,
            0,
        ]}
        >
      <primitive
        object={
          displayObject as Group
        }
      />
    </group>
  );
}