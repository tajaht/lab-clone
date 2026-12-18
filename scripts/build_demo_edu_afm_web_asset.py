from __future__ import annotations

import json
import math
from pathlib import Path


SOURCE_COMPONENT_DIRECTORY = Path(
    "C:/Users/tajah/dev/lab-clone/workspace/"
    "components/cmp_edu_afm_001"
)

SOURCE_COMPONENT_PATH = (
    SOURCE_COMPONENT_DIRECTORY
    / "component.json"
)

OUTPUT_DIRECTORY = Path(
    "web/public/demo/edu-afm"
)

OUTPUT_OBJ_PATH = (
    OUTPUT_DIRECTORY
    / "edu-afm-cad-derived.obj"
)

OUTPUT_METADATA_PATH = (
    OUTPUT_DIRECTORY
    / "assembly-metadata.json"
)


def rotate_vector_by_quaternion(
    vector: tuple[float, float, float],
    quaternion_wxyz: tuple[
        float,
        float,
        float,
        float,
    ],
) -> tuple[float, float, float]:
    vector_x, vector_y, vector_z = vector

    quaternion_w = quaternion_wxyz[0]
    quaternion_x = quaternion_wxyz[1]
    quaternion_y = quaternion_wxyz[2]
    quaternion_z = quaternion_wxyz[3]

    cross_x = (
        quaternion_y * vector_z
        - quaternion_z * vector_y
    )
    cross_y = (
        quaternion_z * vector_x
        - quaternion_x * vector_z
    )
    cross_z = (
        quaternion_x * vector_y
        - quaternion_y * vector_x
    )

    doubled_cross_x = 2.0 * cross_x
    doubled_cross_y = 2.0 * cross_y
    doubled_cross_z = 2.0 * cross_z

    second_cross_x = (
        quaternion_y
        * doubled_cross_z
        - quaternion_z
        * doubled_cross_y
    )
    second_cross_y = (
        quaternion_z
        * doubled_cross_x
        - quaternion_x
        * doubled_cross_z
    )
    second_cross_z = (
        quaternion_x
        * doubled_cross_y
        - quaternion_y
        * doubled_cross_x
    )

    return (
        vector_x
        + quaternion_w
        * doubled_cross_x
        + second_cross_x,
        vector_y
        + quaternion_w
        * doubled_cross_y
        + second_cross_y,
        vector_z
        + quaternion_w
        * doubled_cross_z
        + second_cross_z,
    )


def transform_vertex_to_component_frame(
    vertex_part_local: tuple[
        float,
        float,
        float,
    ],
    translation_meters: tuple[
        float,
        float,
        float,
    ],
    quaternion_wxyz: tuple[
        float,
        float,
        float,
        float,
    ],
) -> tuple[float, float, float]:
    rotated_vertex = (
        rotate_vector_by_quaternion(
            vector=vertex_part_local,
            quaternion_wxyz=quaternion_wxyz,
        )
    )

    return (
        rotated_vertex[0]
        + translation_meters[0],
        rotated_vertex[1]
        + translation_meters[1],
        rotated_vertex[2]
        + translation_meters[2],
    )


def parse_face_vertex_index(
    face_token: str,
    *,
    local_vertex_count: int,
) -> int:
    raw_vertex_index = int(
        face_token.split("/")[0]
    )

    if raw_vertex_index > 0:
        return raw_vertex_index

    return (
        local_vertex_count
        + raw_vertex_index
        + 1
    )


