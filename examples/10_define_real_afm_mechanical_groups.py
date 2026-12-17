"""Define reviewed mechanical groups for the real EDU-AFM.

This script records evidence-backed mechanical grouping only.

It does not create Joint objects, infer joint axes, assign mass,
assign inertia, or compile MuJoCo articulation.
"""

from __future__ import annotations

from pathlib import Path

from labclone.cad import (
    CADManifest,
    MechanicalPartGroup,
    build_mechanical_grouping_report,
    save_mechanical_grouping_report,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    cad_manifest_file_path = (
        component_artifact_directory
        / "cad_manifest.json"
    )

    mechanical_grouping_file_path = (
        component_artifact_directory
        / "mechanical_interpretation"
        / "mechanical_groups.json"
    )

    cad_manifest = CADManifest.load(
        cad_manifest_file_path
    )

    mechanical_grouping_report = (
        build_mechanical_grouping_report(
            cad_manifest,

            mechanical_groups=[
                MechanicalPartGroup(
                    group_identifier=(
                        "fixed_instrument_reference"
                    ),

                    group_role=(
                        "fixed_instrument_base"
                    ),

                    part_identifiers=(
                        "part_0032",
                    ),

                    motion_assessment=(
                        "fixed_during_scan"
                    ),

                    evidence_source=(
                        "cad_report_and_edu_afm_manual"
                    ),

                    review_notes=(
                        "B4560A is the breadboard "
                        "reference structure.",

                        "The stage and optical "
                        "assemblies are mounted "
                        "relative to this structure.",
                    ),
                ),

                MechanicalPartGroup(
                    group_identifier=(
                        "stage_mechanism_container"
                    ),

                    group_role=(
                        "unresolved_internal_xyz_stage"
                    ),

                    part_identifiers=(
                        "part_0034",
                    ),

                    motion_assessment=(
                        "fixed_external_housing_"
                        "with_unresolved_internal_motion"
                    ),

                    evidence_source=(
                        "cad_report_and_edu_afm_manual"
                    ),

                    review_notes=(
                        "MAX311D/M is a real "
                        "three-axis positioning stage.",

                        "The imported vendor CAD "
                        "represents the stage as one "
                        "CAD occurrence.",

                        "Internal X, Y, and Z "
                        "carriages are therefore not "
                        "available as separate "
                        "LabClone CAD bodies.",

                        "Do not fabricate CAD-derived "
                        "joints inside this body.",
                    ),
                ),

                MechanicalPartGroup(
                    group_identifier=(
                        "moving_sample_support"
                    ),

                    group_role=(
                        "sample_motion_target"
                    ),

                    part_identifiers=(
                        "part_0036",
                    ),

                    motion_assessment=(
                        "expected_to_follow_"
                        "stage_xyz_motion"
                    ),

                    evidence_source=(
                        "cad_report_and_edu_afm_manual"
                    ),

                    review_notes=(
                        "HWM003 is the EDU-AFM "
                        "sample support.",

                        "The manual mounts HWM003 "
                        "on the MAX311D/M stage.",

                        "This real CAD body is the "
                        "appropriate terminal body "
                        "for later abstracted XYZ "
                        "stage motion.",
                    ),
                ),

                MechanicalPartGroup(
                    group_identifier=(
                        "fixed_probe_reference_assembly"
                    ),

                    group_role=(
                        "fixed_probe_and_cantilever_reference"
                    ),

                    part_identifiers=(
                        # AMA009 extension platform
                        "part_0035",

                        # AFM-MBCH-1M mounting block
                        "part_0040",

                        # KB25/M magnetic holder,
                        # bottom and top
                        "part_0070",
                        "part_0071",

                        # AFM-TPH-1M probe holder
                        "part_0039",

                        # AFM-TPH-2 counter piece
                        "part_0044",

                        # Actual cantilever CAD body
                        "part_0043",
                    ),

                    motion_assessment=(
                        "fixed_reference_during_scan"
                    ),

                    evidence_source=(
                        "cad_neighbor_graph_and_"
                        "edu_afm_manual"
                    ),

                    review_notes=(
                        "The CAD neighbor graph "
                        "reconstructs the probe-holder "
                        "assembly chain.",

                        "The EDU-AFM manual confirms "
                        "AFM-MBCH -> KB25 -> "
                        "AFM-TPH-1 -> AFM-TPH-2.",

                        "The completed probe holder "
                        "is attached to AMA009.",

                        "The cantilever is fixed in "
                        "AFM-TPH-1/AFM-TPH-2 during "
                        "normal scanning.",

                        "Fine cantilever deflection "
                        "belongs to the AFM scientific "
                        "model rather than a MuJoCo "
                        "rigid-body joint.",
                    ),
                ),
            ],
        )
    )

    saved_file_path = (
        save_mechanical_grouping_report(
            mechanical_grouping_report,
            mechanical_grouping_file_path,
        )
    )

    print(
        "[MECHANICAL GROUPING] component:",
        mechanical_grouping_report
        .component_identifier,
    )

    print(
        "[MECHANICAL GROUPING] reviewed groups:",
        len(
            mechanical_grouping_report.groups
        ),
    )

    for mechanical_group in (
        mechanical_grouping_report.groups
    ):
        print()

        print(
            "  ",
            mechanical_group.group_identifier,
        )

        print(
            "     role:",
            mechanical_group.group_role,
        )

        print(
            "     motion:",
            mechanical_group
            .motion_assessment,
        )

        print(
            "     parts:",
            ", ".join(
                mechanical_group
                .part_identifiers
            ),
        )

    print()

    print(
        "[MECHANICAL GROUPING] unassigned "
        "parts:",
        len(
            mechanical_grouping_report
            .unassigned_part_identifiers
        ),
    )

    print(
        "[MECHANICAL GROUPING] saved:",
        saved_file_path,
    )


if __name__ == "__main__":
    main()