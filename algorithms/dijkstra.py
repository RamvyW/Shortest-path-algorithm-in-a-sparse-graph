import heapq


def dijkstra(
    graph: dict[int, list[tuple[int, int | float]]],
    start: int,
) -> tuple[dict[int, int | float], dict[int, int]]:
    """Return shortest distances and predecessors from start.

    Args:
        graph: An adjacency dictionary with integer vertex IDs as keys.
            Each value is a list of (neighbor, weight) pairs.
            Every vertex must be a key. Use [] for vertices with no
            outgoing edges. Weights must be non-negative ints or floats.
        start: The integer ID of the starting vertex.

    Returns:
        A tuple (dist, previous). dist maps each vertex to its shortest
        distance from start, or infinity if it is unreachable.
        previous maps each reachable vertex other than start to its
        predecessor on a shortest path.

    Raises:
        ValueError: If start is missing from graph.

    >>> graph = {0: [(1, 0.0)], 1: [], 2: []}
    >>> dist, previous = dijkstra(graph, 0)
    >>> dist[1]
    0.0
    >>> previous[1]
    0
    >>> dist[2] == float('inf')
    True
    >>> 2 in previous
    False
    """
    previous = {}
    dist = {}
    for vertex in graph:
        dist[vertex] = float('inf')

    if start not in dist:
        raise ValueError(f'Start vertex {start} is not in the graph')

    dist[start] = 0
    heap = [(0, start)]

    while heap:
        distance, vertex = heapq.heappop(heap)

        if distance > dist[vertex]:
            continue

        for neighbor, weight in graph[vertex]:
            new_distance = distance + weight

            if new_distance < dist[neighbor]:
                dist[neighbor] = new_distance
                previous[neighbor] = vertex
                heapq.heappush(heap, (new_distance, neighbor))

    return dist, previous


if __name__ == "__main__":
    import doctest
    print(doctest.testmod())
