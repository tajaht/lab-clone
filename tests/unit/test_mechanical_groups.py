import pytest

from labclone.cad.assembly import (
    CADManifest,
    CADPart,
)

from labclone.cad.mechanical_groups import (
    MechanicalPartGroup,
    build_mechanical_grouping_report,
)

from labclone.core import Transform


def _build_grouping_test_manifest() -> CADManifest:
    return CADManifest(
        component_id="cmp_grouping_fixture",

        source_file="grouping_fixture.step",

        source_sha256="abc123",

        assembly_root="root",

        parts=[
            CADPart(
                id="part_0000",

                name="base",

                assembly_path=[
                    "root",
                    "base",
                ],

                source_transform=Transform(),

                normalized_transform=Transform(),

                bounds_min=(
                    -0.005,
                    -0.005,
                    -0.005,
                ),

                bounds_max=(
                    0.005,
                    0.005,
                    0.005,
                ),

                visual_mesh=(
                    "meshes/part_0000.obj"
                ),
            ),

            CADPart(
                id="part_0001",

                name="sample_support",

                assembly_path=[
                    "root",
                    "sample_support",
                ],

                source_transform=Transform(),

                normalized_transform=Transform(),

                bounds_min=(
                    -0.005,
                    -0.005,
                    -0.005,
                ),

                bounds_max=(
                    0.005,
                    0.005,
                    0.005,
                ),

                visual_mesh=(
                    "meshes/part_0001.obj"
                ),
            ),

            CADPart(
                id="part_0002",

                name="unassigned_hardware",

                assembly_path=[
                    "root",
                    "unassigned_hardware",
                ],

                source_transform=Transform(),

                normalized_transform=Transform(),

                bounds_min=(
                    -0.005,
                    -0.005,
                    -0.005,
                ),

                bounds_max=(
                    0.005,
                    0.005,
                    0.005,
                ),

                visual_mesh=(
                    "meshes/part_0002.obj"
                ),
            ),
        ],
    )


def test_mechanical_groups_preserve_unassigned_parts():
    cad_manifest = (
        _build_grouping_test_manifest()
    )

    mechanical_grouping_report = (
        build_mechanical_grouping_report(
            cad_manifest,

            mechanical_groups=[
                MechanicalPartGroup(
                    group_identifier=(
                        "fixed_reference"
                    ),

                    group_role=(
                        "fixed_reference"
                    ),

                    part_identifiers=(
                        "part_0000",
                    ),

                    motion_assessment=(
                        "fixed"
                    ),

                    evidence_source=(
                        "manual_review"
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
                        "part_0001",
                    ),

                    motion_assessment=(
                        "motion_expected"
                    ),

                    evidence_source=(
                        "manual_review"
                    ),
                ),
            ],
        )
    )

    assert (
        mechanical_grouping_report
        .unassigned_part_identifiers
        == (
            "part_0002",
        )
    )


def test_mechanical_groups_reject_duplicate_part_assignment():
    cad_manifest = (
        _build_grouping_test_manifest()
    )

    with pytest.raises(
        ValueError,
        match="assigned to both",
    ):
        build_mechanical_grouping_report(
            cad_manifest,

            mechanical_groups=[
                MechanicalPartGroup(
                    group_identifier="group_a",

                    group_role="fixed",

                    part_identifiers=(
                        "part_0000",
                    ),

                    motion_assessment="fixed",

                    evidence_source=(
                        "manual_review"
                    ),
                ),

                MechanicalPartGroup(
                    group_identifier="group_b",

                    group_role="fixed",

                    part_identifiers=(
                        "part_0000",
                    ),

                    motion_assessment="fixed",

                    evidence_source=(
                        "manual_review"
                    ),
                ),
            ],
        )