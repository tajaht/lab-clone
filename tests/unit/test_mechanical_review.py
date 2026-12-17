from labclone.cad.assembly import (
    CADManifest,
    CADPart,
)

from labclone.cad.mechanical_review import (
    MechanicalReviewSeed,
    build_mechanical_review_report,
)

from labclone.core import Transform


def test_mechanical_review_preserves_unknown_articulation():
    cad_manifest = CADManifest(
        component_id="cmp_review_fixture",

        source_file="review_fixture.step",

        source_sha256="abc123",

        assembly_root="root",

        parts=[
            CADPart(
                id="part_0000",

                name="base__NAUO1",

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

                name="candidate_stage__NAUO2",

                assembly_path=[
                    "root",
                    "candidate_stage",
                ],

                source_transform=Transform(
                    translation=(
                        0.0105,
                        0.0,
                        0.0,
                    )
                ),

                normalized_transform=Transform(
                    translation=(
                        0.0105,
                        0.0,
                        0.0,
                    )
                ),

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

                name="distant_part__NAUO3",

                assembly_path=[
                    "root",
                    "distant_part",
                ],

                source_transform=Transform(
                    translation=(
                        0.100,
                        0.0,
                        0.0,
                    )
                ),

                normalized_transform=Transform(
                    translation=(
                        0.100,
                        0.0,
                        0.0,
                    )
                ),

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

    mechanical_review_report = (
        build_mechanical_review_report(
            cad_manifest,

            review_seed_by_part_identifier={
                "part_0001": (
                    MechanicalReviewSeed(
                        review_priority="high",

                        review_category=(
                            "motion_review_candidate"
                        ),

                        heuristic_reasons=(
                            "Explicit test review seed",
                        ),
                    )
                )
            },

            adjacency_proximity_threshold_meters=(
                0.001
            ),
        )
    )

    review_record_by_part_identifier = {
        mechanical_review_record
        .part_identifier: mechanical_review_record

        for mechanical_review_record
        in mechanical_review_report.parts
    }

    stage_review_record = (
        review_record_by_part_identifier[
            "part_0001"
        ]
    )

    assert (
        stage_review_record.review_priority
        == "high"
    )

    assert (
        stage_review_record.motion_assessment
        == "unknown"
    )

    assert (
        stage_review_record.candidate_joint_type
        is None
    )

    assert (
        stage_review_record
        .candidate_joint_axis_component_frame
        is None
    )

    candidate_neighbor_identifiers = {
        candidate_neighbor.part_identifier

        for candidate_neighbor
        in stage_review_record.candidate_neighbors
    }

    assert (
        "part_0000"
        in candidate_neighbor_identifiers
    )

    assert (
        "part_0002"
        not in candidate_neighbor_identifiers
    )