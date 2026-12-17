from __future__ import annotations

from dataclasses import dataclass
from math import isclose
from pathlib import Path

from labclone.compiler import (
    compile_component_to_mujoco,
)
from labclone.core import ScientificComponent
from labclone.integration.afm_stage import (
    AFMStageJointIdentifiers,
    AFMStagePose,
    EDU_AFM_SAMPLE_SUPPORT_BODY_IDENTIFIER,
    TrackAAFMStageAdapter,
    AFMStagePosition,
)
from labclone.integration.edu_afm_artifacts import (
    EDU_AFM_COMPONENT_IDENTIFIER,
    EduAfmArtifactPaths,
)
from labclone.simulation.runtime import (
    MuJoCoSimulationRuntime,
)


EXPECTED_X_JOINT_AXIS_COMPONENT_FRAME = (
    1.0,
    0.0,
    0.0,
)

EXPECTED_Y_JOINT_AXIS_COMPONENT_FRAME = (
    0.0,
    0.0,
    -1.0,
)

EXPECTED_Z_JOINT_AXIS_COMPONENT_FRAME = (
    0.0,
    1.0,
    0.0,
)

JOINT_AXIS_ABSOLUTE_TOLERANCE = 1.0e-12


class TrackAAFMRuntimeBindingError(
    RuntimeError
):
    """Raised when the real EDU-AFM runtime cannot be bound safely."""


