"""Lightweight STEP assembly loading for large scientific CAD files.

This reader preserves assembly hierarchy, component names, transforms,
and solid geometry while intentionally skipping expensive face/subshape
metadata reconstruction.
"""

from __future__ import annotations

from pathlib import Path

import cadquery as cq

from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import (
    TDF_Label,
    TDF_LabelSequence,
)
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool

from cadquery.occ_impl.geom import Location
from cadquery.occ_impl.shapes import Shape


class STEPAssemblyReadError(RuntimeError):
    """Raised when a STEP assembly cannot be loaded safely."""


def _get_label_name(
    label: TDF_Label,
) -> str:
    """Return the XCAF name associated with a label."""

    label_name_attribute = TDataStd_Name()

    if not label.IsAttribute(
        TDataStd_Name.GetID_s()
    ):
        return ""

    label.FindAttribute(
        TDataStd_Name.GetID_s(),
        label_name_attribute,
    )

    return str(
        label_name_attribute
        .Get()
        .ToExtString()
    )


def _process_assembly_label_geometry_only(
    *,
    shape_tool,
    source_assembly_label: TDF_Label,
    destination_cadquery_assembly: cq.Assembly,
    processed_component_counter: list[int],
) -> None:
    """Recursively reconstruct assembly geometry without subshape metadata."""

    component_labels = TDF_LabelSequence()

    shape_tool.GetComponents_s(
        source_assembly_label,
        component_labels,
    )

    for component_label_index in range(
        component_labels.Length()
    ):
        component_label = component_labels.Value(
            component_label_index + 1
        )

        component_occurrence_name = (
            _get_label_name(
                component_label
            )
        )

        component_location = (
            shape_tool.GetLocation_s(
                component_label
            )
        )

        cadquery_component_location = (
            Location(component_location)
            if component_location
            else Location()
        )

        if not shape_tool.IsReference_s(
            component_label
        ):
            continue

        referenced_shape_label = TDF_Label()

        shape_tool.GetReferredShape_s(
            component_label,
            referenced_shape_label,
        )

        referenced_shape_name = (
            _get_label_name(
                referenced_shape_label
            )
        )

        if (
            component_occurrence_name.startswith(
                "NAUO"
            )
            and referenced_shape_name
        ):
            component_display_name = (
                f"{referenced_shape_name}"
                f"__{component_occurrence_name}"
            )

        elif component_occurrence_name:
            component_display_name = (
                component_occurrence_name
            )

        elif referenced_shape_name:
            component_display_name = (
                referenced_shape_name
            )

        else:
            component_display_name = (
                "unnamed_component_"
                f"{processed_component_counter[0] + 1:04d}"
            )

        processed_component_counter[0] += 1

        if (
            processed_component_counter[0] <= 5
            or processed_component_counter[0] % 10 == 0
        ):
            print(
                "[CAD] reconstructed "
                f"{processed_component_counter[0]} "
                "assembly occurrences",
                flush=True,
            )

        if shape_tool.IsAssembly_s(
            referenced_shape_label
        ):
            referenced_assembly_name = (
                _get_label_name(
                    referenced_shape_label
                )
            )

            if not referenced_assembly_name:
                referenced_assembly_name = (
                    component_occurrence_name
                )

            child_cadquery_assembly = (
                cq.Assembly(
                    name=referenced_assembly_name
                )
            )

            _process_assembly_label_geometry_only(
                shape_tool=shape_tool,
                source_assembly_label=(
                    referenced_shape_label
                ),
                destination_cadquery_assembly=(
                    child_cadquery_assembly
                ),
                processed_component_counter=(
                    processed_component_counter
                ),
            )

            destination_cadquery_assembly.add(
                child_cadquery_assembly,
                loc=cadquery_component_location,
                name=referenced_assembly_name,
            )

            continue

        if shape_tool.IsSimpleShape_s(
            referenced_shape_label
        ):
            referenced_topological_shape = (
                shape_tool.GetShape_s(
                    referenced_shape_label
                )
            )

            cadquery_shape = Shape.cast(
                referenced_topological_shape
            )
            

            # Preserve CadQuery's special handling for STEP files
            # generated by CadQuery itself.
            if component_occurrence_name.endswith(
                "_part"
            ):
                destination_cadquery_assembly.obj = (
                    cadquery_shape
                )

                destination_cadquery_assembly.loc = (
                    cadquery_component_location
                )

            else:
                destination_cadquery_assembly.add(
                    cadquery_shape,
                    loc=cadquery_component_location,
                    name=component_display_name,
                )


