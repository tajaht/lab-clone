from labclone.core.transforms import Transform


def snap_transform(
    world_a: Transform,
    frame_a: Transform,
    frame_b: Transform,
) -> Transform:

    """
    Compute the world transform of component B
    such that its interface coincides with
    the selected interface on component A.
    """

    return (
        world_a
        .compose(frame_a)
        .compose(frame_b.inverse())
    )