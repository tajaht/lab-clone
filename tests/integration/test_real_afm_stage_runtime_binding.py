import os
from pathlib import Path

import numpy as np
import pytest

from labclone.integration.track_a_afm_runtime import (
    TrackAAFMRuntimeBinding,
)


LABCLONE_WORKSPACE_ENVIRONMENT_VARIABLE = (
    "LABCLONE_WORKSPACE"
)

POSITION_ABSOLUTE_TOLERANCE_METERS = (
    1.0e-10
)


def _get_configured_workspace_root() -> Path:
    configured_workspace_root = os.environ.get(
        LABCLONE_WORKSPACE_ENVIRONMENT_VARIABLE
    )

    if not configured_workspace_root:
        pytest.skip(
            "LABCLONE_WORKSPACE is not configured."
        )

    workspace_root = Path(
        configured_workspace_root
    )

    required_component_path = (
        workspace_root
        / "components"
        / "cmp_edu_afm_001"
        / "component_simulation_ready.json"
    )

    if not required_component_path.is_file():
        pytest.skip(
            "Real EDU-AFM simulation-ready "
            "component artifact is unavailable."
        )

    return workspace_root


def test_real_edu_afm_stage_adapter_moves_hwm003_through_reviewed_xyz_mechanism() -> None:
    workspace_root = (
        _get_configured_workspace_root()
    )

    runtime_binding = (
        TrackAAFMRuntimeBinding
        .create_from_workspace(
            workspace_root=workspace_root
        )
    )

    runtime_binding.reset_to_nominal_position()

    stage_pose = runtime_binding.set_position(
        x_position_meters=4.0e-6,
        y_position_meters=-3.0e-6,
        z_position_meters=2.0e-6,
    )

    logical_position = (
        runtime_binding
        .get_logical_afm_position()
    )

    assert np.isclose(
        logical_position.x_position_meters,
        4.0e-6,
        rtol=0.0,
        atol=1.0e-12,
    )

    assert np.isclose(
        logical_position.y_position_meters,
        -3.0e-6,
        rtol=0.0,
        atol=1.0e-12,
    )

    assert np.isclose(
        logical_position.z_position_meters,
        2.0e-6,
        rtol=0.0,
        atol=1.0e-12,
    )

    observed_hwm003_displacement_meters = (
        runtime_binding
        .get_hwm003_world_displacement_from_nominal_meters()
    )

    expected_hwm003_displacement_meters = (
        4.0e-6,
        2.0e-6,
        3.0e-6,
    )

    assert np.allclose(
        observed_hwm003_displacement_meters,
        expected_hwm003_displacement_meters,
        rtol=0.0,
        atol=POSITION_ABSOLUTE_TOLERANCE_METERS,
    )

    assert (
        stage_pose.hwm003_world_position_meters
        is not None
    )

    assert (
        runtime_binding
        .simulation_runtime
        .is_simulation_state_finite()
    )

    reset_pose = (
        runtime_binding
        .reset_to_nominal_position()
    )

    assert np.allclose(
        (
            reset_pose
            .logical_afm_position
            .x_position_meters,
            reset_pose
            .logical_afm_position
            .y_position_meters,
            reset_pose
            .logical_afm_position
            .z_position_meters,
        ),
        (0.0, 0.0, 0.0),
        rtol=0.0,
        atol=1.0e-12,
    )