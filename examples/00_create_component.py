from labclone.core import (
    ScientificComponent,
    RigidBody,
    Joint,
    Transform,
)


def main() -> None:

    scientific_component = ScientificComponent(
        id="cmp_test_stage",
        component_type="linear_stage",
        bodies=[
            RigidBody(
                id="base"
            ),
            RigidBody(
                id="carriage",
                local_transform=Transform(
                    translation=(0, 0, 0.02)
                ),
            ),
        ],
        joints=[
            Joint(
                id="stage_x",
                parent="base",
                child="carriage",
                joint_type="prismatic",
                axis=(1.0, 0.0, 0.0),
                lower_limit=-0.05,
                upper_limit=0.05,
                source="manual",
            )
        ],
    )

    print(scientific_component.model_dump_json(indent=2))

    component_file_path = scientific_component.save(
        "workspace/components/cmp_test_stage/component.json"
    )

    restored_component = ScientificComponent.load(
        component_file_path
    )

    print(
        "Serialization successful:",
        restored_component == scientific_component,
    )


if __name__ == "__main__":
    main()