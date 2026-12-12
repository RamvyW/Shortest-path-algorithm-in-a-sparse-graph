from algorithms.dijkstra import dijkstra
from algorithms.path import get_path


def test_simple_graph():
    graph = {0: [(1, 4), (2, 1)], 1: [], 2: [(1, 2)]}

    dist, previous = dijkstra(graph, 0)

    assert dist[1] == 3
    assert get_path(previous, 0, 1) == [(0, 2), (2, 1)]


def test_unreachable_vertex():
    graph = {0: [(1, 2)], 1: [], 2: []}

    dist, previous = dijkstra(graph, 0)

    assert dist[2] == float("inf")
    assert get_path(previous, 0, 2) is None


def test_zero_weight():
    graph = {0: [(1, 0)], 1: []}

    dist, previous = dijkstra(graph, 0)

    assert dist[1] == 0
    assert get_path(previous, 0, 1) == [(0, 1)]


def test_equal_weights():
    graph = {
        0: [(1, 1), (2, 1)],
        1: [(3, 1)],
        2: [(3, 1)],
        3: [],
    }

    dist, previous = dijkstra(graph, 0)

    assert dist[3] == 2
    assert get_path(previous, 0, 3) in (
        [(0, 1), (1, 3)],
        [(0, 2), (2, 3)],
    )


def test_single_vertex():
    graph = {0: []}

    dist, previous = dijkstra(graph, 0)

    assert dist == {0: 0}
    assert get_path(previous, 0, 0) == []


def test_thousand_vertices():
    graph = {}
    for vertex in range(999):
        graph[vertex] = [(vertex + 1, 1)]
    graph[999] = []

    dist, previous = dijkstra(graph, 0)

    assert len(dist) == 1000
    assert dist[999] == 999
    assert get_path(previous, 0, 999) == [
        (vertex, vertex + 1) for vertex in range(999)
    ]
