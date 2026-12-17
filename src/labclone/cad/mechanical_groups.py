"""Represent reviewed mechanical groups without creating canonical joints."""

from __future__ import annotations

from dataclasses import (
    asdict,
    dataclass,
)

import json

from pathlib import Path
from typing import Sequence

from labclone.cad.assembly import (
    CADManifest,
)


@dataclass(frozen=True)
class MechanicalPartGroup:
    """A reviewed collection of CAD parts with a shared mechanical role."""

    group_identifier: str

    group_role: str

    part_identifiers: tuple[
        str,
        ...,
    ]

    motion_assessment: str

    evidence_source: str

    review_notes: tuple[
        str,
        ...,
    ] = ()


@dataclass(frozen=True)
class MechanicalGroupingReport:
    """Reviewed mechanical groups for one imported component."""

    component_identifier: str

    groups: tuple[
        MechanicalPartGroup,
        ...,
    ]

    unassigned_part_identifiers: tuple[
        str,
        ...,
    ]


def build_mechanical_grouping_report(
    cad_manifest: CADManifest,
    *,
    mechanical_groups: Sequence[
        MechanicalPartGroup
    ],
) -> MechanicalGroupingReport:
    """Validate reviewed groups without creating joints."""

    known_part_identifiers = {
        cad_part_record.id
        for cad_part_record
        in cad_manifest.parts
    }

    group_identifiers = [
        mechanical_group.group_identifier
        for mechanical_group
        in mechanical_groups
    ]

    if (
        len(group_identifiers)
        != len(set(group_identifiers))
    ):
        raise ValueError(
            "Mechanical group identifiers "
            "must be unique"
        )

    assigned_group_identifier_by_part_identifier: dict[
        str,
        str,
    ] = {}

    for mechanical_group in mechanical_groups:

        if not mechanical_group.part_identifiers:
            raise ValueError(
                "Mechanical group "
                f"{mechanical_group.group_identifier!r} "
                "must contain at least one CAD part"
            )

        for part_identifier in (
            mechanical_group.part_identifiers
        ):
            if (
                part_identifier
                not in known_part_identifiers
            ):
                raise ValueError(
                    "Mechanical group "
                    f"{mechanical_group.group_identifier!r} "
                    "references unknown CAD part "
                    f"{part_identifier!r}"
                )

            existing_group_identifier = (
                assigned_group_identifier_by_part_identifier
                .get(
                    part_identifier
                )
            )

            if (
                existing_group_identifier
                is not None
            ):
                raise ValueError(
                    "CAD part "
                    f"{part_identifier!r} "
                    "was assigned to both "
                    f"{existing_group_identifier!r} "
                    "and "
                    f"{mechanical_group.group_identifier!r}"
                )

            assigned_group_identifier_by_part_identifier[
                part_identifier
            ] = (
                mechanical_group
                .group_identifier
            )

    unassigned_part_identifiers = tuple(
        cad_part_record.id

        for cad_part_record
        in cad_manifest.parts

        if cad_part_record.id
        not in (
            assigned_group_identifier_by_part_identifier
        )
    )

    return MechanicalGroupingReport(
        component_identifier=(
            cad_manifest.component_id
        ),

        groups=tuple(
            mechanical_groups
        ),

        unassigned_part_identifiers=(
            unassigned_part_identifiers
        ),
    )


def save_mechanical_grouping_report(
    mechanical_grouping_report: (
        MechanicalGroupingReport
    ),
    output_file_path: str | Path,
) -> Path:
    """Persist a mechanical-group proposal as inspectable JSON."""

    output_file_path = Path(
        output_file_path
    )

    output_file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file_path.write_text(
        json.dumps(
            asdict(
                mechanical_grouping_report
            ),
            indent=2,
        ),
        encoding="utf-8",
    )

    return output_file_path