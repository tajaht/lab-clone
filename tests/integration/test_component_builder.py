from labclone.cad.assembly import (
    CADManifest,
    CADPart,
)

from labclone.cad.component_builder import (
    build_scientific_component,
)

from labclone.core import (
    Joint,
    ScientificComponent,
    Transform,
)


def test_build_component_from_manual_articulation(
    tmp_path,
):

    manifest = CADManifest(
        component_id="cmp_stage",

        source_file="stage.step",

        source_sha256="abc123",

        assembly_root="stage",

        parts=[
            CADPart(
                id="part_base",
                name="base",
                assembly_path=[
                    "stage",
                    "base",
                ],

                source_transform=Transform(),

                normalized_transform=Transform(),

                bounds_min=(
                    -0.05,
                    -0.025,
                    -0.005,
                ),

                bounds_max=(
                    0.05,
                    0.025,
                    0.005,
                ),

                visual_mesh=(
                    "meshes/"
                    "part_base.obj"
                ),
            ),

            CADPart(
                id="part_carriage",
                name="carriage",

                assembly_path=[
                    "stage",
                    "carriage",
                ],

                source_transform=Transform(
                    translation=(
                        0.0,
                        0.0,
                        0.015,
                    )
                ),

                normalized_transform=Transform(
                    translation=(
                        0.0,
                        0.0,
                        0.015,
                    )
                ),

                bounds_min=(
                    -0.015,
                    -0.015,
                    -0.010,
                ),

                bounds_max=(
                    0.015,
                    0.015,
                    0.010,
                ),

                visual_mesh=(
                    "meshes/"
                    "part_carriage.obj"
                ),
            ),
        ],
    )

    reviewed_joint = Joint(
        id="stage_x",

        parent="part_base",
        child="part_carriage",

        joint_type="prismatic",

        axis=(
            1.0,
            0.0,
            0.0,
        ),

        lower_limit=-0.05,
        upper_limit=0.05,

        source="manual",
    )

    component = (
        build_scientific_component(
            manifest,

            reviewed_joints=[
                reviewed_joint
            ],

            component_type=(
                "linear_stage"
            ),
        )
    )

    assert component.id == (
        "cmp_stage"
    )

    assert len(
        component.bodies
    ) == 2

    assert len(
        component.joints
    ) == 1

    assert component.joints[
        0
    ].source == "manual"

    assert (
        component.metadata[
            "joint_axis_coordinate_frame"
        ]
        == "component"
    )

    component_file_path = (
        tmp_path / "component.json"
    )

    component.save(
        component_file_path
    )

    reloaded_component = (
        ScientificComponent.load(
            component_file_path
        )
    )

    assert (
        reloaded_component
        == component
    )