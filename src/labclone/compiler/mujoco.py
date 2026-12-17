"""Deterministic ScientificComponent-to-MuJoCo compilation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ElementTree

import numpy as np

from labclone.core import (
    Joint,
    RigidBody,
    ScientificComponent,
    Transform,
)


class MuJoCoCompilationError(RuntimeError):
    """Raised when a ScientificComponent cannot be compiled safely."""


@dataclass
class CompiledMuJoCoComponent:
    """Simulator-specific compiled representation of a ScientificComponent."""

    scientific_component_identifier: str
    mujoco_model: Any
    mujoco_xml_string: str

    mujoco_body_name_by_labclone_body_identifier: dict[str, str]
    mujoco_joint_name_by_labclone_joint_identifier: dict[str, str]

    mujoco_body_identifier_by_labclone_body_identifier: dict[str, int]
    mujoco_joint_identifier_by_labclone_joint_identifier: dict[str, int]

    mesh_asset_bytes_by_virtual_file_name: dict[str, bytes]

    def save_artifacts(
        self,
        output_directory: str | Path,
    ) -> Path:
        """Save reloadable MJCF and its virtual mesh assets."""

        output_directory = Path(
            output_directory
        )

        if (
            output_directory.exists()
            and any(output_directory.iterdir())
        ):
            raise MuJoCoCompilationError(
                "Compiled MuJoCo output directory "
                "must be empty"
            )

        output_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        mujoco_xml_file_path = (
            output_directory / "model.xml"
        )

        mujoco_xml_file_path.write_text(
            self.mujoco_xml_string,
            encoding="utf-8",
        )

        for (
            virtual_file_name,
            mesh_asset_bytes,
        ) in (
            self
            .mesh_asset_bytes_by_virtual_file_name
            .items()
        ):
            mesh_asset_file_path = (
                output_directory
                / virtual_file_name
            )

            mesh_asset_file_path.write_bytes(
                mesh_asset_bytes
            )

        return mujoco_xml_file_path


def _format_numeric_sequence(
    numeric_values,
) -> str:
    """Format numeric values reproducibly for MJCF."""

    return " ".join(
        format(
            float(numeric_value),
            ".12g",
        )
        for numeric_value in numeric_values
    )


def _validate_component_for_mujoco(
    scientific_component: ScientificComponent,
) -> None:
    """Validate restrictions of the current MuJoCo backend."""

    if scientific_component.interfaces:
        raise MuJoCoCompilationError(
            "Interface compilation is deferred "
            "until interface-to-body attachment "
            "semantics are defined"
        )

    body_by_identifier = {
        rigid_body.id: rigid_body
        for rigid_body
        in scientific_component.bodies
    }

    moving_joints = [
        component_joint
        for component_joint
        in scientific_component.joints
        if component_joint.joint_type
        != "fixed"
    ]

    if moving_joints:
        joint_axis_coordinate_frame = (
            scientific_component
            .metadata
            .get(
                "joint_axis_coordinate_frame"
            )
        )

        if (
            joint_axis_coordinate_frame
            != "component"
        ):
            raise MuJoCoCompilationError(
                "Moving-joint compilation requires "
                "joint axes explicitly documented "
                "in the component coordinate frame"
            )

    for component_joint in (
        scientific_component.joints
    ):
        if (
            component_joint.joint_type
            == "revolute"
        ):
            raise MuJoCoCompilationError(
                "Revolute-joint compilation is "
                "deferred until the canonical "
                "pivot-location contract is defined"
            )

        if (
            component_joint.joint_type
            == "prismatic"
        ):
            moving_rigid_body = (
                body_by_identifier[
                    component_joint.child
                ]
            )

            if (
                moving_rigid_body.mass is None
                or moving_rigid_body.inertia
                is None
            ):
                raise MuJoCoCompilationError(
                    "Moving body "
                    f"{moving_rigid_body.id!r} "
                    "requires explicit mass and "
                    "inertia. LabClone will not "
                    "infer physical mass properties "
                    "from visual CAD geometry."
                )

    for rigid_body in (
        scientific_component.bodies
    ):
        has_mass = (
            rigid_body.mass is not None
        )

        has_inertia = (
            rigid_body.inertia is not None
        )

        if has_mass != has_inertia:
            raise MuJoCoCompilationError(
                f"Body {rigid_body.id!r} must "
                "provide both mass and inertia, "
                "or neither"
            )


def _calculate_body_to_parent_transform(
    rigid_body: RigidBody,
    parent_rigid_body: RigidBody | None,
) -> Transform:
    """Convert component-relative rest poses into parent-relative poses."""

    if parent_rigid_body is None:
        return rigid_body.local_transform

    component_to_parent_transform = (
        parent_rigid_body
        .local_transform
        .inverse()
    )

    return (
        component_to_parent_transform
        .compose(
            rigid_body.local_transform
        )
    )


def _append_inertial_properties(
    mujoco_body_element,
    rigid_body: RigidBody,
) -> None:
    """Append explicitly supplied inertial properties."""

    if (
        rigid_body.mass is None
        and rigid_body.inertia is None
    ):
        return

    assert rigid_body.mass is not None
    assert rigid_body.inertia is not None

    inertial_attributes = {
        "pos": "0 0 0",
        "mass": format(
            rigid_body.mass,
            ".12g",
        ),
    }

    if len(rigid_body.inertia) == 3:
        inertial_attributes[
            "diaginertia"
        ] = _format_numeric_sequence(
            rigid_body.inertia
        )

    elif len(rigid_body.inertia) == 6:
        inertial_attributes[
            "fullinertia"
        ] = _format_numeric_sequence(
            rigid_body.inertia
        )

    else:
        raise MuJoCoCompilationError(
            f"Body {rigid_body.id!r} has "
            "unsupported inertia length"
        )

    ElementTree.SubElement(
        mujoco_body_element,
        "inertial",
        inertial_attributes,
    )


def _load_mesh_asset(
    *,
    mesh_reference: str,
    component_artifact_directory: Path,
    virtual_mesh_file_name: str,
    mesh_asset_name: str,
    mujoco_asset_element,
    mesh_asset_bytes_by_virtual_file_name: dict[
        str,
        bytes,
    ],
) -> str:
    """Load a component mesh into MuJoCo's virtual filesystem."""

    source_mesh_file_path = Path(
        mesh_reference
    )

    if not source_mesh_file_path.is_absolute():
        source_mesh_file_path = (
            component_artifact_directory
            / source_mesh_file_path
        )

    if not source_mesh_file_path.is_file():
        raise MuJoCoCompilationError(
            "Referenced mesh file does not "
            f"exist: {source_mesh_file_path}"
        )

    supported_mesh_suffixes = {
        ".obj",
        ".stl",
        ".msh",
    }

    if (
        source_mesh_file_path.suffix.lower()
        not in supported_mesh_suffixes
    ):
        raise MuJoCoCompilationError(
            "Unsupported MuJoCo mesh format: "
            f"{source_mesh_file_path.suffix}"
        )

    ElementTree.SubElement(
        mujoco_asset_element,
        "mesh",
        {
            "name": mesh_asset_name,
            "file": virtual_mesh_file_name,
        },
    )

    mesh_asset_bytes_by_virtual_file_name[
        virtual_mesh_file_name
    ] = source_mesh_file_path.read_bytes()

    return mesh_asset_name


