# Генерація випадкових графів — Лада, Issue #4
import random
import networkx as nx

from converters import nx_to_graph, save_graph_to_csv, load_graph_from_csv


def generate_random_graph(vertices=6, edges=10, seed=42):
    """Generates a small random directed graph with NetworkX and random weights from 1 to 10.
    There is always a path from vertex 0 to the last vertex."""
    random.seed(seed)
    nx_graph = nx.gnm_random_graph(vertices, edges, seed=seed, directed=True)
    for vertex in range(vertices - 1):
        nx_graph.add_edge(vertex, vertex + 1)
    for start, end in nx_graph.edges:
        nx_graph[start][end]['weight'] = round(random.uniform(1, 10), 1)
    return nx_to_graph(nx_graph)


if __name__ == '__main__':
    random_graph = generate_random_graph()
    save_graph_to_csv(random_graph, 'random_graph.csv')
    print(load_graph_from_csv('random_graph.csv') == random_graph)
