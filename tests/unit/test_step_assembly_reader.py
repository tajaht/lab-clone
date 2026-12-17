import cadquery as cq

from labclone.cad.step_assembly_reader import (
    import_step_assembly_geometry_only,
)


def _assembly_node_location_by_name(
    cadquery_assembly: cq.Assembly,
):
    """Collect node-local transforms for comparison."""

    node_location_by_name = {}

    for (
        node_name,
        assembly_node,
    ) in cadquery_assembly.traverse():

        node_location_by_name[
            node_name
        ] = assembly_node.loc.toTuple()

    return node_location_by_name


def test_geometry_only_step_reader_preserves_names_and_transforms(
    tmp_path,
):
    source_step_file_path = (
        tmp_path
        / "nested_test_assembly.step"
    )

    inner_assembly = cq.Assembly(
        name="inner_stage"
    )

    inner_assembly.add(
        cq.Workplane("XY").box(
            4.0,
            4.0,
            2.0,
        ),
        name="moving_carriage",
        loc=cq.Location(
            cq.Vector(
                5.0,
                0.0,
                2.0,
            )
        ),
    )

    source_assembly = cq.Assembly(
        name="test_root"
    )

    source_assembly.add(
        cq.Workplane("XY").box(
            10.0,
            10.0,
            2.0,
        ),
        name="base",
    )

    source_assembly.add(
        inner_assembly,
        name="inner_stage",
        loc=cq.Location(
            cq.Vector(
                0.0,
                8.0,
                0.0,
            )
        ),
    )

    source_assembly.export(
        str(source_step_file_path),
        exportType="STEP",
    )

    standard_imported_assembly = (
        cq.Assembly.importStep(
            str(source_step_file_path)
        )
    )

    geometry_only_imported_assembly = (
        import_step_assembly_geometry_only(
            source_step_file_path
        )
    )

    standard_location_by_name = (
        _assembly_node_location_by_name(
            standard_imported_assembly
        )
    )

    geometry_only_location_by_name = (
        _assembly_node_location_by_name(
            geometry_only_imported_assembly
        )
    )

    assert (
        set(
            geometry_only_location_by_name
        )
        == set(
            standard_location_by_name
        )
    )

    for node_name in (
        standard_location_by_name
    ):
        assert (
            geometry_only_location_by_name[
                node_name
            ]
            == standard_location_by_name[
                node_name
            ]
        )