def _append_body_mesh_geometry(
    *,
    rigid_body: RigidBody,
    body_index: int,
    include_visual_geometry_in_mujoco: bool,
    mujoco_body_element,
    mujoco_asset_element,
    component_artifact_directory: Path,
    mesh_asset_bytes_by_virtual_file_name: dict[
        str,
        bytes,
    ],
) -> None:
    """Append separate visual and collision mesh representations."""

    if (
        include_visual_geometry_in_mujoco
        and rigid_body.visual_mesh is not None
    ):
        visual_mesh_suffix = Path(
            rigid_body.visual_mesh
        ).suffix.lower()

        visual_mesh_asset_name = (
            f"labclone_visual_mesh_"
            f"{body_index:04d}"
        )

        visual_mesh_virtual_file_name = (
            f"{visual_mesh_asset_name}"
            f"{visual_mesh_suffix}"
        )

        _load_mesh_asset(
            mesh_reference=(
                rigid_body.visual_mesh
            ),
            component_artifact_directory=(
                component_artifact_directory
            ),
            virtual_mesh_file_name=(
                visual_mesh_virtual_file_name
            ),
            mesh_asset_name=(
                visual_mesh_asset_name
            ),
            mujoco_asset_element=(
                mujoco_asset_element
            ),
            mesh_asset_bytes_by_virtual_file_name=(
                mesh_asset_bytes_by_virtual_file_name
            ),
        )

        ElementTree.SubElement(
            mujoco_body_element,
            "geom",
            {
                "name": (
                    f"visual_geometry_"
                    f"{body_index:04d}"
                ),
                "type": "mesh",
                "mesh": visual_mesh_asset_name,
                "contype": "0",
                "conaffinity": "0",
                "group": "2",
                "mass": "0",
            },
        )

    if rigid_body.collision_mesh is not None:
        collision_mesh_suffix = Path(
            rigid_body.collision_mesh
        ).suffix.lower()

        collision_mesh_asset_name = (
            f"labclone_collision_mesh_"
            f"{body_index:04d}"
        )

        collision_mesh_virtual_file_name = (
            f"{collision_mesh_asset_name}"
            f"{collision_mesh_suffix}"
        )

        _load_mesh_asset(
            mesh_reference=(
                rigid_body.collision_mesh
            ),
            component_artifact_directory=(
                component_artifact_directory
            ),
            virtual_mesh_file_name=(
                collision_mesh_virtual_file_name
            ),
            mesh_asset_name=(
                collision_mesh_asset_name
            ),
            mujoco_asset_element=(
                mujoco_asset_element
            ),
            mesh_asset_bytes_by_virtual_file_name=(
                mesh_asset_bytes_by_virtual_file_name
            ),
        )

        ElementTree.SubElement(
            mujoco_body_element,
            "geom",
            {
                "name": (
                    f"collision_geometry_"
                    f"{body_index:04d}"
                ),
                "type": "mesh",
                "mesh": collision_mesh_asset_name,
                "contype": "1",
                "conaffinity": "1",
                "group": "3",
                "mass": "0",
                "rgba": "0 0 0 0",
            },
        )


