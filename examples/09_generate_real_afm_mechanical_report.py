"""Generate the first mechanical-interpretation report for the real EDU-AFM."""

from __future__ import annotations

from collections import Counter

from pathlib import Path

from labclone.cad import (
    CADManifest,
    MechanicalReviewSeed,
    build_mechanical_review_report,
    save_mechanical_review_report,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)


def _create_afm_review_seed(
    part_identifier: str,
    part_name: str,
) -> MechanicalReviewSeed | None:
    """Prioritize parts for review without assigning articulation."""

    normalized_part_name = (
        part_name.upper()
    )

    if "MAX311D" in normalized_part_name:
        return MechanicalReviewSeed(
            review_priority="high",

            review_category=(
                "positioning_stage_candidate"
            ),

            heuristic_reasons=(
                "Part name identifies the MAX311D "
                "positioning-stage assembly.",
                "Stage hardware is mechanically "
                "important for executable AFM motion.",
            ),
        )

    if "CANTILEVER" in normalized_part_name:
        return MechanicalReviewSeed(
            review_priority="high",

            review_category=(
                "cantilever_candidate"
            ),

            heuristic_reasons=(
                "Part name explicitly identifies "
                "cantilever hardware.",
            ),
        )

    if "AFM-TPH" in normalized_part_name:
        return MechanicalReviewSeed(
            review_priority="high",

            review_category=(
                "probe_holder_candidate"
            ),

            heuristic_reasons=(
                "Part name explicitly identifies "
                "AFM probe-holder hardware.",
            ),
        )

    if "AFM-MBCH" in normalized_part_name:
        return MechanicalReviewSeed(
            review_priority="high",

            review_category=(
                "cantilever_mount_candidate"
            ),

            heuristic_reasons=(
                "Part name explicitly identifies "
                "AFM cantilever-mount hardware.",
            ),
        )

    if (
        "_AFM" in normalized_part_name
        or "AFM_" in normalized_part_name
    ):
        return MechanicalReviewSeed(
            review_priority="medium",

            review_category=(
                "afm_named_hardware_candidate"
            ),

            heuristic_reasons=(
                "Vendor part name explicitly marks "
                "the hardware as AFM-related.",
            ),
        )

    if (
        "ISO 4762" in normalized_part_name
        or "WASHER DIN" in normalized_part_name
    ):
        return MechanicalReviewSeed(
            review_priority="low",

            review_category=(
                "fastener_or_washer"
            ),

            heuristic_reasons=(
                "Part name identifies standard "
                "fastener hardware.",
                "Fasteners are low priority for "
                "initial articulation review.",
            ),
        )

    return None


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    cad_manifest_file_path = (
        component_artifact_directory
        / "cad_manifest.json"
    )

    report_output_directory = (
        component_artifact_directory
        / "mechanical_interpretation"
    )

    cad_manifest = CADManifest.load(
        cad_manifest_file_path
    )

    review_seed_by_part_identifier = {}

    for cad_part_record in (
        cad_manifest.parts
    ):
        mechanical_review_seed = (
            _create_afm_review_seed(
                cad_part_record.id,
                cad_part_record.name,
            )
        )

        if mechanical_review_seed is not None:
            review_seed_by_part_identifier[
                cad_part_record.id
            ] = mechanical_review_seed

    mechanical_review_report = (
        build_mechanical_review_report(
            cad_manifest,

            review_seed_by_part_identifier=(
                review_seed_by_part_identifier
            ),

            adjacency_proximity_threshold_meters=(
                1.0e-3
            ),
        )
    )

    (
        mechanical_review_json_file_path,
        mechanical_review_markdown_file_path,
    ) = save_mechanical_review_report(
        mechanical_review_report,
        report_output_directory,
    )

    review_priority_counts = Counter(
        mechanical_review_record
        .review_priority

        for mechanical_review_record
        in mechanical_review_report.parts
    )

    print(
        "[MECHANICAL REVIEW] component:",
        mechanical_review_report
        .component_identifier,
    )

    print(
        "[MECHANICAL REVIEW] part count:",
        mechanical_review_report.part_count,
    )

    print(
        "[MECHANICAL REVIEW] priority counts:",
        dict(review_priority_counts),
    )

    print()

    print(
        "[MECHANICAL REVIEW] high-priority parts:"
    )

    for mechanical_review_record in (
        mechanical_review_report.parts
    ):
        if (
            mechanical_review_record
            .review_priority
            != "high"
        ):
            continue

        print(
            "  ",
            mechanical_review_record
            .part_identifier,
            "|",
            mechanical_review_record
            .product_name,
            "| category:",
            mechanical_review_record
            .review_category,
            "| candidate neighbors:",
            mechanical_review_record
            .candidate_neighbor_count,
        )

    print()

    print(
        "[MECHANICAL REVIEW] JSON:",
        mechanical_review_json_file_path,
    )

    print(
        "[MECHANICAL REVIEW] Markdown:",
        mechanical_review_markdown_file_path,
    )


if __name__ == "__main__":
    main()