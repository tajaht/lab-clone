import numpy as np
import pytest

from pydantic import ValidationError

from labclone.core import (
    Transform,
    RigidBody,
    Joint,
    ScientificComponent,
)

from labclone.scene.placement import (
    snap_transform,
)


def test_transform_roundtrip():

    transform = Transform(
        translation=(1, 2, 3),
        quaternion=(
            2**-0.5,
            0,
            0,
            2**-0.5,
        ),
    )

    point = np.array([1.0, 0, 0])

    assert np.allclose(
        transform.apply(point),
        [1, 3, 3],
    )

    assert np.allclose(
        transform.inverse().apply(
            transform.apply(point)
        ),
        point,
    )

    assert np.allclose(
        transform.compose(
            transform.inverse()
        ).matrix(),
        np.eye(4),
    )


def test_snap():

    world_a = Transform(
        translation=(1, 0, 0)
    )

    interface_a = Transform(
        translation=(0, 2, 0)
    )

    interface_b = Transform(
        translation=(0, 0, 3)
    )

    world_b = snap_transform(
        world_a,
        interface_a,
        interface_b,
    )

    assert np.allclose(
        world_b.compose(interface_b).matrix(),
        world_a.compose(interface_a).matrix(),
    )


def test_component_roundtrip(tmp_path):

    component = ScientificComponent(
        id="test",
        bodies=[
            RigidBody(id="base")
        ],
    )

    path = component.save(
        tmp_path / "component.json"
    )

    restored = ScientificComponent.load(path)

    assert restored == component


def test_invalid_graph():

    with pytest.raises(
        ValidationError,
        match="unknown body",
    ):

        ScientificComponent(
            id="c",
            bodies=[
                RigidBody(id="a")
            ],
            joints=[
                Joint(
                    id="j",
                    parent="a",
                    child="b",
                    joint_type="fixed",
                    axis=(0, 0, 0),
                    source="manual",
                )
            ],
        )


def test_cycle():

    joints = [

        Joint(
            id="j1",
            parent="a",
            child="b",
            joint_type="fixed",
            axis=(0, 0, 0),
            source="manual",
        ),

        Joint(
            id="j2",
            parent="b",
            child="a",
            joint_type="fixed",
            axis=(0, 0, 0),
            source="manual",
        ),
    ]

    with pytest.raises(
        ValidationError,
        match="cycle",
    ):

        ScientificComponent(
            id="c",
            bodies=[
                RigidBody(id="a"),
                RigidBody(id="b"),
            ],
            joints=joints,
        )