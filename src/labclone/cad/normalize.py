"""Convert CadQuery's millimeter geometry to LabClone SI units."""

import numpy as np

from labclone.core.transforms import Transform


METERS_PER_MILLIMETER = 1e-3


def location_to_transform(
    cad_location,
) -> Transform:

    cad_transformation = (
        cad_location.wrapped.Transformation()
    )

    cad_translation = (
        cad_transformation.TranslationPart()
    )

    cad_quaternion = (
        cad_transformation.GetRotation()
    )

    return Transform(
        translation=tuple(
            coordinate * METERS_PER_MILLIMETER
            for coordinate in (
                cad_translation.X(),
                cad_translation.Y(),
                cad_translation.Z(),
            )
        ),
        quaternion=(
            cad_quaternion.W(),
            cad_quaternion.X(),
            cad_quaternion.Y(),
            cad_quaternion.Z(),
        ),
    )


def millimeters_to_meters(
    coordinates_mm,
) -> np.ndarray:

    return (
        np.asarray(
            coordinates_mm,
            dtype=float,
        )
        * METERS_PER_MILLIMETER
    )