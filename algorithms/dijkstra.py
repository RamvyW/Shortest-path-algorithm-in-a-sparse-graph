import heapq


def dijkstra(
    graph: dict[int, list[tuple[int, int | float]]],
    start: int,
) -> dict[int, int | float]:
    """Return shortest distances from start in a graph with non-negative weights."""
    dist = {vertex: float("inf") for vertex in graph}

    for edges in graph.values():
        for neighbor, _ in edges:
            dist.setdefault(neighbor, float("inf"))

    if start not in dist:
        raise ValueError(f"Start vertex {start} is not in the graph")

    dist[start] = 0
    heap = [(0, start)]

    while heap:
        distance, vertex = heapq.heappop(heap)

        if distance > dist[vertex]:
            continue

        for neighbor, weight in graph.get(vertex, []):
            new_distance = distance + weight

            if new_distance < dist[neighbor]:
                dist[neighbor] = new_distance
                heapq.heappush(heap, (new_distance, neighbor))

    return dist
