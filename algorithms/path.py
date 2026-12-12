def get_path(previous, source, target):
    """Return the path from source to target as a list of edges.

    Args:
        previous: A dictionary mapping each vertex to its predecessor.
        source: The integer ID of the starting vertex used by the algorithm.
        target: The integer ID of the destination vertex.

    Returns:
        A list of (from_vertex, to_vertex) pairs in order from source to target.
        Returns None if the target is unreachable, or [] if source equals target.

    >>> get_path({1: 0, 2: 1}, 0, 2)
    [(0, 1), (1, 2)]
    >>> get_path({1: 0}, 0, 2) is None
    True
    >>> get_path({}, 0, 0)
    []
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


if __name__ == "__main__":
    import doctest
    print(doctest.testmod())
