"""Apply explicit simulation-only inertial surrogates.

These inertial values exist to permit simulator execution of
kinematic abstractions whose physical mass properties are unknown.

They must not be interpreted as vendor, measured, or inferred
physical properties.
"""

from __future__ import annotations

from copy import deepcopy

from dataclasses import (
    asdict,
    dataclass,
)

import json

from pathlib import Path
from typing import Sequence

import numpy as np

from labclone.core import (
    RigidBody,
    ScientificComponent,
)


class SimulationInertialRepresentationError(
    RuntimeError
):
    """Raised when simulation inertial data cannot be applied safely."""


@dataclass(frozen=True)
class SimulationInertialAssignment:
    """Explicit simulation-only inertia for one canonical body."""

    body_identifier: str

    surrogate_mass_kilograms: float

    surrogate_diagonal_inertia_kilogram_meters_squared: tuple[
        float,
        float,
        float,
    ]

    provenance: str

    physical_interpretation: str

    rationale: tuple[
        str,
        ...,
    ] = ()


@dataclass(frozen=True)
class SimulationInertialSpecification:
    """Simulation-only inertial representation for selected bodies."""

    component_identifier: str

    representation_identifier: str

    intended_use: str

    physical_interpretation: str

    assignments: tuple[
        SimulationInertialAssignment,
        ...,
    ]


def _validate_simulation_inertial_assignment(
    simulation_inertial_assignment: (
        SimulationInertialAssignment
    ),
) -> None:
    """Validate finite positive surrogate inertial quantities."""

    surrogate_mass_kilograms = (
        simulation_inertial_assignment
        .surrogate_mass_kilograms
    )

    if (
        not np.isfinite(
            surrogate_mass_kilograms
        )
        or surrogate_mass_kilograms <= 0.0
    ):
        raise SimulationInertialRepresentationError(
            "Simulation surrogate mass must "
            "be finite and positive for body "
            f"{simulation_inertial_assignment.body_identifier!r}"
        )

    surrogate_diagonal_inertia = np.asarray(
        simulation_inertial_assignment
        .surrogate_diagonal_inertia_kilogram_meters_squared,
        dtype=float,
    )

    if (
        surrogate_diagonal_inertia.shape
        != (3,)
    ):
        raise SimulationInertialRepresentationError(
            "Simulation surrogate diagonal "
            "inertia must have exactly three "
            "entries"
        )

    if (
        not np.all(
            np.isfinite(
                surrogate_diagonal_inertia
            )
        )
        or np.any(
            surrogate_diagonal_inertia
            <= 0.0
        )
    ):
        raise SimulationInertialRepresentationError(
            "Simulation surrogate diagonal "
            "inertia must contain finite "
            "positive values"
        )

    # MuJoCo requires a physically valid diagonal inertia tensor.
    largest_principal_inertia = float(
        surrogate_diagonal_inertia.max()
    )

    sum_of_other_principal_inertias = float(
        surrogate_diagonal_inertia.sum()
        - largest_principal_inertia
    )

    if (
        largest_principal_inertia
        >
        sum_of_other_principal_inertias
    ):
        raise SimulationInertialRepresentationError(
            "Simulation surrogate diagonal "
            "inertia violates the rigid-body "
            "triangle inequality"
        )


def build_simulation_inertial_specification(
    *,
    component_identifier: str,
    representation_identifier: str,
    assignments: Sequence[
        SimulationInertialAssignment
    ],
    intended_use: str,
    physical_interpretation: str,
) -> SimulationInertialSpecification:
    """Create a validated explicit simulation inertial specification."""

    if not assignments:
        raise SimulationInertialRepresentationError(
            "Simulation inertial specification "
            "must contain at least one assignment"
        )

    body_identifiers = [
        simulation_inertial_assignment
        .body_identifier

        for simulation_inertial_assignment
        in assignments
    ]

    if (
        len(body_identifiers)
        != len(set(body_identifiers))
    ):
        raise SimulationInertialRepresentationError(
            "Simulation inertial assignments "
            "must reference unique body identifiers"
        )

    for simulation_inertial_assignment in (
        assignments
    ):
        _validate_simulation_inertial_assignment(
            simulation_inertial_assignment
        )

    return SimulationInertialSpecification(
        component_identifier=(
            component_identifier
        ),

        representation_identifier=(
            representation_identifier
        ),

        intended_use=(
            intended_use
        ),

        physical_interpretation=(
            physical_interpretation
        ),

        assignments=tuple(
            assignments
        ),
    )


def save_simulation_inertial_specification(
    simulation_inertial_specification: (
        SimulationInertialSpecification
    ),
    output_file_path: str | Path,
) -> Path:
    """Persist the simulation-only inertial specification."""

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
                simulation_inertial_specification
            ),
            indent=2,
        ),
        encoding="utf-8",
    )

    return output_file_path


