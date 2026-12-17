"""Validate the articulated real EDU-AFM through MuJoCo kinematics.

This validation directly sets prismatic joint positions and calls
MuJoCo forward kinematics through MuJoCoSimulationRuntime.

It intentionally does not advance dynamic simulation. The virtual
carriage inertial values are numerical surrogates and are not
interpreted as physical MAX311D dynamic properties.
"""

from __future__ import annotations

import json

from pathlib import Path

import numpy as np

from labclone.compiler import (
    compile_component_to_mujoco,
)

from labclone.core import (
    ScientificComponent,
)

from labclone.simulation.runtime import (
    JointPositionLimitError,
    MuJoCoSimulationRuntime,
)


EDU_AFM_COMPONENT_IDENTIFIER = (
    "cmp_edu_afm_001"
)

HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER = (
    "part_0036"
)

ISOLATED_AXIS_TEST_POSITION_METERS = (
    5.0e-6
)

NESTED_X_POSITION_METERS = (
    4.0e-6
)

NESTED_Y_POSITION_METERS = (
    -3.0e-6
)

NESTED_Z_POSITION_METERS = (
    2.0e-6
)

POSITION_ABSOLUTE_TOLERANCE_METERS = (
    1.0e-10
)

LIMIT_OVERRUN_METERS = (
    1.0e-9
)


def _as_numpy_vector(
    coordinate_values,
) -> np.ndarray:
    return np.asarray(
        coordinate_values,
        dtype=float,
    )


def _assert_position_close(
    *,
    observed_position_meters,
    expected_position_meters,
    description: str,
) -> None:
    observed_position_vector = (
        _as_numpy_vector(
            observed_position_meters
        )
    )

    expected_position_vector = (
        _as_numpy_vector(
            expected_position_meters
        )
    )

    if not np.allclose(
        observed_position_vector,
        expected_position_vector,
        rtol=0.0,
        atol=POSITION_ABSOLUTE_TOLERANCE_METERS,
    ):
        raise RuntimeError(
            f"{description} failed.\n"
            f"Observed: "
            f"{observed_position_vector}\n"
            f"Expected: "
            f"{expected_position_vector}"
        )


def _position_displacement(
    final_position_meters,
    initial_position_meters,
) -> np.ndarray:
    return (
        _as_numpy_vector(
            final_position_meters
        )
        -
        _as_numpy_vector(
            initial_position_meters
        )
    )


