from collections.abc import Callable, Mapping
from dataclasses import dataclass


THORLABS_EDU_AFM_FINE_SCAN_MINIMUM_POSITION_METERS = -10.0e-6
THORLABS_EDU_AFM_FINE_SCAN_MAXIMUM_POSITION_METERS = 10.0e-6

EDU_AFM_SAMPLE_SUPPORT_BODY_IDENTIFIER = "part_0036"


class AFMStageTravelLimitError(ValueError):
    """Raised when a requested AFM stage position exceeds its limits."""


@dataclass(frozen=True)
class AFMStageJointIdentifiers:
    x_joint_identifier: str
    y_joint_identifier: str
    z_joint_identifier: str


@dataclass(frozen=True)
class AFMStagePosition:
    x_position_meters: float
    y_position_meters: float
    z_position_meters: float


@dataclass(frozen=True)
class AFMStageTravelLimits:
    minimum_x_position_meters: float
    maximum_x_position_meters: float

    minimum_y_position_meters: float
    maximum_y_position_meters: float

    minimum_z_position_meters: float
    maximum_z_position_meters: float

    @classmethod
    def edu_afm_fine_scan_limits(
        cls,
    ) -> "AFMStageTravelLimits":
        minimum_position_meters = (
            THORLABS_EDU_AFM_FINE_SCAN_MINIMUM_POSITION_METERS
        )

        maximum_position_meters = (
            THORLABS_EDU_AFM_FINE_SCAN_MAXIMUM_POSITION_METERS
        )

        return cls(
            minimum_x_position_meters=minimum_position_meters,
            maximum_x_position_meters=maximum_position_meters,
            minimum_y_position_meters=minimum_position_meters,
            maximum_y_position_meters=maximum_position_meters,
            minimum_z_position_meters=minimum_position_meters,
            maximum_z_position_meters=maximum_position_meters,
        )


@dataclass(frozen=True)
class AFMStagePose:
    logical_afm_position: AFMStagePosition

    hwm003_world_position_meters: (
        tuple[float, float, float] | None
    )


JointPositionWriter = Callable[
    [Mapping[str, float]],
    None,
]

BodyWorldPositionReader = Callable[
    [str],
    tuple[float, float, float],
]


class TrackAAFMStageAdapter:
    """
    Connect logical AFM XYZ coordinates to Track A stage state.

    The adapter works entirely with LabClone joint and body identifiers.
    It never knows or hard-codes MuJoCo qpos array indices.

    Logical coordinate convention:

        AFM +X -> Track A logical +X
        AFM +Y -> Track A logical +Y
        AFM +Z -> Track A logical +Z

    Track A's canonical joints already encode the corresponding
    component-frame physical directions.
    """

    def __init__(
        self,
        *,
        stage_joint_identifiers: AFMStageJointIdentifiers,
        write_joint_positions_by_identifier: JointPositionWriter,
        read_body_world_position_meters: (
            BodyWorldPositionReader | None
        ) = None,
        sample_support_body_identifier: str = (
            EDU_AFM_SAMPLE_SUPPORT_BODY_IDENTIFIER
        ),
        travel_limits: AFMStageTravelLimits | None = None,
    ) -> None:
        self._stage_joint_identifiers = (
            stage_joint_identifiers
        )

        self._write_joint_positions_by_identifier = (
            write_joint_positions_by_identifier
        )

        self._read_body_world_position_meters = (
            read_body_world_position_meters
        )

        self._sample_support_body_identifier = (
            sample_support_body_identifier
        )

        self._travel_limits = (
            travel_limits
            if travel_limits is not None
            else AFMStageTravelLimits.edu_afm_fine_scan_limits()
        )

    def set_position(
        self,
        *,
        x_position_meters: float,
        y_position_meters: float,
        z_position_meters: float,
    ) -> AFMStagePose:
        requested_position = AFMStagePosition(
            x_position_meters=x_position_meters,
            y_position_meters=y_position_meters,
            z_position_meters=z_position_meters,
        )

        self.validate_position(
            requested_position
        )

        requested_joint_position_by_identifier = {
            (
                self
                ._stage_joint_identifiers
                .x_joint_identifier
            ): requested_position.x_position_meters,

            (
                self
                ._stage_joint_identifiers
                .y_joint_identifier
            ): requested_position.y_position_meters,

            (
                self
                ._stage_joint_identifiers
                .z_joint_identifier
            ): requested_position.z_position_meters,
        }

        self._write_joint_positions_by_identifier(
            requested_joint_position_by_identifier
        )

        hwm003_world_position_meters = None

        if (
            self._read_body_world_position_meters
            is not None
        ):
            hwm003_world_position_meters = (
                self._read_body_world_position_meters(
                    self._sample_support_body_identifier
                )
            )

        return AFMStagePose(
            logical_afm_position=requested_position,
            hwm003_world_position_meters=(
                hwm003_world_position_meters
            ),
        )

    def validate_position(
        self,
        requested_position: AFMStagePosition,
    ) -> None:
        self._validate_axis_position(
            axis_name="X",
            requested_position_meters=(
                requested_position.x_position_meters
            ),
            minimum_position_meters=(
                self
                ._travel_limits
                .minimum_x_position_meters
            ),
            maximum_position_meters=(
                self
                ._travel_limits
                .maximum_x_position_meters
            ),
        )

        self._validate_axis_position(
            axis_name="Y",
            requested_position_meters=(
                requested_position.y_position_meters
            ),
            minimum_position_meters=(
                self
                ._travel_limits
                .minimum_y_position_meters
            ),
            maximum_position_meters=(
                self
                ._travel_limits
                .maximum_y_position_meters
            ),
        )

        self._validate_axis_position(
            axis_name="Z",
            requested_position_meters=(
                requested_position.z_position_meters
            ),
            minimum_position_meters=(
                self
                ._travel_limits
                .minimum_z_position_meters
            ),
            maximum_position_meters=(
                self
                ._travel_limits
                .maximum_z_position_meters
            ),
        )

    @staticmethod
    def afm_logical_position_to_component_translation(
        *,
        x_position_meters: float,
        y_position_meters: float,
        z_position_meters: float,
    ) -> tuple[float, float, float]:
        """
        Convert AFM logical displacement to component-frame displacement.

        AFM (x, y, z) -> component (x, z, -y).

        Do not use this conversion when directly commanding Track A's
        logical XYZ joints. Their axis directions are already encoded.
        """

        return (
            x_position_meters,
            z_position_meters,
            -y_position_meters,
        )

    @staticmethod
    def _validate_axis_position(
        *,
        axis_name: str,
        requested_position_meters: float,
        minimum_position_meters: float,
        maximum_position_meters: float,
    ) -> None:
        if (
            minimum_position_meters
            <= requested_position_meters
            <= maximum_position_meters
        ):
            return

        raise AFMStageTravelLimitError(
            f"Requested AFM {axis_name} position "
            f"{requested_position_meters:.9e} m is outside "
            f"[{minimum_position_meters:.9e}, "
            f"{maximum_position_meters:.9e}] m."
        )