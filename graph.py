# Подання графа (список суміжності) — Лада, Issue #4
def add_edge(graph, start, end, weight):
    """Adds a directed edge start -> end with the given weight to the graph."""
    if weight < 0:
        raise ValueError('Weight must be non-negative')
    if start not in graph:
        graph[start] = []
    if end not in graph:
        graph[end] = []
    graph[start].append((end, weight))