def import_step_assembly_geometry_only(
    source_step_file_path: str | Path,
    *,
    assumed_length_unit: str = "MM",
) -> cq.Assembly:
    """Load a STEP assembly without face-level metadata reconstruction.

    Preserved:
        - assembly hierarchy
        - component/product names
        - component transforms
        - solid geometry

    Intentionally omitted:
        - face/subshape names
        - face/subshape colors
        - face/subshape layers
        - SHUO metadata
        - validation-property metadata
    """

    source_step_file_path = Path(
        source_step_file_path
    )

    if not source_step_file_path.is_file():
        raise STEPAssemblyReadError(
            "STEP source file does not exist: "
            f"{source_step_file_path}"
        )

    print(
        "[CAD] creating lightweight STEP/XCAF reader",
        flush=True,
    )

    step_reader = STEPCAFControl_Reader()

    # Keep product/component names because LabClone uses them
    # for hardware identification and inspection.
    step_reader.SetNameMode(True)

    # Skip metadata that LabClone does not currently require.
    step_reader.SetColorMode(False)
    step_reader.SetLayerMode(False)
    step_reader.SetSHUOMode(False)
    step_reader.SetPropsMode(False)

    # These modes exist in the OCP version bundled with
    # CadQuery 2.8 / OCCT 7.9.
    step_reader.SetMetaMode(False)
    step_reader.SetProductMetaMode(False)
    step_reader.SetGDTMode(False)
    step_reader.SetMatMode(False)
    step_reader.SetViewMode(False)

    Interface_Static.SetIVal_s(
        "read.stepcaf.subshapes.name",
        0,
    )

    Interface_Static.SetCVal_s(
        "xstep.cascade.unit",
        assumed_length_unit.upper(),
    )

    try:
        print(
            "[CAD] reading STEP file",
            flush=True,
        )

        step_read_status = (
            step_reader.ReadFile(
                str(source_step_file_path)
            )
        )

        if (
            step_read_status
            != IFSelect_RetDone
        ):
            raise STEPAssemblyReadError(
                "OpenCascade failed to read STEP file: "
                f"{source_step_file_path}"
            )

        print(
            "[CAD] STEP syntax/model read completed",
            flush=True,
        )

        xcaf_document = TDocStd_Document(
            TCollection_ExtendedString(
                "LabCloneSTEPImport"
            )
        )

        print(
            "[CAD] transferring STEP model to XCAF document",
            flush=True,
        )

        transfer_succeeded = (
            step_reader.Transfer(
                xcaf_document
            )
        )

        if not transfer_succeeded:
            raise STEPAssemblyReadError(
                "OpenCascade failed to transfer "
                "STEP model into XCAF"
            )

        print(
            "[CAD] XCAF transfer completed",
            flush=True,
        )

        shape_tool = (
            XCAFDoc_DocumentTool
            .ShapeTool_s(
                xcaf_document.Main()
            )
        )

        top_level_shape_labels = (
            TDF_LabelSequence()
        )

        shape_tool.GetFreeShapes(
            top_level_shape_labels
        )

        top_level_shape_count = (
            top_level_shape_labels.Length()
        )

        print(
            "[CAD] discovered "
            f"{top_level_shape_count} "
            "top-level XCAF shape(s)",
            flush=True,
        )

        if top_level_shape_count != 1:
            raise STEPAssemblyReadError(
                "Geometry-only importer currently "
                "requires exactly one top-level "
                "assembly; found "
                f"{top_level_shape_count}"
            )

        top_level_assembly_label = (
            top_level_shape_labels.Value(1)
        )

        if shape_tool.IsReference_s(
            top_level_assembly_label
        ):
            referred_top_level_label = (
                TDF_Label()
            )

            shape_tool.GetReferredShape_s(
                top_level_assembly_label,
                referred_top_level_label,
            )

            top_level_assembly_label = (
                referred_top_level_label
            )

        if not shape_tool.IsAssembly_s(
            top_level_assembly_label
        ):
            raise STEPAssemblyReadError(
                "Top-level STEP object is not "
                "an assembly"
            )

        top_level_assembly_name = (
            _get_label_name(
                top_level_assembly_label
            )
        )

        if not top_level_assembly_name:
            top_level_assembly_name = (
                source_step_file_path.stem
            )

        print(
            "[CAD] top-level assembly: "
            f"{top_level_assembly_name}",
            flush=True,
        )

        imported_cadquery_assembly = (
            cq.Assembly(
                name=top_level_assembly_name
            )
        )

        top_level_location = (
            shape_tool.GetLocation_s(
                top_level_assembly_label
            )
        )

        if top_level_location:
            imported_cadquery_assembly.loc = (
                Location(
                    top_level_location
                )
            )

        processed_component_counter = [0]

        print(
            "[CAD] reconstructing assembly "
            "without subshape metadata",
            flush=True,
        )

        _process_assembly_label_geometry_only(
            shape_tool=shape_tool,
            source_assembly_label=(
                top_level_assembly_label
            ),
            destination_cadquery_assembly=(
                imported_cadquery_assembly
            ),
            processed_component_counter=(
                processed_component_counter
            ),
        )

        print(
            "[CAD] lightweight assembly reconstruction "
            "completed with "
            f"{processed_component_counter[0]} "
            "component occurrences",
            flush=True,
        )

        return imported_cadquery_assembly

    finally:
        # CadQuery's normal assembly importer expects this global
        # OpenCascade setting enabled, so restore it.
        Interface_Static.SetIVal_s(
            "read.stepcaf.subshapes.name",
            1,
        )