def apply_simulation_inertial_specification(
    scientific_component: ScientificComponent,
    simulation_inertial_specification: (
        SimulationInertialSpecification
    ),
) -> ScientificComponent:
    """Return a simulation-ready clone with explicit surrogate inertia."""

    if (
        scientific_component.id
        != simulation_inertial_specification
        .component_identifier
    ):
        raise SimulationInertialRepresentationError(
            "Simulation inertial specification "
            "belongs to a different component"
        )

    rigid_body_by_identifier = {
        rigid_body.id: rigid_body

        for rigid_body
        in scientific_component.bodies
    }

    assignment_by_body_identifier = {
        simulation_inertial_assignment
        .body_identifier: simulation_inertial_assignment

        for simulation_inertial_assignment
        in simulation_inertial_specification
        .assignments
    }

    unknown_assignment_body_identifiers = (
        set(
            assignment_by_body_identifier
        )
        - set(
            rigid_body_by_identifier
        )
    )

    if unknown_assignment_body_identifiers:
        raise SimulationInertialRepresentationError(
            "Simulation inertial specification "
            "references unknown bodies: "
            f"{sorted(unknown_assignment_body_identifiers)}"
        )

    updated_rigid_bodies: list[
        RigidBody
    ] = []

    for rigid_body in (
        scientific_component.bodies
    ):
        simulation_inertial_assignment = (
            assignment_by_body_identifier.get(
                rigid_body.id
            )
        )

        if (
            simulation_inertial_assignment
            is None
        ):
            updated_rigid_bodies.append(
                rigid_body
            )

            continue

        if (
            rigid_body.mass is not None
            or rigid_body.inertia is not None
        ):
            raise SimulationInertialRepresentationError(
                "Refusing to overwrite existing "
                "inertial properties for body "
                f"{rigid_body.id!r}"
            )

        updated_rigid_bodies.append(
            RigidBody(
                id=rigid_body.id,

                visual_mesh=(
                    rigid_body.visual_mesh
                ),

                collision_mesh=(
                    rigid_body.collision_mesh
                ),

                local_transform=(
                    rigid_body.local_transform
                ),

                mass=(
                    simulation_inertial_assignment
                    .surrogate_mass_kilograms
                ),

                inertia=list(
                    simulation_inertial_assignment
                    .surrogate_diagonal_inertia_kilogram_meters_squared
                ),
            )
        )

    updated_rigid_body_by_identifier = {
        rigid_body.id: rigid_body

        for rigid_body
        in updated_rigid_bodies
    }

    # Mirror the MuJoCo compiler's safety requirement here so the
    # simulation artifact fails early if a prismatic child was missed.
    for joint in scientific_component.joints:
        if joint.joint_type != "prismatic":
            continue

        moving_rigid_body = (
            updated_rigid_body_by_identifier[
                joint.child
            ]
        )

        if (
            moving_rigid_body.mass is None
            or moving_rigid_body.inertia
            is None
        ):
            raise SimulationInertialRepresentationError(
                "Prismatic child body "
                f"{moving_rigid_body.id!r} "
                "still lacks simulation inertial "
                "properties"
            )

    component_metadata = deepcopy(
        scientific_component.metadata
    )

    component_metadata[
        "simulation_inertial_representation"
    ] = {
        "representation_identifier": (
            simulation_inertial_specification
            .representation_identifier
        ),

        "intended_use": (
            simulation_inertial_specification
            .intended_use
        ),

        "physical_interpretation": (
            simulation_inertial_specification
            .physical_interpretation
        ),

        "assigned_body_identifiers": [
            simulation_inertial_assignment
            .body_identifier

            for simulation_inertial_assignment
            in simulation_inertial_specification
            .assignments
        ],

        "status": (
            "simulation_surrogates_applied"
        ),
    }

    if (
        "kinematic_abstraction"
        in component_metadata
    ):
        component_metadata[
            "kinematic_abstraction"
        ][
            "inertial_parameters_status"
        ] = (
            "simulation_surrogates_assigned"
        )

        component_metadata[
            "kinematic_abstraction"
        ][
            "simulation_readiness"
        ] = (
            "ready_for_mujoco_"
            "kinematic_validation_"
            "not_physical_dynamics"
        )

    return ScientificComponent(
        id=scientific_component.id,

        manufacturer=(
            scientific_component.manufacturer
        ),

        model=(
            scientific_component.model
        ),

        component_type=(
            scientific_component
            .component_type
        ),

        bodies=(
            updated_rigid_bodies
        ),

        joints=list(
            scientific_component.joints
        ),

        interfaces=list(
            scientific_component.interfaces
        ),

        capabilities=list(
            scientific_component.capabilities
        ),

        metadata=(
            component_metadata
        ),

        provenance=(
            scientific_component.provenance
        ),
    )