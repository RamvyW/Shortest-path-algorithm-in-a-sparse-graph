"""Works with graphs: adjacency list, loading from CSV and random generation."""

import random
import networkx as nx


def add_edge(graph, start, end, weight):
    """Adds a directed edge start -> end with the given weight to the graph."""
    if weight < 0:
        raise ValueError('Weight must be non-negative')
    if start not in graph:
        graph[start] = []
    if end not in graph:
        graph[end] = []
    graph[start].append((end, weight))


def load_graph_from_csv(file_path):
    """Reads a CSV file with columns source, target, weight
    and returns a graph as a dictionary: vertex -> list of (neighbour, weight)."""
    graph = {}
    with open(file_path, 'r', encoding='utf-8') as f:
        next(f)
        for line in f:
            line = line.strip()
            if line:
                start, end, weight = line.split(',')
                add_edge(graph, int(start), int(end), float(weight))
    return graph


def generate_random_graph(vertices=6, edges=10, seed=42):
    """Generates a small random directed graph with NetworkX
    and gives every edge a random weight from 1 to 10."""
    random.seed(seed)
    nx_graph = nx.gnm_random_graph(vertices, edges, seed=seed, directed=True)
    graph = {vertex: [] for vertex in nx_graph.nodes}
    for start, end in nx_graph.edges:
        add_edge(graph, start, end, round(random.uniform(1, 10), 1))
    return graph


def save_graph_to_csv(graph, file_path):
    """Writes the graph into a CSV file in the same format that load_graph_from_csv reads."""
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('source,target,weight\n')
        for start, neighbours in graph.items():
            for end, weight in neighbours:
                f.write(f'{start},{end},{weight}\n')


if __name__ == '__main__':
    random_graph = generate_random_graph()
    save_graph_to_csv(random_graph, 'random_graph.csv')
    print(load_graph_from_csv('random_graph.csv') == random_graph)