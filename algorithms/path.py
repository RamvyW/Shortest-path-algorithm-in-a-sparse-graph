def get_path(
    previous: dict[int, int],
    source: int,
    target: int,
) -> list[tuple[int, int]] | None:
    """Return the path from source to target as a list of edges.

    Args:
        previous: A dictionary mapping each vertex to its predecessor.
        source: The integer ID of the starting vertex used by the algorithm.
        target: The integer ID of the destination vertex.

    Returns:
        A list of (from_vertex, to_vertex) pairs in order from source to target.
        Returns None if the target is unreachable, or [] if source equals target.
    """
    path = []
    current = target
    while current != source:
        if current not in previous:
            return None

        parent = previous[current]
        path.append((parent, current))
        current = parent

    path.reverse()
    return path

