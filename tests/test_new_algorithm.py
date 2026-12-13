from algorithms.dijkstra import dijkstra
from algorithms.new_algorithm import new_algorithm
from algorithms.path import get_path
from generator import generate_random_graph


def test_simple_graph():
    graph = {0: [(1, 4), (2, 1)], 1: [], 2: [(1, 2)]}
    dist, parent = new_algorithm(graph, 0)
    assert dist[1] == 3
    assert get_path(parent, 0, 1) == [(0, 2), (2, 1)]


def test_unreachable_vertex():
    graph = {0: [(1, 2)], 1: [], 2: []}
    dist, parent = new_algorithm(graph, 0)
    assert dist[2] == float("inf")


def test_same_as_dijkstra_big():
    for seed in range(5):
        graph = generate_random_graph(1000, 5000, seed)
        assert new_algorithm(graph, 0)[0] == dijkstra(graph, 0)[0]
