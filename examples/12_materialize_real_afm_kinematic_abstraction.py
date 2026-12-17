"""Materialize the reviewed MAX311D abstraction into the real EDU-AFM.

This creates canonical LabClone RigidBody and Joint objects.

It intentionally does not compile the result to MuJoCo because
inertial parameters remain unresolved.
"""

from __future__ import annotations

from pathlib import Path

from labclone.cad import (
    load_reviewed_kinematic_specification,
    materialize_reviewed_serial_prismatic_abstraction,
)

from labclone.core import (
    ScientificComponent,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    fixed_component_file_path = (
        component_artifact_directory
        / "component.json"
    )

    reviewed_kinematic_specification_file_path = (
        component_artifact_directory
        / "mechanical_interpretation"
        / "reviewed_kinematic_specification.json"
    )

    materialized_component_file_path = (
        component_artifact_directory
        / "component_kinematic.json"
    )

    source_scientific_component = (
        ScientificComponent.load(
            fixed_component_file_path
        )
    )

    reviewed_kinematic_specification = (
        load_reviewed_kinematic_specification(
            reviewed_kinematic_specification_file_path
        )
    )

    if (
        len(
            source_scientific_component.joints
        )
        != 0
    ):
        raise RuntimeError(
            "Expected the baseline EDU-AFM "
            "component to remain fixed before "
            "kinematic abstraction materialization"
        )

    materialization_result = (
        materialize_reviewed_serial_prismatic_abstraction(
            source_scientific_component,
            reviewed_kinematic_specification,
        )
    )

    materialized_scientific_component = (
        materialization_result
        .scientific_component
    )

    materialized_scientific_component.save(
        materialized_component_file_path
    )

    print(
        "[KINEMATIC MATERIALIZATION] component:",
        materialized_scientific_component.id,
    )

    print(
        "[KINEMATIC MATERIALIZATION] "
        "source CAD bodies:",
        len(
            source_scientific_component.bodies
        ),
    )

    print(
        "[KINEMATIC MATERIALIZATION] "
        "materialized bodies:",
        len(
            materialized_scientific_component.bodies
        ),
    )

    print(
        "[KINEMATIC MATERIALIZATION] "
        "virtual bodies created:",
        len(
            materialization_result
            .virtual_body_identifiers
        ),
    )

    for virtual_body_identifier in (
        materialization_result
        .virtual_body_identifiers
    ):
        print(
            "  ",
            virtual_body_identifier,
        )

    print(
        "[KINEMATIC MATERIALIZATION] "
        "canonical joints created:",
        len(
            materialization_result
            .materialized_joint_identifiers
        ),
    )

    for materialized_joint_identifier in (
        materialization_result
        .materialized_joint_identifiers
    ):
        print(
            "  ",
            materialized_joint_identifier,
        )

    print(
        "[KINEMATIC MATERIALIZATION] "
        "simulation readiness:",
        materialized_scientific_component
        .metadata[
            "kinematic_abstraction"
        ][
            "simulation_readiness"
        ],
    )

    print(
        "[KINEMATIC MATERIALIZATION] saved:",
        materialized_component_file_path,
    )

    print(
        "[KINEMATIC MATERIALIZATION] "
        "MuJoCo compilation intentionally skipped"
    )


if __name__ == "__main__":
    main()