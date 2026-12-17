"""Mechanical execution of compiled MuJoCo components."""

from __future__ import annotations

import numpy as np

from labclone.compiler import (
    CompiledMuJoCoComponent,
)


class MuJoCoRuntimeError(RuntimeError):
    """Raised when compiled MuJoCo execution fails."""


class JointPositionLimitError(
    MuJoCoRuntimeError
):
    """Raised when a requested joint position exceeds its limits."""


class MuJoCoSimulationRuntime:
    """Runtime wrapper for a compiled MuJoCo component."""

    def __init__(
        self,
        compiled_mujoco_component: (
            CompiledMuJoCoComponent
        ),
    ) -> None:
        try:
            import mujoco
        except ImportError as import_error:
            raise MuJoCoRuntimeError(
                "MuJoCo is not installed"
            ) from import_error

        self._mujoco = mujoco

        self.compiled_mujoco_component = (
            compiled_mujoco_component
        )

        self.mujoco_model = (
            compiled_mujoco_component
            .mujoco_model
        )

        self.mujoco_data = (
            mujoco.MjData(
                self.mujoco_model
            )
        )

        mujoco.mj_forward(
            self.mujoco_model,
            self.mujoco_data,
        )

    def reset_simulation(self) -> None:
        """Reset dynamic state to the compiled initial configuration."""

        self._mujoco.mj_resetData(
            self.mujoco_model,
            self.mujoco_data,
        )

        self._mujoco.mj_forward(
            self.mujoco_model,
            self.mujoco_data,
        )

    def step_simulation(
        self,
        number_of_steps: int = 1,
    ) -> None:
        """Advance MuJoCo by a specified number of integration steps."""

        if number_of_steps <= 0:
            raise ValueError(
                "number_of_steps must be positive"
            )

        for _simulation_step_index in range(
            number_of_steps
        ):
            self._mujoco.mj_step(
                self.mujoco_model,
                self.mujoco_data,
            )

        if not (
            self.is_simulation_state_finite()
        ):
            raise MuJoCoRuntimeError(
                "MuJoCo produced non-finite "
                "simulation state"
            )

    def _get_mujoco_joint_identifier(
        self,
        labclone_joint_identifier: str,
    ) -> int:
        try:
            return (
                self
                .compiled_mujoco_component
                .mujoco_joint_identifier_by_labclone_joint_identifier[
                    labclone_joint_identifier
                ]
            )

        except KeyError as identifier_error:
            raise MuJoCoRuntimeError(
                "Unknown executable LabClone "
                f"joint: {labclone_joint_identifier}"
            ) from identifier_error

    def set_prismatic_joint_position_meters(
        self,
        labclone_joint_identifier: str,
        target_position_meters: float,
    ) -> None:
        """Set a prismatic joint state after enforcing limits.

        This is a direct kinematic state operation, not an
        actuator or hardware-control command.
        """

        mujoco_joint_identifier = (
            self._get_mujoco_joint_identifier(
                labclone_joint_identifier
            )
        )

        mujoco_joint_type = int(
            self.mujoco_model.jnt_type[
                mujoco_joint_identifier
            ]
        )

        expected_prismatic_joint_type = int(
            self._mujoco
            .mjtJoint
            .mjJNT_SLIDE
        )

        if (
            mujoco_joint_type
            != expected_prismatic_joint_type
        ):
            raise MuJoCoRuntimeError(
                "Requested joint is not "
                "prismatic"
            )

        is_joint_limited = bool(
            self.mujoco_model.jnt_limited[
                mujoco_joint_identifier
            ]
        )

        if is_joint_limited:
            (
                lower_position_limit_meters,
                upper_position_limit_meters,
            ) = (
                self.mujoco_model.jnt_range[
                    mujoco_joint_identifier
                ]
            )

            if not (
                lower_position_limit_meters
                <= target_position_meters
                <= upper_position_limit_meters
            ):
                raise JointPositionLimitError(
                    "Requested position "
                    f"{target_position_meters} m "
                    "is outside joint limits "
                    f"[{lower_position_limit_meters}, "
                    f"{upper_position_limit_meters}] m"
                )

        joint_position_address = int(
            self.mujoco_model.jnt_qposadr[
                mujoco_joint_identifier
            ]
        )

        joint_velocity_address = int(
            self.mujoco_model.jnt_dofadr[
                mujoco_joint_identifier
            ]
        )

        self.mujoco_data.qpos[
            joint_position_address
        ] = target_position_meters

        self.mujoco_data.qvel[
            joint_velocity_address
        ] = 0.0

        self._mujoco.mj_forward(
            self.mujoco_model,
            self.mujoco_data,
        )

    def get_prismatic_joint_position_meters(
        self,
        labclone_joint_identifier: str,
    ) -> float:
        """Return the current prismatic-joint position."""

        mujoco_joint_identifier = (
            self._get_mujoco_joint_identifier(
                labclone_joint_identifier
            )
        )

        joint_position_address = int(
            self.mujoco_model.jnt_qposadr[
                mujoco_joint_identifier
            ]
        )

        return float(
            self.mujoco_data.qpos[
                joint_position_address
            ]
        )

    def get_body_world_position_meters(
        self,
        labclone_body_identifier: str,
    ) -> tuple[float, float, float]:
        """Return a body's current world-frame origin."""

        try:
            mujoco_body_identifier = (
                self
                .compiled_mujoco_component
                .mujoco_body_identifier_by_labclone_body_identifier[
                    labclone_body_identifier
                ]
            )

        except KeyError as identifier_error:
            raise MuJoCoRuntimeError(
                "Unknown LabClone body: "
                f"{labclone_body_identifier}"
            ) from identifier_error

        body_world_position_meters = (
            self.mujoco_data.xpos[
                mujoco_body_identifier
            ]
        )

        return tuple(
            float(position_coordinate)
            for position_coordinate
            in body_world_position_meters
        )

    def is_simulation_state_finite(
        self,
    ) -> bool:
        """Return whether primary dynamic state remains finite."""

        return bool(
            np.all(
                np.isfinite(
                    self.mujoco_data.qpos
                )
            )
            and np.all(
                np.isfinite(
                    self.mujoco_data.qvel
                )
            )
            and np.all(
                np.isfinite(
                    self.mujoco_data.xpos
                )
            )
        )