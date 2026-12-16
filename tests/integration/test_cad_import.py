import numpy as np
import pytest

from labclone.cad.assembly import CADManifest

from labclone.cad.importer import (
    CADImportError,
    import_cad,
)

from labclone.cad.mesh import read_obj

from labclone.cad.pointcloud import (
    sample_surface,
)


cq = pytest.importorskip("cadquery")


def test_single_solid_import(tmp_path):

    step_file_path = (
        tmp_path / "box.step"
    )

    cq.Workplane().box(
        10, 20, 30
    ).export(
        str(step_file_path)
    )

    output_directory = (
        tmp_path / "output"
    )

    manifest = import_cad(
        step_file_path,
        output_directory,
        component_id="cmp_box",
    )

    assert len(manifest.parts) == 1

    part = manifest.parts[0]

    assert manifest.units == "m"

    assert np.allclose(
        np.array(part.bounds_max)
        - part.bounds_min,

        [0.01, 0.02, 0.03],
    )

    assert CADManifest.load(
        output_directory / "cad_manifest.json"
    ) == manifest

    vertices, faces = read_obj(
        output_directory / part.visual_mesh
    )

    assert vertices.shape[1] == 3
    assert faces.shape[1] == 3


def test_nested_assembly_transforms(tmp_path):

    root_assembly = cq.Assembly(
        name="root"
    )

    root_assembly.add(
        cq.Workplane().box(10, 20, 30),
        name="base",
    )

    nested_assembly = cq.Assembly(
        name="nested"
    )

    nested_assembly.add(
        cq.Workplane().box(5, 6, 7),

        name="carriage",

        loc=cq.Location(
            cq.Vector(0, 20, 0)
        ),
    )

    root_assembly.add(
        nested_assembly,

        name="nested",

        loc=cq.Location(
            cq.Vector(100, 0, 0),
            cq.Vector(0, 0, 1),
            90,
        ),
    )

    step_file_path = (
        tmp_path / "assembly.step"
    )

    root_assembly.export(
        str(step_file_path)
    )

    manifest = import_cad(
        step_file_path,
        tmp_path / "output",
        component_id="cmp_stage",
    )

    assert len(manifest.parts) == 2

    base_part, carriage_part = sorted(
        manifest.parts,

        key=lambda part: (
            part.bounds_max[2]
            - part.bounds_min[2]
        ),

        reverse=True,
    )

    assert np.allclose(
        base_part.normalized_transform.translation,
        (0, 0, 0),
        atol=1e-8,
    )

    assert np.allclose(
        carriage_part.normalized_transform.translation,
        (0.08, 0, 0),
        atol=1e-8,
    )

    assert np.allclose(
        carriage_part.normalized_transform.rotate(
            [1, 0, 0]
        ),
        (0, 1, 0),
        atol=1e-8,
    )


def test_deterministic_surface_sampling(tmp_path):

    step_file_path = (
        tmp_path / "box.step"
    )

    cq.Workplane().box(
        10, 20, 30
    ).export(
        str(step_file_path)
    )

    output_directory = (
        tmp_path / "output"
    )

    manifest = import_cad(
        step_file_path,
        output_directory,
        component_id="cmp_box",
    )

    part = manifest.parts[0]

    mesh_file_path = (
        output_directory / part.visual_mesh
    )

    surface_points = sample_surface(
        mesh_file_path,
        2048,
        seed=42,
    )

    assert surface_points.shape == (
        2048, 3
    )

    assert np.array_equal(
        surface_points,

        sample_surface(
            mesh_file_path,
            2048,
            seed=42,
        ),
    )

    assert np.all(
        surface_points
        >= np.array(part.bounds_min) - 1e-9
    )

    assert np.all(
        surface_points
        <= np.array(part.bounds_max) + 1e-9
    )

    on_box_surface = (
        np.isclose(
            surface_points,
            part.bounds_min,
            atol=1e-9,
        )
        |
        np.isclose(
            surface_points,
            part.bounds_max,
            atol=1e-9,
        )
    )

    assert np.all(
        np.any(
            on_box_surface,
            axis=1,
        )
    )


def test_refuses_overwrite(tmp_path):

    step_file_path = (
        tmp_path / "box.step"
    )

    cq.Workplane().box(
        10, 20, 30
    ).export(
        str(step_file_path)
    )

    output_directory = (
        tmp_path / "output"
    )

    output_directory.mkdir()

    (
        output_directory / "existing.txt"
    ).write_text("preserve")

    with pytest.raises(
        CADImportError,
        match="empty output directory",
    ):

        import_cad(
            step_file_path,
            output_directory,
            component_id="cmp_box",
        )

    assert (
        output_directory / "existing.txt"
    ).read_text() == "preserve"