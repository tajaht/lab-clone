"""STEP import without articulation inference."""

import hashlib
import time
import logging

from pathlib import Path

from .assembly import CADManifest, CADPart
from .mesh import write_obj

from .normalize import (
    location_to_transform,
    millimeters_to_meters,
)

from typing import Literal

from labclone.cad.step_assembly_reader import (
    import_step_assembly_geometry_only,
)


logger = logging.getLogger(__name__)

STEPAssemblyImportMode = Literal[
    "standard",
    "geometry_only",
]
class CADImportError(RuntimeError):
    pass


def import_cad(
    path: str | Path,
    output_dir: str | Path,
    *,
    component_id: str,
    tolerance_mm: float = 0.1,
    step_assembly_import_mode: (
        STEPAssemblyImportMode
    ) = "standard",
) -> CADManifest:

    """
    Export part-local meshes and a
    component-relative CAD manifest.
    """

    import cadquery as cq

    step_file_path = Path(path)

    output_directory = Path(output_dir)

    if not step_file_path.is_file():

        raise CADImportError(
            f"STEP file not found: {step_file_path}"
        )

    if tolerance_mm <= 0:

        raise ValueError(
            "tolerance_mm must be positive"
        )

    if (
        output_directory.exists()
        and any(output_directory.iterdir())
    ):

        raise CADImportError(
            f"Use an empty output directory: "
            f"{output_directory}"
        )

    try:

        # First attempt to preserve the CAD assembly.
        try:

            if step_assembly_import_mode == "standard":
                print(
                    "[CAD] using standard CadQuery STEP importer",
                    flush=True,
                )

                cad_assembly = cq.Assembly.importStep(
                    str(step_file_path),
                    unit="MM",
                )

            elif (
                step_assembly_import_mode
                == "geometry_only"
            ):
                print(
                    "[CAD] using geometry-only "
                    "large-assembly STEP importer",
                    flush=True,
                )

                cad_assembly = (
                    import_step_assembly_geometry_only(
                        step_file_path,
                        assumed_length_unit="MM",
                    )
                )

            else:
                raise CADImportError(
                    "Unknown STEP assembly import mode: "
                    f"{step_assembly_import_mode!r}"
                )

            print(
                "[CAD] STEP assembly loaded; "
                "starting LabClone part extraction",
                flush=True,
            )

        except ValueError as assembly_error:

            # CadQuery's standalone-solid fallback.
            if (
                str(assembly_error)
                != "Step file does not contain an assembly"
            ):
                raise

            standalone_solids = (
                cq.importers.importStep(
                    str(step_file_path),
                    unit="MM",
                )
                .solids()
                .vals()
            )

            if not standalone_solids:
                raise CADImportError(
                    "Non-assembly STEP contains no solids"
                ) from assembly_error

            if len(standalone_solids) == 1:
                cad_assembly = cq.Assembly(
                    standalone_solids[0],
                    name="single_solid",
                )
            else:
                print(
                    "[CAD] non-assembly STEP contains "
                    f"{len(standalone_solids)} solids; "
                    "creating flat multi-solid component",
                    flush=True,
                )

                cad_assembly = cq.Assembly(
                    name="flat_multi_solid_step",
                )

                for (
                    standalone_solid_index,
                    standalone_solid,
                ) in enumerate(
                    standalone_solids
                ):
                    cad_assembly.add(
                        standalone_solid,
                        name=(
                            "standalone_solid_"
                            f"{standalone_solid_index:04d}"
                        ),
                    )

        (output_directory / "meshes").mkdir(
            parents=True,
            exist_ok=True,
        )

        imported_parts: list[CADPart] = []

        def traverse_assembly(
            assembly_node,
            parent_location,
            ancestor_names,
        ):

            component_relative_location = (
                parent_location
                * assembly_node.loc
            )

            assembly_path = [
                *ancestor_names,
                assembly_node.name,
            ]

            for part_shape in assembly_node.shapes:

                part_id = (
                    f"part_{len(imported_parts):04d}"
                )

                print(
                    "[CAD] tessellating "
                    f"{part_id} "
                    f"from assembly node "
                    f"{assembly_node.name!r} "
                    f"at tolerance "
                    f"{tolerance_mm} mm",
                    flush=True,
                )

                tessellation_start_time_seconds = (
                    time.perf_counter()
                )

                cad_vertices, mesh_faces = (
                    part_shape.tessellate(
                        tolerance_mm
                    )
                )

                tessellation_elapsed_time_seconds = (
                    time.perf_counter()
                    - tessellation_start_time_seconds
                )

                print(
                    "[CAD] tessellated "
                    f"{part_id} "
                    f"from {assembly_node.name!r}: "
                    f"{len(cad_vertices)} vertices, "
                    f"{len(mesh_faces)} triangles "
                    f"in "
                    f"{tessellation_elapsed_time_seconds:.2f} s",
                    flush=True,
                )

                mesh_vertices_m = (
                    millimeters_to_meters([
                        vertex.toTuple()
                        for vertex in cad_vertices
                    ])
                )

                if (
                    not len(mesh_vertices_m)
                    or not len(mesh_faces)
                ):

                    raise CADImportError(
                        f"Empty mesh: {assembly_path}"
                    )

                relative_mesh_path = (
                    f"meshes/{part_id}.obj"
                )

                write_obj(
                    output_directory
                    / relative_mesh_path,
                    mesh_vertices_m,
                    mesh_faces,
                )

                print(
                    "[CAD] wrote visual mesh "
                    f"{relative_mesh_path}",
                    flush=True,
                )

                imported_parts.append(
                    CADPart(
                        id=part_id,
                        name=assembly_node.name,
                        assembly_path=assembly_path,

                        source_transform=(
                            location_to_transform(
                                assembly_node.loc
                            )
                        ),

                        normalized_transform=(
                            location_to_transform(
                                component_relative_location
                            )
                        ),

                        bounds_min=tuple(
                            mesh_vertices_m.min(axis=0)
                        ),

                        bounds_max=tuple(
                            mesh_vertices_m.max(axis=0)
                        ),

                        visual_mesh=relative_mesh_path,
                    )
                )

            for child_node in assembly_node.children:

                traverse_assembly(
                    child_node,
                    component_relative_location,
                    assembly_path,
                )

        print(
            "[CAD] starting visual mesh generation",
            flush=True,
        )            

        traverse_assembly(
            cad_assembly,
            cq.Location(),
            [],
        )

        if not imported_parts:

            raise CADImportError(
                "No geometric parts found"
            )

        cad_manifest = CADManifest(
            component_id=component_id,

            source_file=step_file_path.name,

            source_sha256=hashlib.sha256(
                step_file_path.read_bytes()
            ).hexdigest(),

            assembly_root=cad_assembly.name,

            parts=imported_parts,
        )

        print(
            "[CAD] writing CAD manifest",
            flush=True,
        )
        
        cad_manifest.save(
            output_directory / "cad_manifest.json"
        )

        logger.info(
            "[CAD] Imported %d parts",
            len(imported_parts),
        )

        print(
            "[CAD] CAD import completed",
            flush=True,
        )
        
        return cad_manifest

    except Exception as import_error:

        raise CADImportError(
            f"CAD import failed for "
            f"{step_file_path}: {import_error}"
        ) from import_error