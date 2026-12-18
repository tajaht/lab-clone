"""Unit tests for AFM sample-state generation and validation."""

import numpy as np
import pytest

from labclone.capabilities.afm.sample import (
    AFMSampleState,
    create_step_edge_afm_sample_state,
    create_uniform_afm_sample_state,
    create_polymer_blend_afm_sample_state,
)


def test_uniform_afm_sample_has_expected_shape_and_properties() -> None:
    afm_sample_state = create_uniform_afm_sample_state(
        scan_width_meters=4.0e-6,
        scan_height_meters=2.0e-6,
        scan_width_pixels=6,
        scan_height_pixels=4,
        sample_elastic_modulus_pascals=2.0e9,
        surface_height_meters=25.0e-9,
        sample_adhesion_energy_joules_per_square_meter=0.05,
        sample_poisson_ratio=0.35,
    )

    assert afm_sample_state.pixel_shape == (4, 6)

    np.testing.assert_allclose(
        afm_sample_state.true_surface_height_meters,
        25.0e-9,
    )

    np.testing.assert_allclose(
        afm_sample_state.sample_elastic_modulus_pascals,
        2.0e9,
    )

    np.testing.assert_allclose(
        afm_sample_state.sample_adhesion_energy_joules_per_square_meter,
        0.05,
    )

    assert afm_sample_state.sample_poisson_ratio is not None

    np.testing.assert_allclose(
        afm_sample_state.sample_poisson_ratio,
        0.35,
    )


def test_uniform_afm_sample_coordinates_span_requested_scan_size() -> None:
    afm_sample_state = create_uniform_afm_sample_state(
        scan_width_meters=4.0e-6,
        scan_height_meters=2.0e-6,
        scan_width_pixels=5,
        scan_height_pixels=3,
        sample_elastic_modulus_pascals=1.0e9,
    )

    assert afm_sample_state.x_coordinates_meters[0] == pytest.approx(
        -2.0e-6
    )
    assert afm_sample_state.x_coordinates_meters[-1] == pytest.approx(
        2.0e-6
    )

    assert afm_sample_state.y_coordinates_meters[0] == pytest.approx(
        -1.0e-6
    )
    assert afm_sample_state.y_coordinates_meters[-1] == pytest.approx(
        1.0e-6
    )


def test_step_edge_afm_sample_contains_known_ground_truth_step() -> None:
    step_height_meters = 100.0e-9

    afm_sample_state = create_step_edge_afm_sample_state(
        scan_width_meters=4.0e-6,
        scan_height_meters=2.0e-6,
        scan_width_pixels=5,
        scan_height_pixels=3,
        sample_elastic_modulus_pascals=1.0e9,
        step_height_meters=step_height_meters,
        step_x_position_meters=0.0,
    )

    coordinates_below_step = (
        afm_sample_state.x_coordinates_meters < 0.0
    )

    coordinates_on_or_above_step = (
        afm_sample_state.x_coordinates_meters >= 0.0
    )

    np.testing.assert_allclose(
        afm_sample_state.true_surface_height_meters[
            :, coordinates_below_step
        ],
        0.0,
    )

    np.testing.assert_allclose(
        afm_sample_state.true_surface_height_meters[
            :, coordinates_on_or_above_step
        ],
        step_height_meters,
    )

def test_polymer_blend_sample_is_reproducible() -> None:
    first_sample_state = (
        create_polymer_blend_afm_sample_state(
            scan_width_meters=8.0e-6,
            scan_height_meters=4.0e-6,
            scan_width_pixels=81,
            scan_height_pixels=41,
            random_seed=42,
        )
    )

    second_sample_state = (
        create_polymer_blend_afm_sample_state(
            scan_width_meters=8.0e-6,
            scan_height_meters=4.0e-6,
            scan_width_pixels=81,
            scan_height_pixels=41,
            random_seed=42,
        )
    )

    np.testing.assert_allclose(
        first_sample_state
        .true_surface_height_meters,
        second_sample_state
        .true_surface_height_meters,
    )

    np.testing.assert_allclose(
        first_sample_state
        .sample_elastic_modulus_pascals,
        second_sample_state
        .sample_elastic_modulus_pascals,
    )