def main() -> None:
    component_artifact_directory = Path(
        "workspace/components/"
        f"{EDU_AFM_COMPONENT_IDENTIFIER}"
    )

    simulation_ready_component_file_path = (
        component_artifact_directory
        / "component_simulation_ready.json"
    )

    runtime_validation_report_file_path = (
        component_artifact_directory
        / "mujoco_articulated"
        / "runtime_validation.json"
    )

    scientific_component = (
        ScientificComponent.load(
            simulation_ready_component_file_path
        )
    )

    prismatic_joints = [
        component_joint

        for component_joint
        in scientific_component.joints

        if component_joint.joint_type
        == "prismatic"
    ]

    if len(prismatic_joints) != 3:
        raise RuntimeError(
            "Expected exactly three canonical "
            "prismatic joints"
        )

    (
        x_prismatic_joint,
        y_prismatic_joint,
        z_prismatic_joint,
    ) = prismatic_joints

    kinematic_abstraction_metadata = (
        scientific_component.metadata[
            "kinematic_abstraction"
        ]
    )

    virtual_body_identifiers = tuple(
        kinematic_abstraction_metadata[
            "virtual_body_identifiers"
        ]
    )

    if len(virtual_body_identifiers) != 3:
        raise RuntimeError(
            "Expected exactly three virtual "
            "carriage bodies"
        )

    (
        x_virtual_body_identifier,
        y_virtual_body_identifier,
        z_virtual_body_identifier,
    ) = virtual_body_identifiers

    print(
        "[RUNTIME VALIDATION] compiling "
        "articulated EDU-AFM"
    )

    compiled_mujoco_component = (
        compile_component_to_mujoco(
            scientific_component,
            component_artifact_directory,

            include_visual_geometry_in_mujoco=False,
        )
    )

    simulation_runtime = (
        MuJoCoSimulationRuntime(
            compiled_mujoco_component
        )
    )

    if not (
        simulation_runtime
        .is_simulation_state_finite()
    ):
        raise RuntimeError(
            "Initial MuJoCo state is not finite"
        )

    runtime_validation_report = {
        "component_identifier": (
            scientific_component.id
        ),

        "validation_mode": (
            "direct_kinematic_state_setting_"
            "without_dynamic_stepping"
        ),

        "sample_support_body_identifier": (
            HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER
        ),

        "isolated_axis_results": [],

        "nested_motion_result": {},

        "joint_limit_results": [],

        "reset_validation": {},
    }

    print()
    print(
        "[RUNTIME VALIDATION] "
        "isolated-axis HWM003 motion"
    )

    for prismatic_joint in (
        x_prismatic_joint,
        y_prismatic_joint,
        z_prismatic_joint,
    ):
        simulation_runtime.reset_simulation()

        baseline_sample_support_position_meters = (
            simulation_runtime
            .get_body_world_position_meters(
                HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER
            )
        )

        simulation_runtime.set_prismatic_joint_position_meters(
            prismatic_joint.id,
            ISOLATED_AXIS_TEST_POSITION_METERS,
        )

        observed_joint_position_meters = (
            simulation_runtime
            .get_prismatic_joint_position_meters(
                prismatic_joint.id
            )
        )

        if not np.isclose(
            observed_joint_position_meters,
            ISOLATED_AXIS_TEST_POSITION_METERS,
            rtol=0.0,
            atol=1.0e-12,
        ):
            raise RuntimeError(
                "Prismatic joint readback "
                f"failed for {prismatic_joint.id!r}"
            )

        moved_sample_support_position_meters = (
            simulation_runtime
            .get_body_world_position_meters(
                HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER
            )
        )

        observed_displacement_meters = (
            _position_displacement(
                moved_sample_support_position_meters,
                baseline_sample_support_position_meters,
            )
        )

        expected_displacement_meters = (
            _as_numpy_vector(
                prismatic_joint.axis
            )
            *
            ISOLATED_AXIS_TEST_POSITION_METERS
        )

        _assert_position_close(
            observed_position_meters=(
                observed_displacement_meters
            ),

            expected_position_meters=(
                expected_displacement_meters
            ),

            description=(
                "Isolated sample-support motion "
                f"for {prismatic_joint.id}"
            ),
        )

        if not (
            simulation_runtime
            .is_simulation_state_finite()
        ):
            raise RuntimeError(
                "Non-finite state after "
                f"{prismatic_joint.id!r}"
            )

        print()
        print(
            "  joint:",
            prismatic_joint.id,
        )

        print(
            "    axis:",
            prismatic_joint.axis,
        )

        print(
            "    command [m]:",
            ISOLATED_AXIS_TEST_POSITION_METERS,
        )

        print(
            "    observed displacement [m]:",
            tuple(
                float(value)
                for value
                in observed_displacement_meters
            ),
        )

        print(
            "    expected displacement [m]:",
            tuple(
                float(value)
                for value
                in expected_displacement_meters
            ),
        )

        runtime_validation_report[
            "isolated_axis_results"
        ].append(
            {
                "joint_identifier": (
                    prismatic_joint.id
                ),

                "axis_component_frame": list(
                    prismatic_joint.axis
                ),

                "command_position_meters": (
                    ISOLATED_AXIS_TEST_POSITION_METERS
                ),

                "observed_displacement_meters": (
                    observed_displacement_meters
                    .tolist()
                ),

                "expected_displacement_meters": (
                    expected_displacement_meters
                    .tolist()
                ),

                "passed": True,
            }
        )

    print()
    print(
        "[RUNTIME VALIDATION] "
        "nested XYZ accumulation"
    )

    simulation_runtime.reset_simulation()

    baseline_position_by_body_identifier = {
        body_identifier: (
            simulation_runtime
            .get_body_world_position_meters(
                body_identifier
            )
        )

        for body_identifier
        in (
            x_virtual_body_identifier,
            y_virtual_body_identifier,
            z_virtual_body_identifier,
            HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER,
        )
    }

    simulation_runtime.set_prismatic_joint_position_meters(
        x_prismatic_joint.id,
        NESTED_X_POSITION_METERS,
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        y_prismatic_joint.id,
        NESTED_Y_POSITION_METERS,
    )

    simulation_runtime.set_prismatic_joint_position_meters(
        z_prismatic_joint.id,
        NESTED_Z_POSITION_METERS,
    )

    x_displacement_meters = (
        _as_numpy_vector(
            x_prismatic_joint.axis
        )
        *
        NESTED_X_POSITION_METERS
    )

    y_displacement_meters = (
        _as_numpy_vector(
            y_prismatic_joint.axis
        )
        *
        NESTED_Y_POSITION_METERS
    )

    z_displacement_meters = (
        _as_numpy_vector(
            z_prismatic_joint.axis
        )
        *
        NESTED_Z_POSITION_METERS
    )

    expected_displacement_by_body_identifier = {
        x_virtual_body_identifier: (
            x_displacement_meters
        ),

        y_virtual_body_identifier: (
            x_displacement_meters
            + y_displacement_meters
        ),

        z_virtual_body_identifier: (
            x_displacement_meters
            + y_displacement_meters
            + z_displacement_meters
        ),

        HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER: (
            x_displacement_meters
            + y_displacement_meters
            + z_displacement_meters
        ),
    }

    observed_nested_displacement_by_body_identifier = {}

    for (
        body_identifier,
        expected_displacement_meters,
    ) in (
        expected_displacement_by_body_identifier
        .items()
    ):
        final_body_position_meters = (
            simulation_runtime
            .get_body_world_position_meters(
                body_identifier
            )
        )

        observed_displacement_meters = (
            _position_displacement(
                final_body_position_meters,
                baseline_position_by_body_identifier[
                    body_identifier
                ],
            )
        )

        _assert_position_close(
            observed_position_meters=(
                observed_displacement_meters
            ),

            expected_position_meters=(
                expected_displacement_meters
            ),

            description=(
                "Nested displacement for "
                f"{body_identifier}"
            ),
        )

        observed_nested_displacement_by_body_identifier[
            body_identifier
        ] = (
            observed_displacement_meters
            .tolist()
        )

        print()
        print(
            "  body:",
            body_identifier,
        )

        print(
            "    observed displacement [m]:",
            tuple(
                float(value)
                for value
                in observed_displacement_meters
            ),
        )

        print(
            "    expected displacement [m]:",
            tuple(
                float(value)
                for value
                in expected_displacement_meters
            ),
        )

    baseline_z_to_sample_offset_meters = (
        _as_numpy_vector(
            baseline_position_by_body_identifier[
                HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER
            ]
        )
        -
        _as_numpy_vector(
            baseline_position_by_body_identifier[
                z_virtual_body_identifier
            ]
        )
    )

    final_z_to_sample_offset_meters = (
        _as_numpy_vector(
            simulation_runtime
            .get_body_world_position_meters(
                HWM003_SAMPLE_SUPPORT_PART_IDENTIFIER
            )
        )
        -
        _as_numpy_vector(
            simulation_runtime
            .get_body_world_position_meters(
                z_virtual_body_identifier
            )
        )
    )

    _assert_position_close(
        observed_position_meters=(
            final_z_to_sample_offset_meters
        ),

        expected_position_meters=(
            baseline_z_to_sample_offset_meters
        ),

        description=(
            "Fixed virtual-Z-to-HWM003 attachment"
        ),
    )

    if not (
        simulation_runtime
        .is_simulation_state_finite()
    ):
        raise RuntimeError(
            "Nested XYZ state is not finite"
        )

    runtime_validation_report[
        "nested_motion_result"
    ] = {
        "x_position_meters": (
            NESTED_X_POSITION_METERS
        ),

        "y_position_meters": (
            NESTED_Y_POSITION_METERS
        ),

        "z_position_meters": (
            NESTED_Z_POSITION_METERS
        ),

        "observed_body_displacements_meters": (
            observed_nested_displacement_by_body_identifier
        ),

        "fixed_terminal_attachment_preserved": (
            True
        ),

        "passed": True,
    }

    print()
    print(
        "[RUNTIME VALIDATION] "
        "joint-limit enforcement"
    )

    for prismatic_joint in (
        x_prismatic_joint,
        y_prismatic_joint,
        z_prismatic_joint,
    ):
        if (
            prismatic_joint.lower_limit
            is None
            or prismatic_joint.upper_limit
            is None
        ):
            raise RuntimeError(
                "Expected reviewed limits on "
                f"{prismatic_joint.id!r}"
            )

        simulation_runtime.reset_simulation()

        simulation_runtime.set_prismatic_joint_position_meters(
            prismatic_joint.id,
            prismatic_joint.lower_limit,
        )

        observed_lower_limit_meters = (
            simulation_runtime
            .get_prismatic_joint_position_meters(
                prismatic_joint.id
            )
        )

        simulation_runtime.set_prismatic_joint_position_meters(
            prismatic_joint.id,
            prismatic_joint.upper_limit,
        )

        observed_upper_limit_meters = (
            simulation_runtime
            .get_prismatic_joint_position_meters(
                prismatic_joint.id
            )
        )

        upper_limit_rejected = False

        try:
            simulation_runtime.set_prismatic_joint_position_meters(
                prismatic_joint.id,
                (
                    prismatic_joint.upper_limit
                    + LIMIT_OVERRUN_METERS
                ),
            )

        except JointPositionLimitError:
            upper_limit_rejected = True

        if not upper_limit_rejected:
            raise RuntimeError(
                "Runtime accepted a command "
                "above the upper joint limit for "
                f"{prismatic_joint.id!r}"
            )

        lower_limit_rejected = False

        try:
            simulation_runtime.set_prismatic_joint_position_meters(
                prismatic_joint.id,
                (
                    prismatic_joint.lower_limit
                    - LIMIT_OVERRUN_METERS
                ),
            )

        except JointPositionLimitError:
            lower_limit_rejected = True

        if not lower_limit_rejected:
            raise RuntimeError(
                "Runtime accepted a command "
                "below the lower joint limit for "
                f"{prismatic_joint.id!r}"
            )

        print()
        print(
            "  joint:",
            prismatic_joint.id,
        )

        print(
            "    accepted lower [m]:",
            observed_lower_limit_meters,
        )

        print(
            "    accepted upper [m]:",
            observed_upper_limit_meters,
        )

        print(
            "    rejected outside range: yes"
        )

        runtime_validation_report[
            "joint_limit_results"
        ].append(
            {
                "joint_identifier": (
                    prismatic_joint.id
                ),

                "lower_limit_meters": (
                    prismatic_joint.lower_limit
                ),

                "upper_limit_meters": (
                    prismatic_joint.upper_limit
                ),

                "lower_limit_accepted": True,

                "upper_limit_accepted": True,

                "below_lower_limit_rejected": (
                    True
                ),

                "above_upper_limit_rejected": (
                    True
                ),

                "passed": True,
            }
        )

    print()
    print(
        "[RUNTIME VALIDATION] reset"
    )

    simulation_runtime.reset_simulation()

    reset_joint_positions_meters = {
        prismatic_joint.id: (
            simulation_runtime
            .get_prismatic_joint_position_meters(
                prismatic_joint.id
            )
        )

        for prismatic_joint
        in (
            x_prismatic_joint,
            y_prismatic_joint,
            z_prismatic_joint,
        )
    }

    for (
        joint_identifier,
        reset_joint_position_meters,
    ) in reset_joint_positions_meters.items():
        if not np.isclose(
            reset_joint_position_meters,
            0.0,
            rtol=0.0,
            atol=1.0e-12,
        ):
            raise RuntimeError(
                "Runtime reset did not return "
                f"{joint_identifier!r} to zero"
            )

    if not (
        simulation_runtime
        .is_simulation_state_finite()
    ):
        raise RuntimeError(
            "Reset simulation state is not finite"
        )

    runtime_validation_report[
        "reset_validation"
    ] = {
        "joint_positions_meters": (
            reset_joint_positions_meters
        ),

        "finite_state": True,

        "passed": True,
    }

    runtime_validation_report[
        "overall_status"
    ] = "passed"

    runtime_validation_report[
        "dynamic_stepping_performed"
    ] = False

    runtime_validation_report[
        "collision_dynamics_evaluated"
    ] = False

    runtime_validation_report_file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    runtime_validation_report_file_path.write_text(
        json.dumps(
            runtime_validation_report,
            indent=2,
        ),
        encoding="utf-8",
    )

    print()
    print(
        "[RUNTIME VALIDATION] PASSED"
    )

    print(
        "[RUNTIME VALIDATION] "
        "dynamic stepping performed: no"
    )

    print(
        "[RUNTIME VALIDATION] "
        "collision dynamics evaluated: no"
    )

    print(
        "[RUNTIME VALIDATION] report:",
        runtime_validation_report_file_path,
    )


if __name__ == "__main__":
    main()