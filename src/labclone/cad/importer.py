"""STEP import without articulation inference."""

import hashlib
import logging

from pathlib import Path

from .assembly import CADManifest, CADPart
from .mesh import write_obj

from .normalize import (
    location_to_transform,
    millimeters_to_meters,
)


logger = logging.getLogger(__name__)


class CADImportError(RuntimeError):
    pass


def import_cad(
    path: str | Path,
    output_dir: str | Path,
    *,
    component_id: str,
    tolerance_mm: float = 0.1,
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

            cad_assembly = cq.Assembly.importStep(
                str(step_file_path),
                unit="MM",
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

            if len(standalone_solids) != 1:

                raise CADImportError(
                    "Non-assembly STEP must contain "
                    "exactly one solid"
                ) from assembly_error

            cad_assembly = cq.Assembly(
                standalone_solids[0],
                name="single_solid",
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

                cad_vertices, mesh_faces = (
                    part_shape.tessellate(
                        tolerance_mm
                    )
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

        cad_manifest.save(
            output_directory / "cad_manifest.json"
        )

        logger.info(
            "[CAD] Imported %d parts",
            len(imported_parts),
        )

        return cad_manifest

    except Exception as import_error:

        raise CADImportError(
            f"CAD import failed for "
            f"{step_file_path}: {import_error}"
        ) from import_error