@dataclass
class TrackAAFMRuntimeBinding:
    """
    Concrete connection between the Track D AFM adapter and Track A.

    The object owns the compiled MuJoCo runtime for the real EDU-AFM and
    exposes logical AFM XYZ positioning without exposing qpos indices.
    """

    scientific_component: ScientificComponent
    simulation_runtime: MuJoCoSimulationRuntime
    stage_adapter: TrackAAFMStageAdapter
    stage_joint_identifiers: AFMStageJointIdentifiers
    nominal_hwm003_world_position_meters: tuple[
        float,
        float,
        float,
    ]

    @classmethod
    def create_from_workspace(
        cls,
        *,
        workspace_root: Path,
    ) -> "TrackAAFMRuntimeBinding":
        artifact_paths = (
            EduAfmArtifactPaths
            .from_workspace_root(
                workspace_root
            )
        )

        if not (
            artifact_paths
            .simulation_ready_component_path
            .is_file()
        ):
            raise TrackAAFMRuntimeBindingError(
                "Missing simulation-ready EDU-AFM component: "
                f"{artifact_paths.simulation_ready_component_path}"
            )

        scientific_component = (
            ScientificComponent.load(
                artifact_paths
                .simulation_ready_component_path
            )
        )

        if (
            scientific_component.id
            != EDU_AFM_COMPONENT_IDENTIFIER
        ):
            raise TrackAAFMRuntimeBindingError(
                "Unexpected component identifier. "
                f"Expected {EDU_AFM_COMPONENT_IDENTIFIER!r}, "
                f"received {scientific_component.id!r}."
            )

        stage_joint_identifiers = (
            _resolve_edu_afm_stage_joint_identifiers(
                scientific_component
            )
        )

        compiled_mujoco_component = (
            compile_component_to_mujoco(
                scientific_component,
                artifact_paths.component_directory,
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
            raise TrackAAFMRuntimeBindingError(
                "Initial real EDU-AFM MuJoCo state "
                "is not finite."
            )

        simulation_runtime.reset_simulation()

        nominal_hwm003_world_position_meters = (
            simulation_runtime
            .get_body_world_position_meters(
                EDU_AFM_SAMPLE_SUPPORT_BODY_IDENTIFIER
            )
        )

        def write_joint_positions_by_identifier(
            requested_joint_position_by_identifier: (
                dict[str, float]
            ),
        ) -> None:
            for (
                labclone_joint_identifier,
                target_position_meters,
            ) in (
                requested_joint_position_by_identifier
                .items()
            ):
                simulation_runtime.set_prismatic_joint_position_meters(
                    labclone_joint_identifier,
                    target_position_meters,
                )

        stage_adapter = TrackAAFMStageAdapter(
            stage_joint_identifiers=(
                stage_joint_identifiers
            ),
            write_joint_positions_by_identifier=(
                write_joint_positions_by_identifier
            ),
            read_body_world_position_meters=(
                simulation_runtime
                .get_body_world_position_meters
            ),
        )

        return cls(
            scientific_component=scientific_component,
            simulation_runtime=simulation_runtime,
            stage_adapter=stage_adapter,
            stage_joint_identifiers=(
                stage_joint_identifiers
            ),
            nominal_hwm003_world_position_meters=(
                nominal_hwm003_world_position_meters
            ),
        )

    def set_position(
        self,
        *,
        x_position_meters: float,
        y_position_meters: float,
        z_position_meters: float,
    ) -> AFMStagePose:
        return self.stage_adapter.set_position(
            x_position_meters=x_position_meters,
            y_position_meters=y_position_meters,
            z_position_meters=z_position_meters,
        )

    def reset_to_nominal_position(
        self,
    ) -> AFMStagePose:
        self.simulation_runtime.reset_simulation()

        return AFMStagePose(
            logical_afm_position=(
                self.get_logical_afm_position()
            ),
            hwm003_world_position_meters=(
                self.simulation_runtime
                .get_body_world_position_meters(
                    EDU_AFM_SAMPLE_SUPPORT_BODY_IDENTIFIER
                )
            ),
        )

    def get_logical_afm_position(
    self,
) -> AFMStagePosition:
        from labclone.integration.afm_stage import (
            AFMStagePosition,
        )

        return AFMStagePosition(
            x_position_meters=(
                self.simulation_runtime
                .get_prismatic_joint_position_meters(
                    self
                    .stage_joint_identifiers
                    .x_joint_identifier
                )
            ),
            y_position_meters=(
                self.simulation_runtime
                .get_prismatic_joint_position_meters(
                    self
                    .stage_joint_identifiers
                    .y_joint_identifier
                )
            ),
            z_position_meters=(
                self.simulation_runtime
                .get_prismatic_joint_position_meters(
                    self
                    .stage_joint_identifiers
                    .z_joint_identifier
                )
            ),
        )

    def get_hwm003_world_displacement_from_nominal_meters(
        self,
    ) -> tuple[float, float, float]:
        current_world_position_meters = (
            self.simulation_runtime
            .get_body_world_position_meters(
                EDU_AFM_SAMPLE_SUPPORT_BODY_IDENTIFIER
            )
        )

        return tuple(
            current_coordinate_meters
            - nominal_coordinate_meters
            for (
                current_coordinate_meters,
                nominal_coordinate_meters,
            )
            in zip(
                current_world_position_meters,
                self
                .nominal_hwm003_world_position_meters,
                strict=True,
            )
        )


def _resolve_edu_afm_stage_joint_identifiers(
    scientific_component: ScientificComponent,
) -> AFMStageJointIdentifiers:
    prismatic_joints = [
        component_joint
        for component_joint
        in scientific_component.joints
        if component_joint.joint_type
        == "prismatic"
    ]

    if len(prismatic_joints) != 3:
        raise TrackAAFMRuntimeBindingError(
            "Expected exactly three prismatic joints "
            "for the reviewed EDU-AFM XYZ mechanism, "
            f"received {len(prismatic_joints)}."
        )

    x_joint_identifier = (
        _find_joint_identifier_by_component_axis(
            prismatic_joints=prismatic_joints,
            expected_axis=(
                EXPECTED_X_JOINT_AXIS_COMPONENT_FRAME
            ),
            logical_axis_name="X",
        )
    )

    y_joint_identifier = (
        _find_joint_identifier_by_component_axis(
            prismatic_joints=prismatic_joints,
            expected_axis=(
                EXPECTED_Y_JOINT_AXIS_COMPONENT_FRAME
            ),
            logical_axis_name="Y",
        )
    )

    z_joint_identifier = (
        _find_joint_identifier_by_component_axis(
            prismatic_joints=prismatic_joints,
            expected_axis=(
                EXPECTED_Z_JOINT_AXIS_COMPONENT_FRAME
            ),
            logical_axis_name="Z",
        )
    )

    return AFMStageJointIdentifiers(
        x_joint_identifier=x_joint_identifier,
        y_joint_identifier=y_joint_identifier,
        z_joint_identifier=z_joint_identifier,
    )


def _find_joint_identifier_by_component_axis(
    *,
    prismatic_joints,
    expected_axis: tuple[
        float,
        float,
        float,
    ],
    logical_axis_name: str,
) -> str:
    matching_joint_identifiers = [
        component_joint.id
        for component_joint
        in prismatic_joints
        if _axes_match(
            observed_axis=tuple(
                float(axis_coordinate)
                for axis_coordinate
                in component_joint.axis
            ),
            expected_axis=expected_axis,
        )
    ]

    if len(matching_joint_identifiers) != 1:
        raise TrackAAFMRuntimeBindingError(
            "Expected exactly one prismatic joint "
            f"for logical AFM {logical_axis_name}, "
            "using reviewed component-frame axis "
            f"{expected_axis}; found "
            f"{matching_joint_identifiers}."
        )

    return matching_joint_identifiers[0]


def _axes_match(
    *,
    observed_axis: tuple[
        float,
        float,
        float,
    ],
    expected_axis: tuple[
        float,
        float,
        float,
    ],
) -> bool:
    return all(
        isclose(
            observed_coordinate,
            expected_coordinate,
            rel_tol=0.0,
            abs_tol=(
                JOINT_AXIS_ABSOLUTE_TOLERANCE
            ),
        )
        for (
            observed_coordinate,
            expected_coordinate,
        )
        in zip(
            observed_axis,
            expected_axis,
            strict=True,
        )
    )