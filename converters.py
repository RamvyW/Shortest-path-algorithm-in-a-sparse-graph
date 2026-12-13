# Конвертери CSV -> граф, NetworkX -> граф — Лада, Issue #4
from graph import add_edge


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


def save_graph_to_csv(graph, file_path):
    """Writes the graph into a CSV file in the same format that load_graph_from_csv reads."""
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write('source,target,weight\n')
        for start, neighbours in graph.items():
            for end, weight in neighbours:
                f.write(f'{start},{end},{weight}\n')


def nx_to_graph(nx_graph):
    """Converts a NetworkX directed graph into an adjacency list.
    The weight of an edge is taken from its 'weight' attribute (1.0 if there is none)."""
    graph = {vertex: [] for vertex in nx_graph.nodes}
    for start, end, data in nx_graph.edges(data=True):
        add_edge(graph, start, end, data.get('weight', 1.0))
    return graph