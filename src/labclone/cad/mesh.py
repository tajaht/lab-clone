"""Read and write LabClone's triangulated OBJ mesh subset."""

from pathlib import Path

import numpy as np


def write_obj(
    mesh_file_path: str | Path,
    vertices,
    faces,
) -> None:

    with Path(mesh_file_path).open(
        "w",
        encoding="utf-8",
    ) as mesh_file:

        for vertex in vertices:

            coordinates = " ".join(
                format(float(value), ".12g")
                for value in vertex
            )

            mesh_file.write(
                f"v {coordinates}\n"
            )

        for (
            first_index,
            second_index,
            third_index,
        ) in faces:

            mesh_file.write(
                f"f {first_index + 1} "
                f"{second_index + 1} "
                f"{third_index + 1}\n"
            )


def read_obj(
    mesh_file_path: str | Path,
) -> tuple[np.ndarray, np.ndarray]:

    vertices = []
    faces = []

    for line in Path(mesh_file_path).read_text(
        encoding="utf-8"
    ).splitlines():

        tokens = line.split()

        if not tokens:
            continue

        if tokens[0] == "v":

            vertices.append([
                float(value)
                for value in tokens[1:4]
            ])

        elif tokens[0] == "f":

            faces.append([
                int(value) - 1
                for value in tokens[1:4]
            ])

    return (
        np.asarray(vertices, dtype=float),
        np.asarray(faces, dtype=int),
    )