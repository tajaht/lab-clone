from pathlib import Path

import cadquery as cq


def main() -> None:

    fixture_file_path = Path(
        "workspace/cad_fixtures/test_stage.step"
    )

    fixture_file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if fixture_file_path.exists():

        raise FileExistsError(
            f"Fixture already exists: "
            f"{fixture_file_path}"
        )

    base_geometry = (
        cq.Workplane("XY")
        .box(100, 50, 10)
    )

    carriage_geometry = (
        cq.Workplane("XY")
        .box(30, 30, 20)
    )

    stage_assembly = cq.Assembly(
        name="test_stage"
    )

    stage_assembly.add(
        base_geometry,
        name="base",
    )

    stage_assembly.add(
        carriage_geometry,
        name="carriage",

        loc=cq.Location(
            cq.Vector(0, 0, 15)
        ),
    )

    stage_assembly.export(
        str(fixture_file_path)
    )

    print(
        f"Created STEP fixture: "
        f"{fixture_file_path}"
    )


if __name__ == "__main__":
    main()