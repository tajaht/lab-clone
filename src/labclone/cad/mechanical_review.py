"""Generate inspectable mechanical-review evidence from imported CAD.

This module does not infer canonical joints.

It summarizes geometry, component-space placement, and candidate
part relationships so a human reviewer or ML subsystem can make
mechanical interpretation decisions separately.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json

from pathlib import Path
from typing import Mapping

import numpy as np

from labclone.cad.adjacency import (
    build_candidate_adjacency,
    component_space_bounds,
)

from labclone.cad.assembly import (
    CADManifest,
)


@dataclass(frozen=True)
class MechanicalReviewSeed:
    """Optional human-supplied prioritization for one CAD part."""

    review_priority: str
    review_category: str
    heuristic_reasons: tuple[str, ...] = ()


@dataclass(frozen=True)
class CandidateNeighborRecord:
    """One proximity-based candidate relationship."""

    part_identifier: str
    part_name: str


@dataclass(frozen=True)
class PartMechanicalReviewRecord:
    """Mechanical-review evidence for one imported CAD part."""

    part_identifier: str

    part_name: str
    product_name: str
    occurrence_identifier: str | None

    assembly_path: tuple[str, ...]

    review_priority: str
    review_category: str
    heuristic_reasons: tuple[str, ...]

    human_review_status: str

    # These deliberately remain unset until actual review or ML
    # supplies mechanical evidence.
    motion_assessment: str
    candidate_joint_type: str | None
    candidate_joint_axis_component_frame: (
        tuple[float, float, float] | None
    )

    local_bounds_minimum_meters: tuple[
        float,
        float,
        float,
    ]

    local_bounds_maximum_meters: tuple[
        float,
        float,
        float,
    ]

    local_dimensions_meters: tuple[
        float,
        float,
        float,
    ]

    component_bounds_minimum_meters: tuple[
        float,
        float,
        float,
    ]

    component_bounds_maximum_meters: tuple[
        float,
        float,
        float,
    ]

    component_centroid_meters: tuple[
        float,
        float,
        float,
    ]

    normalized_translation_component_frame_meters: tuple[
        float,
        float,
        float,
    ]

    candidate_neighbor_count: int

    candidate_neighbors: tuple[
        CandidateNeighborRecord,
        ...,
    ]


@dataclass(frozen=True)
class MechanicalReviewReport:
    """Reviewable mechanical evidence for one CAD component."""

    component_identifier: str
    source_file_name: str
    assembly_root_name: str

    adjacency_proximity_threshold_meters: float
    adjacency_semantics: str

    part_count: int

    parts: tuple[
        PartMechanicalReviewRecord,
        ...,
    ]


def _split_product_and_occurrence_name(
    part_name: str,
) -> tuple[str, str | None]:
    """Separate product identity from STEP occurrence identity."""

    if "__" not in part_name:
        return part_name, None

    product_name, possible_occurrence_identifier = (
        part_name.rsplit(
            "__",
            maxsplit=1,
        )
    )

    if possible_occurrence_identifier.upper().startswith(
        "NAUO"
    ):
        return (
            product_name,
            possible_occurrence_identifier,
        )

    return part_name, None


def _as_float_tuple(
    numeric_values,
) -> tuple[float, float, float]:
    """Convert a three-coordinate numeric sequence to plain floats."""

    return tuple(
        float(coordinate_value)
        for coordinate_value
        in numeric_values
    )


def build_mechanical_review_report(
    cad_manifest: CADManifest,
    *,
    review_seed_by_part_identifier: Mapping[
        str,
        MechanicalReviewSeed,
    ]
    | None = None,
    adjacency_proximity_threshold_meters: float = (
        1.0e-3
    ),
) -> MechanicalReviewReport:
    """Build review evidence without inferring canonical articulation."""

    if adjacency_proximity_threshold_meters < 0.0:
        raise ValueError(
            "adjacency_proximity_threshold_meters "
            "must be non-negative"
        )

    review_seed_by_part_identifier = (
        review_seed_by_part_identifier
        if review_seed_by_part_identifier
        is not None
        else {}
    )

    part_identifier_set = {
        cad_part_record.id
        for cad_part_record
        in cad_manifest.parts
    }

    unknown_seed_part_identifiers = (
        set(
            review_seed_by_part_identifier
        )
        - part_identifier_set
    )

    if unknown_seed_part_identifiers:
        raise ValueError(
            "Mechanical-review seeds reference "
            "unknown CAD parts: "
            f"{sorted(unknown_seed_part_identifiers)}"
        )

    assembly_adjacency_matrix = (
        build_candidate_adjacency(
            cad_manifest.parts,
            proximity_threshold_m=(
                adjacency_proximity_threshold_meters
            ),
        )
    )

    cad_part_record_by_identifier = {
        cad_part_record.id: cad_part_record
        for cad_part_record
        in cad_manifest.parts
    }

    mechanical_review_records: list[
        PartMechanicalReviewRecord
    ] = []

    for (
        part_index,
        cad_part_record,
    ) in enumerate(
        cad_manifest.parts
    ):
        (
            product_name,
            occurrence_identifier,
        ) = _split_product_and_occurrence_name(
            cad_part_record.name
        )

        local_bounds_minimum_meters = np.asarray(
            cad_part_record.bounds_min,
            dtype=float,
        )

        local_bounds_maximum_meters = np.asarray(
            cad_part_record.bounds_max,
            dtype=float,
        )

        local_dimensions_meters = (
            local_bounds_maximum_meters
            - local_bounds_minimum_meters
        )

        (
            component_bounds_minimum_meters,
            component_bounds_maximum_meters,
        ) = component_space_bounds(
            cad_part_record
        )

        component_centroid_meters = (
            (
                component_bounds_minimum_meters
                + component_bounds_maximum_meters
            )
            / 2.0
        )

        candidate_neighbor_indices = (
            np.flatnonzero(
                assembly_adjacency_matrix[
                    part_index
                ]
            )
        )

        candidate_neighbors = tuple(
            CandidateNeighborRecord(
                part_identifier=(
                    cad_manifest.parts[
                        int(candidate_neighbor_index)
                    ].id
                ),
                part_name=(
                    cad_manifest.parts[
                        int(candidate_neighbor_index)
                    ].name
                ),
            )
            for candidate_neighbor_index
            in candidate_neighbor_indices
        )

        mechanical_review_seed = (
            review_seed_by_part_identifier.get(
                cad_part_record.id
            )
        )

        if mechanical_review_seed is None:
            review_priority = "unclassified"
            review_category = (
                "unclassified_hardware"
            )
            heuristic_reasons: tuple[
                str,
                ...,
            ] = ()

        else:
            review_priority = (
                mechanical_review_seed
                .review_priority
            )

            review_category = (
                mechanical_review_seed
                .review_category
            )

            heuristic_reasons = (
                mechanical_review_seed
                .heuristic_reasons
            )

        mechanical_review_records.append(
            PartMechanicalReviewRecord(
                part_identifier=(
                    cad_part_record.id
                ),

                part_name=(
                    cad_part_record.name
                ),

                product_name=product_name,

                occurrence_identifier=(
                    occurrence_identifier
                ),

                assembly_path=tuple(
                    cad_part_record.assembly_path
                ),

                review_priority=(
                    review_priority
                ),

                review_category=(
                    review_category
                ),

                heuristic_reasons=(
                    heuristic_reasons
                ),

                human_review_status=(
                    "unreviewed"
                ),

                motion_assessment=(
                    "unknown"
                ),

                candidate_joint_type=None,

                candidate_joint_axis_component_frame=None,

                local_bounds_minimum_meters=(
                    _as_float_tuple(
                        local_bounds_minimum_meters
                    )
                ),

                local_bounds_maximum_meters=(
                    _as_float_tuple(
                        local_bounds_maximum_meters
                    )
                ),

                local_dimensions_meters=(
                    _as_float_tuple(
                        local_dimensions_meters
                    )
                ),

                component_bounds_minimum_meters=(
                    _as_float_tuple(
                        component_bounds_minimum_meters
                    )
                ),

                component_bounds_maximum_meters=(
                    _as_float_tuple(
                        component_bounds_maximum_meters
                    )
                ),

                component_centroid_meters=(
                    _as_float_tuple(
                        component_centroid_meters
                    )
                ),

                normalized_translation_component_frame_meters=(
                    _as_float_tuple(
                        cad_part_record
                        .normalized_transform
                        .translation
                    )
                ),

                candidate_neighbor_count=len(
                    candidate_neighbors
                ),

                candidate_neighbors=(
                    candidate_neighbors
                ),
            )
        )

    return MechanicalReviewReport(
        component_identifier=(
            cad_manifest.component_id
        ),

        source_file_name=(
            cad_manifest.source_file
        ),

        assembly_root_name=(
            cad_manifest.assembly_root
        ),

        adjacency_proximity_threshold_meters=(
            adjacency_proximity_threshold_meters
        ),

        adjacency_semantics=(
            "component_space_aabb_proximity_"
            "candidate_relationships_only"
        ),

        part_count=len(
            cad_manifest.parts
        ),

        parts=tuple(
            mechanical_review_records
        ),
    )


def _mechanical_review_sort_key(
    mechanical_review_record: (
        PartMechanicalReviewRecord
    ),
) -> tuple[int, str]:
    """Sort high-priority review records before lower-priority records."""

    review_priority_rank = {
        "high": 0,
        "medium": 1,
        "unclassified": 2,
        "low": 3,
    }

    return (
        review_priority_rank.get(
            mechanical_review_record
            .review_priority,
            4,
        ),
        mechanical_review_record.part_identifier,
    )


def save_mechanical_review_report(
    mechanical_review_report: MechanicalReviewReport,
    output_directory: str | Path,
) -> tuple[Path, Path]:
    """Save both machine-readable JSON and human-readable Markdown."""

    output_directory = Path(
        output_directory
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    mechanical_review_json_file_path = (
        output_directory
        / "mechanical_review.json"
    )

    mechanical_review_markdown_file_path = (
        output_directory
        / "mechanical_review.md"
    )

    mechanical_review_json_file_path.write_text(
        json.dumps(
            asdict(
                mechanical_review_report
            ),
            indent=2,
        ),
        encoding="utf-8",
    )

    markdown_lines = [
        "# LabClone Mechanical Interpretation Review",
        "",
        (
            f"Component: "
            f"`{mechanical_review_report.component_identifier}`"
        ),
        "",
        (
            f"Source CAD: "
            f"`{mechanical_review_report.source_file_name}`"
        ),
        "",
        (
            f"Part count: "
            f"{mechanical_review_report.part_count}"
        ),
        "",
        (
            "Candidate adjacency threshold: "
            f"{mechanical_review_report.adjacency_proximity_threshold_meters} m"
        ),
        "",
        (
            "**Important:** adjacency entries are "
            "geometric candidate relationships, "
            "not accepted joints."
        ),
        "",
        (
            "**No joint type, axis, mass, inertia, "
            "or moving/fixed state is assigned by this report.**"
        ),
        "",
    ]

    for mechanical_review_record in sorted(
        mechanical_review_report.parts,
        key=_mechanical_review_sort_key,
    ):
        markdown_lines.extend(
            [
                (
                    "## "
                    f"{mechanical_review_record.part_identifier}"
                    " — "
                    f"{mechanical_review_record.product_name}"
                ),
                "",
                (
                    f"- Full imported name: "
                    f"`{mechanical_review_record.part_name}`"
                ),
                (
                    f"- Occurrence identifier: "
                    f"`{mechanical_review_record.occurrence_identifier}`"
                ),
                (
                    f"- Review priority: "
                    f"**{mechanical_review_record.review_priority}**"
                ),
                (
                    f"- Review category: "
                    f"`{mechanical_review_record.review_category}`"
                ),
                (
                    f"- Human review status: "
                    f"`{mechanical_review_record.human_review_status}`"
                ),
                (
                    f"- Motion assessment: "
                    f"`{mechanical_review_record.motion_assessment}`"
                ),
                (
                    "- Candidate joint type: "
                    "`not assigned`"
                ),
                (
                    "- Candidate joint axis: "
                    "`not assigned`"
                ),
                (
                    "- Local dimensions [m]: "
                    f"`{mechanical_review_record.local_dimensions_meters}`"
                ),
                (
                    "- Component centroid [m]: "
                    f"`{mechanical_review_record.component_centroid_meters}`"
                ),
                (
                    "- Candidate-neighbor count: "
                    f"{mechanical_review_record.candidate_neighbor_count}"
                ),
            ]
        )

        if mechanical_review_record.heuristic_reasons:
            markdown_lines.append(
                "- Review-seed reasons:"
            )

            for heuristic_reason in (
                mechanical_review_record
                .heuristic_reasons
            ):
                markdown_lines.append(
                    f"  - {heuristic_reason}"
                )

        if mechanical_review_record.candidate_neighbors:
            markdown_lines.append(
                "- Candidate neighboring parts:"
            )

            for candidate_neighbor in (
                mechanical_review_record
                .candidate_neighbors
            ):
                markdown_lines.append(
                    "  - "
                    f"`{candidate_neighbor.part_identifier}`"
                    " — "
                    f"{candidate_neighbor.part_name}"
                )

        else:
            markdown_lines.append(
                "- Candidate neighboring parts: none"
            )

        markdown_lines.append("")

    mechanical_review_markdown_file_path.write_text(
        "\n".join(markdown_lines),
        encoding="utf-8",
    )

    return (
        mechanical_review_json_file_path,
        mechanical_review_markdown_file_path,
    )