def compile_component_to_mujoco(
    scientific_component: ScientificComponent,
    component_artifact_directory: str | Path,
    *,
    include_visual_geometry_in_mujoco: bool = True,
) -> CompiledMuJoCoComponent:
    """Compile a ScientificComponent into a MuJoCo model."""

    try:
        import mujoco
    except ImportError as import_error:
        raise MuJoCoCompilationError(
            "MuJoCo is not installed. Install "
            'the project with ".[sim]".'
        ) from import_error

    _validate_component_for_mujoco(
        scientific_component
    )

    component_artifact_directory = Path(
        component_artifact_directory
    )

    rigid_body_by_identifier = {
        rigid_body.id: rigid_body
        for rigid_body
        in scientific_component.bodies
    }

    incoming_joint_by_child_identifier = {
        component_joint.child: component_joint
        for component_joint
        in scientific_component.joints
    }

    child_joints_by_parent_identifier: dict[
        str,
        list[Joint],
    ] = {
        rigid_body.id: []
        for rigid_body
        in scientific_component.bodies
    }

    for component_joint in (
        scientific_component.joints
    ):
        child_joints_by_parent_identifier[
            component_joint.parent
        ].append(
            component_joint
        )

    mujoco_body_name_by_labclone_body_identifier = {
        rigid_body.id: (
            f"labclone_body_{body_index:04d}"
        )
        for body_index, rigid_body
        in enumerate(
            scientific_component.bodies
        )
    }

    mujoco_joint_name_by_labclone_joint_identifier = {
        component_joint.id: (
            f"labclone_joint_{joint_index:04d}"
        )
        for joint_index, component_joint
        in enumerate(
            scientific_component.joints
        )
    }

    body_index_by_labclone_body_identifier = {
        rigid_body.id: body_index
        for body_index, rigid_body
        in enumerate(
            scientific_component.bodies
        )
    }

    mujoco_root_element = (
        ElementTree.Element(
            "mujoco",
            {
                "model": "labclone_component",
            },
        )
    )

    ElementTree.SubElement(
        mujoco_root_element,
        "compiler",
        {
            "angle": "radian",
            "autolimits": "true",
            "fusestatic": "false",
        },
    )

    mujoco_asset_element = (
        ElementTree.SubElement(
            mujoco_root_element,
            "asset",
        )
    )

    mujoco_worldbody_element = (
        ElementTree.SubElement(
            mujoco_root_element,
            "worldbody",
        )
    )

    mesh_asset_bytes_by_virtual_file_name: dict[
        str,
        bytes,
    ] = {}

    def append_rigid_body_recursively(
        labclone_body_identifier: str,
        mujoco_parent_element,
        parent_labclone_body_identifier: (
            str | None
        ),
    ) -> None:
        rigid_body = (
            rigid_body_by_identifier[
                labclone_body_identifier
            ]
        )

        parent_rigid_body = (
            rigid_body_by_identifier[
                parent_labclone_body_identifier
            ]
            if parent_labclone_body_identifier
            is not None
            else None
        )

        body_to_parent_transform = (
            _calculate_body_to_parent_transform(
                rigid_body,
                parent_rigid_body,
            )
        )

        mujoco_body_element = (
            ElementTree.SubElement(
                mujoco_parent_element,
                "body",
                {
                    "name": (
                        mujoco_body_name_by_labclone_body_identifier[
                            labclone_body_identifier
                        ]
                    ),
                    "pos": (
                        _format_numeric_sequence(
                            body_to_parent_transform
                            .translation
                        )
                    ),
                    "quat": (
                        _format_numeric_sequence(
                            body_to_parent_transform
                            .quaternion
                        )
                    ),
                },
            )
        )

        _append_inertial_properties(
            mujoco_body_element,
            rigid_body,
        )

        incoming_component_joint = (
            incoming_joint_by_child_identifier
            .get(
                labclone_body_identifier
            )
        )

        if (
            incoming_component_joint is not None
            and incoming_component_joint.joint_type
            == "prismatic"
        ):
            component_to_child_body_transform = (
                rigid_body
                .local_transform
                .inverse()
            )

            joint_axis_child_body_frame = (
                component_to_child_body_transform
                .rotate(
                    np.asarray(
                        incoming_component_joint
                        .axis,
                        dtype=float,
                    )
                )
            )

            mujoco_joint_attributes = {
                "name": (
                    mujoco_joint_name_by_labclone_joint_identifier[
                        incoming_component_joint.id
                    ]
                ),
                "type": "slide",
                "axis": (
                    _format_numeric_sequence(
                        joint_axis_child_body_frame
                    )
                ),
            }

            if (
                incoming_component_joint
                .lower_limit
                is not None
            ):
                mujoco_joint_attributes[
                    "limited"
                ] = "true"

                mujoco_joint_attributes[
                    "range"
                ] = _format_numeric_sequence(
                    (
                        incoming_component_joint
                        .lower_limit,
                        incoming_component_joint
                        .upper_limit,
                    )
                )

            else:
                mujoco_joint_attributes[
                    "limited"
                ] = "false"

            ElementTree.SubElement(
                mujoco_body_element,
                "joint",
                mujoco_joint_attributes,
            )

        _append_body_mesh_geometry(
            rigid_body=rigid_body,
            body_index=(
                body_index_by_labclone_body_identifier[
                    labclone_body_identifier
                ]
            ),

            include_visual_geometry_in_mujoco=(
                include_visual_geometry_in_mujoco
            ),
            
            mujoco_body_element=(
                mujoco_body_element
            ),
            mujoco_asset_element=(
                mujoco_asset_element
            ),
            component_artifact_directory=(
                component_artifact_directory
            ),
            mesh_asset_bytes_by_virtual_file_name=(
                mesh_asset_bytes_by_virtual_file_name
            ),
        )

        for child_component_joint in (
            child_joints_by_parent_identifier[
                labclone_body_identifier
            ]
        ):
            append_rigid_body_recursively(
                child_component_joint.child,
                mujoco_body_element,
                labclone_body_identifier,
            )

    root_body_identifiers = [
        rigid_body.id
        for rigid_body
        in scientific_component.bodies
        if rigid_body.id
        not in (
            incoming_joint_by_child_identifier
        )
    ]

    for root_body_identifier in (
        root_body_identifiers
    ):
        append_rigid_body_recursively(
            root_body_identifier,
            mujoco_worldbody_element,
            None,
        )

    ElementTree.indent(
        mujoco_root_element,
        space="  ",
    )

    mujoco_xml_string = (
        ElementTree.tostring(
            mujoco_root_element,
            encoding="unicode",
        )
    )

    try:
        mujoco_model = (
            mujoco.MjModel.from_xml_string(
                mujoco_xml_string,
                assets=(
                    mesh_asset_bytes_by_virtual_file_name
                ),
            )
        )

    except Exception as compilation_error:
        raise MuJoCoCompilationError(
            "MuJoCo rejected the compiled "
            "ScientificComponent"
        ) from compilation_error

    mujoco_body_identifier_by_labclone_body_identifier = {}

    for (
        labclone_body_identifier,
        mujoco_body_name,
    ) in (
        mujoco_body_name_by_labclone_body_identifier
        .items()
    ):
        mujoco_body_identifier = (
            mujoco.mj_name2id(
                mujoco_model,
                mujoco.mjtObj.mjOBJ_BODY,
                mujoco_body_name,
            )
        )

        if mujoco_body_identifier < 0:
            raise MuJoCoCompilationError(
                "Compiled MuJoCo body could "
                "not be recovered by name"
            )

        mujoco_body_identifier_by_labclone_body_identifier[
            labclone_body_identifier
        ] = mujoco_body_identifier

    mujoco_joint_identifier_by_labclone_joint_identifier = {}

    for (
        labclone_joint_identifier,
        mujoco_joint_name,
    ) in (
        mujoco_joint_name_by_labclone_joint_identifier
        .items()
    ):
        component_joint = next(
            component_joint
            for component_joint
            in scientific_component.joints
            if component_joint.id
            == labclone_joint_identifier
        )

        if component_joint.joint_type == "fixed":
            continue

        mujoco_joint_identifier = (
            mujoco.mj_name2id(
                mujoco_model,
                mujoco.mjtObj.mjOBJ_JOINT,
                mujoco_joint_name,
            )
        )

        if mujoco_joint_identifier < 0:
            raise MuJoCoCompilationError(
                "Compiled MuJoCo joint could "
                "not be recovered by name"
            )

        mujoco_joint_identifier_by_labclone_joint_identifier[
            labclone_joint_identifier
        ] = mujoco_joint_identifier

    return CompiledMuJoCoComponent(
        scientific_component_identifier=(
            scientific_component.id
        ),
        mujoco_model=mujoco_model,
        mujoco_xml_string=(
            mujoco_xml_string
        ),
        mujoco_body_name_by_labclone_body_identifier=(
            mujoco_body_name_by_labclone_body_identifier
        ),
        mujoco_joint_name_by_labclone_joint_identifier=(
            mujoco_joint_name_by_labclone_joint_identifier
        ),
        mujoco_body_identifier_by_labclone_body_identifier=(
            mujoco_body_identifier_by_labclone_body_identifier
        ),
        mujoco_joint_identifier_by_labclone_joint_identifier=(
            mujoco_joint_identifier_by_labclone_joint_identifier
        ),
        mesh_asset_bytes_by_virtual_file_name=(
            mesh_asset_bytes_by_virtual_file_name
        ),
    )