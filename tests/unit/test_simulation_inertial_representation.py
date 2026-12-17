import pytest

from labclone.core import (
    Joint,
    RigidBody,
    ScientificComponent,
)

from labclone.simulation.inertial_representation import (
    SimulationInertialAssignment,
    SimulationInertialRepresentationError,
    apply_simulation_inertial_specification,
    build_simulation_inertial_specification,
)


SURROGATE_MASS_KILOGRAMS = (
    1.0e-3
)

SURROGATE_DIAGONAL_INERTIA_KILOGRAM_METERS_SQUARED = (
    1.0e-9,
    1.0e-9,
    1.0e-9,
)


def _build_test_component() -> ScientificComponent:
    return ScientificComponent(
        id="cmp_inertial_fixture",

        bodies=[
            RigidBody(
                id="fixed_base"
            ),

            RigidBody(
                id="virtual_x"
            ),

            RigidBody(
                id="virtual_y"
            ),

            RigidBody(
                id="real_terminal_body"
            ),
        ],

        joints=[
            Joint(
                id="joint_x",

                parent="fixed_base",
                child="virtual_x",

                joint_type="prismatic",

                axis=(
                    1.0,
                    0.0,
                    0.0,
                ),

                lower_limit=-1.0e-5,
                upper_limit=1.0e-5,

                source="manual",
            ),

            Joint(
                id="joint_y",

                parent="virtual_x",
                child="virtual_y",

                joint_type="prismatic",

                axis=(
                    0.0,
                    1.0,
                    0.0,
                ),

                lower_limit=-1.0e-5,
                upper_limit=1.0e-5,

                source="manual",
            ),

            Joint(
                id="terminal_fixed",

                parent="virtual_y",
                child="real_terminal_body",

                joint_type="fixed",

                axis=(
                    0.0,
                    0.0,
                    0.0,
                ),

                source="manual",
            ),
        ],
    )


def _surrogate_assignment(
    body_identifier: str,
) -> SimulationInertialAssignment:
    return SimulationInertialAssignment(
        body_identifier=(
            body_identifier
        ),

        surrogate_mass_kilograms=(
            SURROGATE_MASS_KILOGRAMS
        ),

        surrogate_diagonal_inertia_kilogram_meters_squared=(
            SURROGATE_DIAGONAL_INERTIA_KILOGRAM_METERS_SQUARED
        ),

        provenance=(
            "labclone_simulation_surrogate"
        ),

        physical_interpretation=(
            "numerical_only_not_vendor_"
            "measured_or_inferred"
        ),
    )


def test_simulation_inertial_representation_updates_only_assigned_bodies():
    scientific_component = (
        _build_test_component()
    )

    simulation_inertial_specification = (
        build_simulation_inertial_specification(
            component_identifier=(
                scientific_component.id
            ),

            representation_identifier=(
                "test_surrogate"
            ),

            intended_use=(
                "kinematic_mujoco_validation"
            ),

            physical_interpretation=(
                "numerical_surrogate_not_"
                "physical_mass_properties"
            ),

            assignments=[
                _surrogate_assignment(
                    "virtual_x"
                ),

                _surrogate_assignment(
                    "virtual_y"
                ),
            ],
        )
    )

    updated_scientific_component = (
        apply_simulation_inertial_specification(
            scientific_component,
            simulation_inertial_specification,
        )
    )

    updated_body_by_identifier = {
        rigid_body.id: rigid_body

        for rigid_body
        in updated_scientific_component.bodies
    }

    assert (
        updated_body_by_identifier[
            "virtual_x"
        ].mass
        ==
        SURROGATE_MASS_KILOGRAMS
    )

    assert (
        updated_body_by_identifier[
            "virtual_y"
        ].inertia
        ==
        list(
            SURROGATE_DIAGONAL_INERTIA_KILOGRAM_METERS_SQUARED
        )
    )

    assert (
        updated_body_by_identifier[
            "real_terminal_body"
        ].mass
        is None
    )

    assert (
        updated_body_by_identifier[
            "real_terminal_body"
        ].inertia
        is None
    )


def test_simulation_inertial_representation_requires_every_prismatic_child():
    scientific_component = (
        _build_test_component()
    )

    incomplete_specification = (
        build_simulation_inertial_specification(
            component_identifier=(
                scientific_component.id
            ),

            representation_identifier=(
                "incomplete_test_surrogate"
            ),

            intended_use=(
                "kinematic_mujoco_validation"
            ),

            physical_interpretation=(
                "numerical_surrogate"
            ),

            assignments=[
                _surrogate_assignment(
                    "virtual_x"
                ),
            ],
        )
    )

    with pytest.raises(
        SimulationInertialRepresentationError,
        match="still lacks",
    ):
        apply_simulation_inertial_specification(
            scientific_component,
            incomplete_specification,
        )


def test_simulation_inertial_representation_rejects_unknown_body():
    scientific_component = (
        _build_test_component()
    )

    invalid_specification = (
        build_simulation_inertial_specification(
            component_identifier=(
                scientific_component.id
            ),

            representation_identifier=(
                "unknown_body_test"
            ),

            intended_use=(
                "kinematic_mujoco_validation"
            ),

            physical_interpretation=(
                "numerical_surrogate"
            ),

            assignments=[
                _surrogate_assignment(
                    "not_a_real_body"
                ),
            ],
        )
    )

    with pytest.raises(
        SimulationInertialRepresentationError,
        match="unknown bodies",
    ):
        apply_simulation_inertial_specification(
            scientific_component,
            invalid_specification,
        )