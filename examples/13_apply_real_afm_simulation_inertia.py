"""Apply explicit numerical inertial surrogates to the EDU-AFM abstraction.

The values assigned here are simulation-only quantities used to satisfy
MuJoCo's inertial requirements for prismatic child bodies.

They are not vendor, measured, estimated, or inferred MAX311D masses.
"""

from __future__ import annotations

from pathlib import Path

from labclone.core import (
    ScientificComponent,
)

from labclone.simulation.inertial_representation import (
    SimulationInertialAssignment,
    apply_simulation_inertial_specification,
    build_simulation_inertial_specification,
    save_simulation_inertial_specification,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)

SIMULATION_SURROGATE_MASS_KILOGRAMS = (
    1.0e-3
)

SIMULATION_SURROGATE_DIAGONAL_INERTIA_KILOGRAM_METERS_SQUARED = (
    1.0e-9,
    1.0e-9,
    1.0e-9,
)


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    kinematic_component_file_path = (
        component_artifact_directory
        / "component_kinematic.json"
    )

    simulation_inertial_specification_file_path = (
        component_artifact_directory
        / "mechanical_interpretation"
        / "simulation_inertial_specification.json"
    )

    simulation_ready_component_file_path = (
        component_artifact_directory
        / "component_simulation_ready.json"
    )

    kinematic_scientific_component = (
        ScientificComponent.load(
            kinematic_component_file_path
        )
    )

    kinematic_abstraction_metadata = (
        kinematic_scientific_component
        .metadata[
            "kinematic_abstraction"
        ]
    )

    virtual_body_identifiers = tuple(
        kinematic_abstraction_metadata[
            "virtual_body_identifiers"
        ]
    )

    if (
        len(virtual_body_identifiers)
        != 3
    ):
        raise RuntimeError(
            "Expected exactly three virtual "
            "MAX311D carriage bodies"
        )

    simulation_inertial_assignments = [
        SimulationInertialAssignment(
            body_identifier=(
                virtual_body_identifier
            ),

            surrogate_mass_kilograms=(
                SIMULATION_SURROGATE_MASS_KILOGRAMS
            ),

            surrogate_diagonal_inertia_kilogram_meters_squared=(
                SIMULATION_SURROGATE_DIAGONAL_INERTIA_KILOGRAM_METERS_SQUARED
            ),

            provenance=(
                "labclone_simulation_surrogate"
            ),

            physical_interpretation=(
                "numerical_only_not_vendor_"
                "measured_estimated_or_inferred"
            ),

            rationale=(
                "MuJoCo requires explicit mass "
                "and inertia on every prismatic "
                "joint child body.",

                "The corresponding MAX311D "
                "internal carriages are absent "
                "from the imported vendor CAD.",

                "Equal isotropic surrogate values "
                "are used only for numerical "
                "kinematic execution.",

                "These quantities must not be used "
                "for physical dynamics claims.",
            ),
        )

        for virtual_body_identifier
        in virtual_body_identifiers
    ]

    simulation_inertial_specification = (
        build_simulation_inertial_specification(
            component_identifier=(
                kinematic_scientific_component.id
            ),

            representation_identifier=(
                "max311d_virtual_carriage_"
                "kinematic_execution_surrogate_v1"
            ),

            intended_use=(
                "mujoco_kinematic_execution_only"
            ),

            physical_interpretation=(
                "numerical_surrogate_not_physical_"
                "mass_or_inertia_properties"
            ),

            assignments=(
                simulation_inertial_assignments
            ),
        )
    )

    save_simulation_inertial_specification(
        simulation_inertial_specification,
        simulation_inertial_specification_file_path,
    )

    simulation_ready_scientific_component = (
        apply_simulation_inertial_specification(
            kinematic_scientific_component,
            simulation_inertial_specification,
        )
    )

    simulation_ready_scientific_component.save(
        simulation_ready_component_file_path
    )

    body_by_identifier = {
        rigid_body.id: rigid_body

        for rigid_body
        in simulation_ready_scientific_component
        .bodies
    }

    print(
        "[SIMULATION INERTIA] component:",
        simulation_ready_scientific_component.id,
    )

    print(
        "[SIMULATION INERTIA] "
        "physical interpretation:",
        simulation_inertial_specification
        .physical_interpretation,
    )

    print()

    for virtual_body_identifier in (
        virtual_body_identifiers
    ):
        virtual_rigid_body = (
            body_by_identifier[
                virtual_body_identifier
            ]
        )

        print(
            virtual_body_identifier
        )

        print(
            "  surrogate mass [kg]:",
            virtual_rigid_body.mass,
        )

        print(
            "  surrogate diagonal inertia "
            "[kg m^2]:",
            virtual_rigid_body.inertia,
        )

    terminal_moving_part_identifier = (
        kinematic_abstraction_metadata[
            "terminal_moving_part_identifier"
        ]
    )

    terminal_moving_rigid_body = (
        body_by_identifier[
            terminal_moving_part_identifier
        ]
    )

    print()

    print(
        "[SIMULATION INERTIA] "
        "real HWM003 mass remains:",
        terminal_moving_rigid_body.mass,
    )

    print(
        "[SIMULATION INERTIA] "
        "real HWM003 inertia remains:",
        terminal_moving_rigid_body.inertia,
    )

    print(
        "[SIMULATION INERTIA] readiness:",
        simulation_ready_scientific_component
        .metadata[
            "kinematic_abstraction"
        ][
            "simulation_readiness"
        ],
    )

    print(
        "[SIMULATION INERTIA] specification:",
        simulation_inertial_specification_file_path,
    )

    print(
        "[SIMULATION INERTIA] component:",
        simulation_ready_component_file_path,
    )


if __name__ == "__main__":
    main()