def test_polymer_blend_sample_contains_literature_calibrated_phases() -> None:
    afm_sample_state = (
        create_polymer_blend_afm_sample_state(
            scan_width_meters=8.0e-6,
            scan_height_meters=4.0e-6,
            scan_width_pixels=81,
            scan_height_pixels=41,
            random_seed=7,
        )
    )

    unique_elastic_moduli_pascals = (
        np.unique(
            afm_sample_state
            .sample_elastic_modulus_pascals
        )
    )

    np.testing.assert_allclose(
        unique_elastic_moduli_pascals,
        np.array(
            [
                101.2e6,
                1.97e9,
            ]
        ),
    )

    assert (
        np.max(
            afm_sample_state
            .true_surface_height_meters
        )
        > 40.0e-9
    )

    assert (
        np.min(
            afm_sample_state
            .true_surface_height_meters
        )
        < 0.0
    )


def test_polymer_blend_sample_changes_with_seed() -> None:
    first_sample_state = (
        create_polymer_blend_afm_sample_state(
            scan_width_meters=8.0e-6,
            scan_height_meters=4.0e-6,
            scan_width_pixels=81,
            scan_height_pixels=41,
            random_seed=1,
        )
    )

    second_sample_state = (
        create_polymer_blend_afm_sample_state(
            scan_width_meters=8.0e-6,
            scan_height_meters=4.0e-6,
            scan_width_pixels=81,
            scan_height_pixels=41,
            random_seed=2,
        )
    )

    assert not np.allclose(
        first_sample_state
        .true_surface_height_meters,
        second_sample_state
        .true_surface_height_meters,
        rtol=0.0,
        atol=1.0e-12,
    )

def test_afm_sample_rejects_nonpositive_elastic_modulus() -> None:
    with pytest.raises(
        ValueError,
        match="sample_elastic_modulus_pascals",
    ):
        create_uniform_afm_sample_state(
            scan_width_meters=1.0e-6,
            scan_height_meters=1.0e-6,
            scan_width_pixels=4,
            scan_height_pixels=4,
            sample_elastic_modulus_pascals=0.0,
        )


def test_afm_sample_rejects_mismatched_spatial_map_shape() -> None:
    with pytest.raises(
        ValueError,
        match="true_surface_height_meters",
    ):
        AFMSampleState(
            x_coordinates_meters=np.linspace(
                0.0,
                1.0e-6,
                4,
            ),
            y_coordinates_meters=np.linspace(
                0.0,
                1.0e-6,
                3,
            ),
            true_surface_height_meters=np.zeros(
                (4, 4),
            ),
            sample_elastic_modulus_pascals=np.full(
                (3, 4),
                1.0e9,
            ),
            sample_adhesion_energy_joules_per_square_meter=np.zeros(
                (3, 4),
            ),
        )


def test_afm_sample_rejects_invalid_poisson_ratio() -> None:
    with pytest.raises(
        ValueError,
        match="sample_poisson_ratio",
    ):
        create_uniform_afm_sample_state(
            scan_width_meters=1.0e-6,
            scan_height_meters=1.0e-6,
            scan_width_pixels=4,
            scan_height_pixels=4,
            sample_elastic_modulus_pascals=1.0e9,
            sample_poisson_ratio=0.5,
        )


def test_step_edge_afm_sample_rejects_nonfinite_step_height() -> None:
    with pytest.raises(
        ValueError,
        match="step_height_meters",
    ):
        create_step_edge_afm_sample_state(
            scan_width_meters=1.0e-6,
            scan_height_meters=1.0e-6,
            scan_width_pixels=4,
            scan_height_pixels=4,
            sample_elastic_modulus_pascals=1.0e9,
            step_height_meters=float("nan"),
        )


def test_step_edge_afm_sample_rejects_step_outside_scan() -> None:
    with pytest.raises(
        ValueError,
        match="step_x_position_meters",
    ):
        create_step_edge_afm_sample_state(
            scan_width_meters=1.0e-6,
            scan_height_meters=1.0e-6,
            scan_width_pixels=4,
            scan_height_pixels=4,
            sample_elastic_modulus_pascals=1.0e9,
            step_height_meters=50.0e-9,
            step_x_position_meters=2.0e-6,
        )