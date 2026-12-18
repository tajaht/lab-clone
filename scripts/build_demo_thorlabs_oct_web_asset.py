"""Build a browser-ready OBJ from the imported Thorlabs OCTG9 scanner meshes."""

from __future__ import annotations

from pathlib import Path


SOURCE_MESH_DIRECTORY = Path(
    "../lab-clone/workspace/components/"
    "cmp_thorlabs_octg9_scanner_001/meshes"
)

OUTPUT_OBJ_PATH = Path(
    "web/public/demo/thorlabs-oct/"
    "octg9-scanner-cad-derived.obj"
)


def main() -> None:
    source_mesh_paths = sorted(
        SOURCE_MESH_DIRECTORY.glob(
            "*.obj"
        )
    )

    if not source_mesh_paths:
        raise RuntimeError(
            "No OCT scanner OBJ meshes were found."
        )

    OUTPUT_OBJ_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_lines: list[str] = [
        "# LabClone browser asset",
        "# Thorlabs OCTG9 scanner",
        "# Generated from imported CAD meshes",
        "",
    ]

    total_vertex_count = 0
    total_face_count = 0
    vertex_index_offset = 0

    for source_mesh_path in source_mesh_paths:
        mesh_vertices: list[str] = []
        mesh_faces: list[list[int]] = []

        for source_line in (
            source_mesh_path
            .read_text(
                encoding="utf-8",
                errors="ignore",
            )
            .splitlines()
        ):
            stripped_line = (
                source_line.strip()
            )

            if stripped_line.startswith(
                "v "
            ):
                mesh_vertices.append(
                    stripped_line
                )

            elif stripped_line.startswith(
                "f "
            ):
                face_vertex_indices: list[int] = []

                for face_token in (
                    stripped_line
                    .split()[1:]
                ):
                    vertex_index_text = (
                        face_token
                        .split("/")[0]
                    )

                    face_vertex_indices.append(
                        int(
                            vertex_index_text
                        )
                    )

                mesh_faces.append(
                    face_vertex_indices
                )

        output_lines.append(
            f"o {source_mesh_path.stem}"
        )

        output_lines.extend(
            mesh_vertices
        )

        for face_vertex_indices in (
            mesh_faces
        ):
            shifted_vertex_indices = [
                vertex_index_offset
                + vertex_index
                for vertex_index
                in face_vertex_indices
            ]

            output_lines.append(
                "f "
                + " ".join(
                    str(
                        shifted_vertex_index
                    )
                    for shifted_vertex_index
                    in shifted_vertex_indices
                )
            )

        output_lines.append("")

        vertex_index_offset += len(
            mesh_vertices
        )

        total_vertex_count += len(
            mesh_vertices
        )

        total_face_count += len(
            mesh_faces
        )

    OUTPUT_OBJ_PATH.write_text(
        "\n".join(
            output_lines
        ),
        encoding="utf-8",
    )

    print(
        "OCT source meshes:",
        len(
            source_mesh_paths
        ),
    )

    print(
        "Vertices:",
        total_vertex_count,
    )

    print(
        "Faces:",
        total_face_count,
    )

    print(
        "Output:",
        OUTPUT_OBJ_PATH,
    )

    print(
        "Output size:",
        OUTPUT_OBJ_PATH.stat().st_size,
        "bytes",
    )


if __name__ == "__main__":
    main()