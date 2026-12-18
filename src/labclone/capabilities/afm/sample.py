"""AFM sample-state representations and deterministic procedural samples."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


FloatArray = NDArray[np.float64]


@dataclass(slots=True)
class AFMSampleState:
    """Spatially resolved sample properties consumed by the AFM capability.

    All physical quantities use SI units.

    Spatial-map convention:
        axis 0 -> Y / scan row
        axis 1 -> X / scan column

    Therefore every spatial map has shape:

        [scan_height_pixels, scan_width_pixels]
    """

    x_coordinates_meters: FloatArray
    y_coordinates_meters: FloatArray

    true_surface_height_meters: FloatArray
    sample_elastic_modulus_pascals: FloatArray
    sample_adhesion_energy_joules_per_square_meter: FloatArray
    sample_poisson_ratio: FloatArray | None = None

    def __post_init__(self) -> None:
        """Normalize NumPy dtypes and validate the complete sample state."""

        self.x_coordinates_meters = np.asarray(
            self.x_coordinates_meters,
            dtype=np.float64,
        )
        self.y_coordinates_meters = np.asarray(
            self.y_coordinates_meters,
            dtype=np.float64,
        )

        self.true_surface_height_meters = np.asarray(
            self.true_surface_height_meters,
            dtype=np.float64,
        )
        self.sample_elastic_modulus_pascals = np.asarray(
            self.sample_elastic_modulus_pascals,
            dtype=np.float64,
        )
        self.sample_adhesion_energy_joules_per_square_meter = np.asarray(
            self.sample_adhesion_energy_joules_per_square_meter,
            dtype=np.float64,
        )

        if self.sample_poisson_ratio is not None:
            self.sample_poisson_ratio = np.asarray(
                self.sample_poisson_ratio,
                dtype=np.float64,
            )

        self._validate_coordinate_arrays()
        self._validate_spatial_map_shapes_and_finiteness()
        self._validate_physical_property_ranges()

    @property
    def pixel_shape(self) -> tuple[int, int]:
        """Return spatial-map shape as (height_pixels, width_pixels)."""

        return self.true_surface_height_meters.shape

    def _validate_coordinate_arrays(self) -> None:
        """Validate one-dimensional, finite, increasing coordinates."""

        if self.x_coordinates_meters.ndim != 1:
            raise ValueError(
                "x_coordinates_meters must be a one-dimensional array."
            )

        if self.y_coordinates_meters.ndim != 1:
            raise ValueError(
                "y_coordinates_meters must be a one-dimensional array."
            )

        if self.x_coordinates_meters.size < 2:
            raise ValueError(
                "x_coordinates_meters must contain at least two coordinates."
            )

        if self.y_coordinates_meters.size < 2:
            raise ValueError(
                "y_coordinates_meters must contain at least two coordinates."
            )

        if not np.all(np.isfinite(self.x_coordinates_meters)):
            raise ValueError(
                "x_coordinates_meters must contain only finite values."
            )

        if not np.all(np.isfinite(self.y_coordinates_meters)):
            raise ValueError(
                "y_coordinates_meters must contain only finite values."
            )

        if not np.all(np.diff(self.x_coordinates_meters) > 0.0):
            raise ValueError(
                "x_coordinates_meters must be strictly increasing."
            )

        if not np.all(np.diff(self.y_coordinates_meters) > 0.0):
            raise ValueError(
                "y_coordinates_meters must be strictly increasing."
            )

    def _validate_spatial_map_shapes_and_finiteness(self) -> None:
        """Validate common Y-by-X shape and finite map values."""

        expected_spatial_map_shape = (
            self.y_coordinates_meters.size,
            self.x_coordinates_meters.size,
        )

        spatial_maps_by_name: dict[str, FloatArray] = {
            "true_surface_height_meters": (
                self.true_surface_height_meters
            ),
            "sample_elastic_modulus_pascals": (
                self.sample_elastic_modulus_pascals
            ),
            "sample_adhesion_energy_joules_per_square_meter": (
                self.sample_adhesion_energy_joules_per_square_meter
            ),
        }

        if self.sample_poisson_ratio is not None:
            spatial_maps_by_name["sample_poisson_ratio"] = (
                self.sample_poisson_ratio
            )

        for (
            spatial_map_name,
            spatial_map_values,
        ) in spatial_maps_by_name.items():
            if spatial_map_values.shape != expected_spatial_map_shape:
                raise ValueError(
                    f"{spatial_map_name} must have shape "
                    f"{expected_spatial_map_shape}, but received "
                    f"{spatial_map_values.shape}."
                )

            if not np.all(np.isfinite(spatial_map_values)):
                raise ValueError(
                    f"{spatial_map_name} must contain only finite values."
                )

    def _validate_physical_property_ranges(self) -> None:
        """Validate physical ranges of sample material properties."""

        if np.any(self.sample_elastic_modulus_pascals <= 0.0):
            raise ValueError(
                "sample_elastic_modulus_pascals must contain only "
                "positive values."
            )

        if np.any(
            self.sample_adhesion_energy_joules_per_square_meter < 0.0
        ):
            raise ValueError(
                "sample_adhesion_energy_joules_per_square_meter cannot "
                "contain negative values."
            )

        if self.sample_poisson_ratio is not None:
            has_invalid_poisson_ratio = np.any(
                (self.sample_poisson_ratio <= -1.0)
                | (self.sample_poisson_ratio >= 0.5)
            )

            if has_invalid_poisson_ratio:
                raise ValueError(
                    "sample_poisson_ratio values must satisfy "
                    "-1 < poisson_ratio < 0.5."
                )


def create_uniform_afm_sample_state(
    *,
    scan_width_meters: float,
    scan_height_meters: float,
    scan_width_pixels: int,
    scan_height_pixels: int,
    sample_elastic_modulus_pascals: float,
    surface_height_meters: float = 0.0,
    sample_adhesion_energy_joules_per_square_meter: float = 0.0,
    sample_poisson_ratio: float | None = None,
) -> AFMSampleState:
    """Create a spatially uniform AFM sample with known ground truth."""

    _validate_scan_grid_configuration(
        scan_width_meters=scan_width_meters,
        scan_height_meters=scan_height_meters,
        scan_width_pixels=scan_width_pixels,
        scan_height_pixels=scan_height_pixels,
    )

    _validate_uniform_sample_material_properties(
        sample_elastic_modulus_pascals=(
            sample_elastic_modulus_pascals
        ),
        sample_adhesion_energy_joules_per_square_meter=(
            sample_adhesion_energy_joules_per_square_meter
        ),
        sample_poisson_ratio=sample_poisson_ratio,
    )

    _validate_finite_scalar(
        scalar_value=surface_height_meters,
        scalar_name="surface_height_meters",
    )

    x_coordinates_meters, y_coordinates_meters = (
        _create_scan_coordinate_arrays(
            scan_width_meters=scan_width_meters,
            scan_height_meters=scan_height_meters,
            scan_width_pixels=scan_width_pixels,
            scan_height_pixels=scan_height_pixels,
        )
    )

    spatial_map_shape = (
        scan_height_pixels,
        scan_width_pixels,
    )

    true_surface_height_meters = np.full(
        spatial_map_shape,
        surface_height_meters,
        dtype=np.float64,
    )

    sample_elastic_modulus_map_pascals = np.full(
        spatial_map_shape,
        sample_elastic_modulus_pascals,
        dtype=np.float64,
    )

    sample_adhesion_energy_map_joules_per_square_meter = np.full(
        spatial_map_shape,
        sample_adhesion_energy_joules_per_square_meter,
        dtype=np.float64,
    )

    sample_poisson_ratio_map: FloatArray | None = None

    if sample_poisson_ratio is not None:
        sample_poisson_ratio_map = np.full(
            spatial_map_shape,
            sample_poisson_ratio,
            dtype=np.float64,
        )

    return AFMSampleState(
        x_coordinates_meters=x_coordinates_meters,
        y_coordinates_meters=y_coordinates_meters,
        true_surface_height_meters=true_surface_height_meters,
        sample_elastic_modulus_pascals=(
            sample_elastic_modulus_map_pascals
        ),
        sample_adhesion_energy_joules_per_square_meter=(
            sample_adhesion_energy_map_joules_per_square_meter
        ),
        sample_poisson_ratio=sample_poisson_ratio_map,
    )

def create_polymer_blend_afm_sample_state(
    *,
    scan_width_meters: float,
    scan_height_meters: float,
    scan_width_pixels: int,
    scan_height_pixels: int,
    random_seed: int = 20261217,
    domain_count: int = 10,
    matrix_elastic_modulus_pascals: float = 1.97e9,
    domain_elastic_modulus_pascals: float = 101.2e6,
    minimum_domain_diameter_meters: float = 0.50e-6,
    maximum_domain_diameter_meters: float = 1.00e-6,
    minimum_domain_height_meters: float = 45.0e-9,
    maximum_domain_height_meters: float = 50.0e-9,
    background_rms_roughness_meters: float = 1.0e-9,
    roughness_correlation_length_meters: float = 120.0e-9,
    matrix_poisson_ratio: float = 0.34,
    domain_poisson_ratio: float = 0.35,
) -> AFMSampleState:
    """Create a deterministic literature-calibrated PS/LDPE benchmark.

    The synthetic morphology represents raised LDPE-rich domains embedded
    in a PS-rich matrix.

    Literature-calibrated nominal ranges:
        LDPE domain diameter:
            0.50 to 1.00 micrometers

        LDPE domain height:
            45 to 50 nanometers

        PS elastic modulus:
            1.97 GPa

        LDPE elastic modulus:
            101.2 MPa

    The generated sample is a synthetic benchmark rather than a
    reconstruction of any published AFM image.
    """

    _validate_scan_grid_configuration(
        scan_width_meters=scan_width_meters,
        scan_height_meters=scan_height_meters,
        scan_width_pixels=scan_width_pixels,
        scan_height_pixels=scan_height_pixels,
    )

    if domain_count < 1:
        raise ValueError(
            "domain_count must be at least 1."
        )

    if (
        minimum_domain_diameter_meters
        <= 0.0
    ):
        raise ValueError(
            "minimum_domain_diameter_meters "
            "must be greater than zero."
        )

    if (
        maximum_domain_diameter_meters
        < minimum_domain_diameter_meters
    ):
        raise ValueError(
            "maximum_domain_diameter_meters "
            "must be greater than or equal to "
            "minimum_domain_diameter_meters."
        )

    if (
        maximum_domain_diameter_meters
        >= min(
            scan_width_meters,
            scan_height_meters,
        )
    ):
        raise ValueError(
            "maximum_domain_diameter_meters "
            "must be smaller than the scan dimensions."
        )

    if minimum_domain_height_meters <= 0.0:
        raise ValueError(
            "minimum_domain_height_meters "
            "must be greater than zero."
        )

    if (
        maximum_domain_height_meters
        < minimum_domain_height_meters
    ):
        raise ValueError(
            "maximum_domain_height_meters "
            "must be greater than or equal to "
            "minimum_domain_height_meters."
        )

    if (
        matrix_elastic_modulus_pascals
        <= 0.0
        or domain_elastic_modulus_pascals
        <= 0.0
    ):
        raise ValueError(
            "Polymer elastic moduli must "
            "be greater than zero."
        )

    if background_rms_roughness_meters < 0.0:
        raise ValueError(
            "background_rms_roughness_meters "
            "cannot be negative."
        )

    if (
        roughness_correlation_length_meters
        <= 0.0
    ):
        raise ValueError(
            "roughness_correlation_length_meters "
            "must be greater than zero."
        )

    x_coordinates_meters = np.linspace(
        -scan_width_meters / 2.0,
        scan_width_meters / 2.0,
        scan_width_pixels,
        dtype=np.float64,
    )

    y_coordinates_meters = np.linspace(
        -scan_height_meters / 2.0,
        scan_height_meters / 2.0,
        scan_height_pixels,
        dtype=np.float64,
    )

    (
        x_coordinate_grid_meters,
        y_coordinate_grid_meters,
    ) = np.meshgrid(
        x_coordinates_meters,
        y_coordinates_meters,
    )

    random_number_generator = (
        np.random.default_rng(
            random_seed
        )
    )

    true_surface_height_meters = (
        _create_correlated_surface_roughness_meters(
            scan_width_meters=scan_width_meters,
            scan_height_meters=scan_height_meters,
            scan_width_pixels=scan_width_pixels,
            scan_height_pixels=scan_height_pixels,
            rms_roughness_meters=(
                background_rms_roughness_meters
            ),
            correlation_length_meters=(
                roughness_correlation_length_meters
            ),
            random_number_generator=(
                random_number_generator
            ),
        )
    )

    elastic_modulus_pascals = np.full(
        (
            scan_height_pixels,
            scan_width_pixels,
        ),
        matrix_elastic_modulus_pascals,
        dtype=np.float64,
    )

    sample_poisson_ratio = np.full(
        (
            scan_height_pixels,
            scan_width_pixels,
        ),
        matrix_poisson_ratio,
        dtype=np.float64,
    )

    adhesion_energy_joules_per_square_meter = (
        np.zeros(
            (
                scan_height_pixels,
                scan_width_pixels,
            ),
            dtype=np.float64,
        )
    )

    for domain_index in range(
        domain_count
    ):
        nominal_domain_diameter_meters = (
            random_number_generator.uniform(
                minimum_domain_diameter_meters,
                maximum_domain_diameter_meters,
            )
        )

        domain_semi_major_axis_meters = (
            nominal_domain_diameter_meters
            / 2.0
        )

        domain_aspect_ratio = (
            random_number_generator.uniform(
                0.80,
                1.0,
            )
        )

        domain_semi_minor_axis_meters = (
            domain_semi_major_axis_meters
            * domain_aspect_ratio
        )

        domain_rotation_radians = (
            random_number_generator.uniform(
                0.0,
                np.pi,
            )
        )

        domain_center_x_meters = (
            random_number_generator.uniform(
                (
                    -scan_width_meters
                    / 2.0
                    + domain_semi_major_axis_meters
                ),
                (
                    scan_width_meters
                    / 2.0
                    - domain_semi_major_axis_meters
                ),
            )
        )

        domain_center_y_meters = (
            random_number_generator.uniform(
                (
                    -scan_height_meters
                    / 2.0
                    + domain_semi_major_axis_meters
                ),
                (
                    scan_height_meters
                    / 2.0
                    - domain_semi_major_axis_meters
                ),
            )
        )

        domain_height_meters = (
            random_number_generator.uniform(
                minimum_domain_height_meters,
                maximum_domain_height_meters,
            )
        )

        x_offset_meters = (
            x_coordinate_grid_meters
            - domain_center_x_meters
        )

        y_offset_meters = (
            y_coordinate_grid_meters
            - domain_center_y_meters
        )

        cosine_rotation = np.cos(
            domain_rotation_radians
        )

        sine_rotation = np.sin(
            domain_rotation_radians
        )

        rotated_x_offset_meters = (
            cosine_rotation
            * x_offset_meters
            + sine_rotation
            * y_offset_meters
        )

        rotated_y_offset_meters = (
            -sine_rotation
            * x_offset_meters
            + cosine_rotation
            * y_offset_meters
        )

        normalized_domain_radius = np.sqrt(
            (
                rotated_x_offset_meters
                / domain_semi_major_axis_meters
            )
            ** 2
            + (
                rotated_y_offset_meters
                / domain_semi_minor_axis_meters
            )
            ** 2
        )

        is_inside_domain = (
            normalized_domain_radius
            <= 1.0
        )

        smooth_domain_height_fraction = (
            0.5
            * (
                1.0
                - np.tanh(
                    (
                        normalized_domain_radius
                        - 0.86
                    )
                    / 0.05
                )
            )
        )

        candidate_domain_surface_meters = (
            true_surface_height_meters
            + (
                domain_height_meters
                * smooth_domain_height_fraction
            )
        )

        true_surface_height_meters = (
            np.where(
                is_inside_domain,
                np.maximum(
                    true_surface_height_meters,
                    candidate_domain_surface_meters,
                ),
                true_surface_height_meters,
            )
        )

        elastic_modulus_pascals[
            is_inside_domain
        ] = (
            domain_elastic_modulus_pascals
        )

        sample_poisson_ratio[
            is_inside_domain
        ] = domain_poisson_ratio

    return AFMSampleState(
        x_coordinates_meters=(
            x_coordinates_meters
        ),
        y_coordinates_meters=(
            y_coordinates_meters
        ),
        true_surface_height_meters=(
            true_surface_height_meters
        ),
        sample_elastic_modulus_pascals=(
            elastic_modulus_pascals
        ),
        sample_adhesion_energy_joules_per_square_meter=(
            adhesion_energy_joules_per_square_meter
        ),
        sample_poisson_ratio=(
            sample_poisson_ratio
        ),
    )

def _create_correlated_surface_roughness_meters(
    *,
    scan_width_meters: float,
    scan_height_meters: float,
    scan_width_pixels: int,
    scan_height_pixels: int,
    rms_roughness_meters: float,
    correlation_length_meters: float,
    random_number_generator: np.random.Generator,
) -> FloatArray:
    """Generate deterministic spatially correlated surface roughness."""

    if rms_roughness_meters == 0.0:
        return np.zeros(
            (
                scan_height_pixels,
                scan_width_pixels,
            ),
            dtype=np.float64,
        )

    uncorrelated_surface_noise = (
        random_number_generator.normal(
            loc=0.0,
            scale=1.0,
            size=(
                scan_height_pixels,
                scan_width_pixels,
            ),
        )
    )

    x_pixel_spacing_meters = (
        scan_width_meters
        / (
            scan_width_pixels
            - 1
        )
    )

    y_pixel_spacing_meters = (
        scan_height_meters
        / (
            scan_height_pixels
            - 1
        )
    )

    x_spatial_frequencies = (
        np.fft.rfftfreq(
            scan_width_pixels,
            d=x_pixel_spacing_meters,
        )
    )

    y_spatial_frequencies = (
        np.fft.fftfreq(
            scan_height_pixels,
            d=y_pixel_spacing_meters,
        )
    )

    (
        x_spatial_frequency_grid,
        y_spatial_frequency_grid,
    ) = np.meshgrid(
        x_spatial_frequencies,
        y_spatial_frequencies,
    )

    spatial_frequency_squared = (
        x_spatial_frequency_grid
        ** 2
        + y_spatial_frequency_grid
        ** 2
    )

    gaussian_frequency_filter = np.exp(
        -2.0
        * np.pi
        ** 2
        * correlation_length_meters
        ** 2
        * spatial_frequency_squared
    )

    correlated_surface_roughness = (
        np.fft.irfft2(
            (
                np.fft.rfft2(
                    uncorrelated_surface_noise
                )
                * gaussian_frequency_filter
            ),
            s=(
                scan_height_pixels,
                scan_width_pixels,
            ),
        )
    )

    correlated_surface_roughness -= (
        np.mean(
            correlated_surface_roughness
        )
    )

    generated_rms_roughness_meters = (
        float(
            np.sqrt(
                np.mean(
                    correlated_surface_roughness
                    ** 2
                )
            )
        )
    )

    if generated_rms_roughness_meters == 0.0:
        raise RuntimeError(
            "Correlated roughness generation "
            "produced zero variance."
        )

    correlated_surface_roughness *= (
        rms_roughness_meters
        / generated_rms_roughness_meters
    )

    return np.asarray(
        correlated_surface_roughness,
        dtype=np.float64,
    )


def create_step_edge_afm_sample_state(
    *,
    scan_width_meters: float,
    scan_height_meters: float,
    scan_width_pixels: int,
    scan_height_pixels: int,
    sample_elastic_modulus_pascals: float,
    step_height_meters: float,
    step_x_position_meters: float = 0.0,
    base_surface_height_meters: float = 0.0,
    sample_adhesion_energy_joules_per_square_meter: float = 0.0,
    sample_poisson_ratio: float | None = None,
) -> AFMSampleState:
    """Create deterministic step-edge topography for AFM validation."""

    _validate_scan_grid_configuration(
        scan_width_meters=scan_width_meters,
        scan_height_meters=scan_height_meters,
        scan_width_pixels=scan_width_pixels,
        scan_height_pixels=scan_height_pixels,
    )

    _validate_uniform_sample_material_properties(
        sample_elastic_modulus_pascals=(
            sample_elastic_modulus_pascals
        ),
        sample_adhesion_energy_joules_per_square_meter=(
            sample_adhesion_energy_joules_per_square_meter
        ),
        sample_poisson_ratio=sample_poisson_ratio,
    )

    _validate_finite_scalar(
        scalar_value=step_height_meters,
        scalar_name="step_height_meters",
    )
    _validate_finite_scalar(
        scalar_value=step_x_position_meters,
        scalar_name="step_x_position_meters",
    )
    _validate_finite_scalar(
        scalar_value=base_surface_height_meters,
        scalar_name="base_surface_height_meters",
    )

    x_coordinates_meters, y_coordinates_meters = (
        _create_scan_coordinate_arrays(
            scan_width_meters=scan_width_meters,
            scan_height_meters=scan_height_meters,
            scan_width_pixels=scan_width_pixels,
            scan_height_pixels=scan_height_pixels,
        )
    )

    minimum_x_position_meters = float(
        x_coordinates_meters[0]
    )
    maximum_x_position_meters = float(
        x_coordinates_meters[-1]
    )

    if not (
        minimum_x_position_meters
        <= step_x_position_meters
        <= maximum_x_position_meters
    ):
        raise ValueError(
            "step_x_position_meters must lie within the scan's "
            "X-coordinate range."
        )

    spatial_map_shape = (
        scan_height_pixels,
        scan_width_pixels,
    )

    true_surface_height_meters = np.full(
        spatial_map_shape,
        base_surface_height_meters,
        dtype=np.float64,
    )

    is_coordinate_on_upper_step = (
        x_coordinates_meters >= step_x_position_meters
    )

    true_surface_height_meters[
        :, is_coordinate_on_upper_step
    ] = (
        base_surface_height_meters
        + step_height_meters
    )

    sample_elastic_modulus_map_pascals = np.full(
        spatial_map_shape,
        sample_elastic_modulus_pascals,
        dtype=np.float64,
    )

    sample_adhesion_energy_map_joules_per_square_meter = np.full(
        spatial_map_shape,
        sample_adhesion_energy_joules_per_square_meter,
        dtype=np.float64,
    )

    sample_poisson_ratio_map: FloatArray | None = None

    if sample_poisson_ratio is not None:
        sample_poisson_ratio_map = np.full(
            spatial_map_shape,
            sample_poisson_ratio,
            dtype=np.float64,
        )

    return AFMSampleState(
        x_coordinates_meters=x_coordinates_meters,
        y_coordinates_meters=y_coordinates_meters,
        true_surface_height_meters=true_surface_height_meters,
        sample_elastic_modulus_pascals=(
            sample_elastic_modulus_map_pascals
        ),
        sample_adhesion_energy_joules_per_square_meter=(
            sample_adhesion_energy_map_joules_per_square_meter
        ),
        sample_poisson_ratio=sample_poisson_ratio_map,
    )


def _create_scan_coordinate_arrays(
    *,
    scan_width_meters: float,
    scan_height_meters: float,
    scan_width_pixels: int,
    scan_height_pixels: int,
) -> tuple[FloatArray, FloatArray]:
    """Create X and Y acquisition coordinates centered on zero.

    The first and last coordinate lie on the requested scan boundaries.
    Therefore pixel spacing equals scan extent divided by pixel_count - 1.
    """

    x_coordinates_meters = np.linspace(
        -scan_width_meters / 2.0,
        scan_width_meters / 2.0,
        scan_width_pixels,
        dtype=np.float64,
    )

    y_coordinates_meters = np.linspace(
        -scan_height_meters / 2.0,
        scan_height_meters / 2.0,
        scan_height_pixels,
        dtype=np.float64,
    )

    return (
        x_coordinates_meters,
        y_coordinates_meters,
    )


def _validate_scan_grid_configuration(
    *,
    scan_width_meters: float,
    scan_height_meters: float,
    scan_width_pixels: int,
    scan_height_pixels: int,
) -> None:
    """Validate spatial extent and pixel dimensions for an AFM grid."""

    _validate_finite_scalar(
        scalar_value=scan_width_meters,
        scalar_name="scan_width_meters",
    )
    _validate_finite_scalar(
        scalar_value=scan_height_meters,
        scalar_name="scan_height_meters",
    )

    if scan_width_meters <= 0.0:
        raise ValueError(
            "scan_width_meters must be greater than zero."
        )

    if scan_height_meters <= 0.0:
        raise ValueError(
            "scan_height_meters must be greater than zero."
        )

    if scan_width_pixels < 2:
        raise ValueError(
            "scan_width_pixels must be at least 2."
        )

    if scan_height_pixels < 2:
        raise ValueError(
            "scan_height_pixels must be at least 2."
        )


def _validate_uniform_sample_material_properties(
    *,
    sample_elastic_modulus_pascals: float,
    sample_adhesion_energy_joules_per_square_meter: float,
    sample_poisson_ratio: float | None,
) -> None:
    """Validate uniform material properties before map construction."""

    _validate_finite_scalar(
        scalar_value=sample_elastic_modulus_pascals,
        scalar_name="sample_elastic_modulus_pascals",
    )
    _validate_finite_scalar(
        scalar_value=(
            sample_adhesion_energy_joules_per_square_meter
        ),
        scalar_name=(
            "sample_adhesion_energy_joules_per_square_meter"
        ),
    )

    if sample_elastic_modulus_pascals <= 0.0:
        raise ValueError(
            "sample_elastic_modulus_pascals must be greater than zero."
        )

    if sample_adhesion_energy_joules_per_square_meter < 0.0:
        raise ValueError(
            "sample_adhesion_energy_joules_per_square_meter cannot "
            "be negative."
        )

    if sample_poisson_ratio is not None:
        _validate_finite_scalar(
            scalar_value=sample_poisson_ratio,
            scalar_name="sample_poisson_ratio",
        )

        if not -1.0 < sample_poisson_ratio < 0.5:
            raise ValueError(
                "sample_poisson_ratio must satisfy "
                "-1 < poisson_ratio < 0.5."
            )


def _validate_finite_scalar(
    *,
    scalar_value: float,
    scalar_name: str,
) -> None:
    """Require a scalar scientific parameter to be finite."""

    if not np.isfinite(scalar_value):
        raise ValueError(
            f"{scalar_name} must be finite."
        )