def main() -> None:
    component_payload = json.loads(
        SOURCE_COMPONENT_PATH.read_text(
            encoding="utf-8",
        )
    )

    component_bodies = (
        component_payload["bodies"]
    )

    OUTPUT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_lines: list[str] = [
        "# LabClone EDU-AFM browser asset",
        (
            "# Generated from cached CAD-derived "
            "collision geometry"
        ),
        (
            "# Source component: "
            f"{component_payload['id']}"
        ),
        "",
    ]

    global_vertex_offset = 0

    minimum_coordinates = [
        math.inf,
        math.inf,
        math.inf,
    ]

    maximum_coordinates = [
        -math.inf,
        -math.inf,
        -math.inf,
    ]

    processed_body_identifiers: list[
        str
    ] = []

    for component_body in component_bodies:
        collision_mesh_reference = (
            component_body.get(
                "collision_mesh"
            )
        )

        if not collision_mesh_reference:
            continue

        collision_mesh_path = (
            SOURCE_COMPONENT_DIRECTORY
            / collision_mesh_reference
        )

        if not collision_mesh_path.is_file():
            raise FileNotFoundError(
                "Collision mesh does not exist: "
                f"{collision_mesh_path}"
            )

        local_transform = (
            component_body[
                "local_transform"
            ]
        )

        translation_meters = tuple(
            float(value)
            for value in (
                local_transform[
                    "translation"
                ]
            )
        )

        quaternion_wxyz = tuple(
            float(value)
            for value in (
                local_transform[
                    "quaternion"
                ]
            )
        )

        local_vertices: list[
            tuple[
                float,
                float,
                float,
            ]
        ] = []

        local_faces: list[list[int]] = []

        for mesh_line in (
            collision_mesh_path
            .read_text(
                encoding="utf-8",
            )
            .splitlines()
        ):
            stripped_line = (
                mesh_line.strip()
            )

            if stripped_line.startswith(
                "v "
            ):
                coordinates = (
                    stripped_line
                    .split()[1:4]
                )

                local_vertices.append(
                    (
                        float(
                            coordinates[0]
                        ),
                        float(
                            coordinates[1]
                        ),
                        float(
                            coordinates[2]
                        ),
                    )
                )

            elif stripped_line.startswith(
                "f "
            ):
                face_tokens = (
                    stripped_line
                    .split()[1:]
                )

                local_faces.append(
                    [
                        parse_face_vertex_index(
                            face_token,
                            local_vertex_count=(
                                len(
                                    local_vertices
                                )
                            ),
                        )
                        for face_token
                        in face_tokens
                    ]
                )

        body_identifier = (
            component_body["id"]
        )

        output_lines.append(
            f"o {body_identifier}"
        )

        for local_vertex in (
            local_vertices
        ):
            transformed_vertex = (
                transform_vertex_to_component_frame(
                    vertex_part_local=(
                        local_vertex
                    ),
                    translation_meters=(
                        translation_meters
                    ),
                    quaternion_wxyz=(
                        quaternion_wxyz
                    ),
                )
            )

            for coordinate_index in range(
                3
            ):
                minimum_coordinates[
                    coordinate_index
                ] = min(
                    minimum_coordinates[
                        coordinate_index
                    ],
                    transformed_vertex[
                        coordinate_index
                    ],
                )

                maximum_coordinates[
                    coordinate_index
                ] = max(
                    maximum_coordinates[
                        coordinate_index
                    ],
                    transformed_vertex[
                        coordinate_index
                    ],
                )

            output_lines.append(
                "v "
                + " ".join(
                    f"{coordinate:.9f}"
                    for coordinate
                    in transformed_vertex
                )
            )

        for local_face in local_faces:
            global_face_indices = [
                global_vertex_offset
                + local_vertex_index
                for local_vertex_index
                in local_face
            ]

            output_lines.append(
                "f "
                + " ".join(
                    str(
                        global_vertex_index
                    )
                    for global_vertex_index
                    in global_face_indices
                )
            )

        output_lines.append("")

        global_vertex_offset += len(
            local_vertices
        )

        processed_body_identifiers.append(
            body_identifier
        )

    OUTPUT_OBJ_PATH.write_text(
        "\n".join(output_lines),
        encoding="utf-8",
    )

    assembly_dimensions_meters = [
        maximum_coordinates[index]
        - minimum_coordinates[index]
        for index in range(3)
    ]

    metadata_payload = {
        "component_id": (
            component_payload["id"]
        ),
        "source_file": (
            "EDU-AFM1_M-Step.step"
        ),
        "representation": (
            "cached_cad_derived_"
            "collision_geometry"
        ),
        "coordinate_frame": (
            "component"
        ),
        "units": "m",
        "body_count": len(
            processed_body_identifiers
        ),
        "body_ids": (
            processed_body_identifiers
        ),
        "bounds_min_meters": (
            minimum_coordinates
        ),
        "bounds_max_meters": (
            maximum_coordinates
        ),
        "dimensions_meters": (
            assembly_dimensions_meters
        ),
    }

    OUTPUT_METADATA_PATH.write_text(
        json.dumps(
            metadata_payload,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(
        "Generated browser OBJ:"
    )
    print(
        OUTPUT_OBJ_PATH.resolve()
    )

    print(
        "\nBodies:"
    )
    print(
        len(
            processed_body_identifiers
        )
    )

    print(
        "\nVertices:"
    )
    print(
        global_vertex_offset
    )

    print(
        "\nAssembly dimensions (m):"
    )
    print(
        assembly_dimensions_meters
    )

    print(
        "\nOBJ size (bytes):"
    )
    print(
        OUTPUT_OBJ_PATH
        .stat()
        .st_size
    )


if __name__ == "__main__":
    main()