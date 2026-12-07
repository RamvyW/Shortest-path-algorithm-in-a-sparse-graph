"""Bounded shortest-path routines from Duan et al. (arXiv:2504.17033)."""

import heapq
from itertools import count
from math import ceil, log2

INF = float("inf")


def new_algorithm(graph, start):
    """Return shortest distances from start in a directed adjacency mapping.

    Each adjacency entry contains (neighbor, weight) pairs with finite,
    nonnegative weights. Include unreachable vertices with distance infinity.
    """
    indices = {vertex: index for index, vertex in enumerate(graph)}
    indexed_graph = {}
    for vertex, edges in graph.items():
        indexed_edges = []
        for neighbor, weight in edges:
            if not 0 <= weight < INF:
                raise ValueError("Edge weights must be finite and nonnegative")
            neighbor_index = indices.setdefault(neighbor, len(indices))
            indexed_edges.append((neighbor_index, weight))
        indexed_graph[indices[vertex]] = indexed_edges
    source = indices[start]
    for index in indices.values():
        indexed_graph.setdefault(index, [])

    log_size = log2(len(indices))
    k = max(1, int(log_size ** (1 / 3)))
    t = max(1, int(log_size ** (2 / 3)))
    search = _Search(indexed_graph, source, k)
    search.bmssp(ceil(log_size / t), (INF, 0, 0), {source}, t)
    return {vertex: search.dist[index][0] for vertex, index in indices.items()}


def base_case(graph, dist, parent, B, S, k, *, relax=None):
    """Complete a batch below B, returning its exclusive bound and vertices.

    Update distance and predecessor estimates in place. Numeric labels may
    tie at the cutoff, in which case the entire tied group stays together.
    """
    if relax is None:
        def relax(vertex, neighbor, weight, bound):
            candidate = dist[vertex] + weight
            if candidate >= bound or candidate > dist.get(neighbor, INF):
                return False
            if candidate < dist.get(neighbor, INF):
                dist[neighbor] = candidate
                parent[neighbor] = vertex
            return True

    order = count()
    heap = [(dist[vertex], next(order), vertex) for vertex in S if dist[vertex] < B]
    heapq.heapify(heap)
    completed = set()
    last_distance = None
    while heap:
        distance, _, vertex = heapq.heappop(heap)
        if vertex in completed or distance != dist[vertex]:
            continue
        if len(completed) >= k and distance != last_distance:
            return distance, completed
        completed.add(vertex)
        last_distance = distance
        for neighbor, weight in graph.get(vertex, ()):
            if neighbor not in completed and relax(vertex, neighbor, weight, B):
                heapq.heappush(heap, (dist[neighbor], next(order), neighbor))
    return B, completed


class _Search:
    """Shared distance estimates and path ordering for all recursive calls."""

    def __init__(self, graph, source, k):
        self.graph = graph
        self.k = k
        self.dist = {vertex: (INF, 0, vertex) for vertex in graph}
        self.dist[source] = (0, 0, source)
        self.parent = {}

    def edge_label(self, vertex, neighbor, weight):
        distance, hops, _ = self.dist[vertex]
        return distance + weight, hops + 1, neighbor

    def relax(self, vertex, neighbor, weight, bound):
        candidate = self.edge_label(vertex, neighbor, weight)
        if candidate >= bound or candidate > self.dist[neighbor]:
            return False
        if candidate == self.dist[neighbor] and vertex > self.parent[neighbor]:
            return False
        self.dist[neighbor] = candidate
        self.parent[neighbor] = vertex
        return True

    def find_pivots(self, bound, seeds):
        """Return the pivot roots and the vertices visited by bounded relaxation."""
        visited = set(seeds)
        layer = visited.copy()
        for _ in range(self.k):
            next_layer = set()
            for vertex in layer:
                for neighbor, weight in self.graph[vertex]:
                    if self.relax(vertex, neighbor, weight, bound):
                        next_layer.add(neighbor)
            visited.update(next_layer)
            if len(visited) > self.k * len(seeds):
                return seeds, visited
            if not next_layer:
                break
            layer = next_layer

        # A predecessor belongs to the forest only when its edge is still tight.
        forest_parent = {}
        children = dict.fromkeys(visited, 0)
        for vertex in visited:
            for neighbor, weight in self.graph[vertex]:
                if neighbor in visited and self.parent.get(neighbor) == vertex:
                    if self.edge_label(vertex, neighbor, weight) == self.dist[neighbor]:
                        if neighbor not in forest_parent:
                            forest_parent[neighbor] = vertex
                            children[vertex] += 1

        sizes = dict.fromkeys(visited, 1)
        leaves = [vertex for vertex in visited if children[vertex] == 0]
        pivots = set()
        while leaves:
            vertex = leaves.pop()
            if vertex in forest_parent:
                predecessor = forest_parent[vertex]
                sizes[predecessor] += sizes[vertex]
                children[predecessor] -= 1
                if children[predecessor] == 0:
                    leaves.append(predecessor)
            elif vertex in seeds and sizes[vertex] >= self.k:
                pivots.add(vertex)
        return pivots, visited

    def bmssp(self, level, bound, seeds, t):
        """Return the exclusive bound reached and the completed vertices."""
        if level == 0:
            return base_case(
                self.graph, self.dist, self.parent, bound, seeds, self.k,
                relax=self.relax,
            )

        pivots, visited = self.find_pivots(bound, seeds)
        batch_size = 1 << ((level - 1) * t)
        workload_limit = self.k << (level * t)
        frontier = _Frontier()
        for vertex in pivots:
            frontier.insert(self.dist[vertex])

        completed = set()
        reached = bound
        while frontier and len(completed) < workload_limit:
            batch_bound, batch = frontier.pull(batch_size, bound)
            reached, settled = self.bmssp(level - 1, batch_bound, batch, t)
            completed.update(settled)

            for vertex in settled:
                for neighbor, weight in self.graph[vertex]:
                    if self.relax(vertex, neighbor, weight, (INF, 0, 0)):
                        if reached <= self.dist[neighbor] < bound:
                            frontier.insert(self.dist[neighbor])
            for vertex in batch:
                if reached <= self.dist[vertex] < batch_bound:
                    frontier.insert(self.dist[vertex])

        if not frontier:
            reached = bound
        completed.update(vertex for vertex in visited if self.dist[vertex] < reached)
        return reached, completed


class _Frontier:
    """Heap implementation of BMSSP's frontier, including batch reinsertion.

    This preserves the paper's partitioning semantics. Heap operations cost
    logarithmic time in the frontier size.
    """

    def __init__(self):
        self.heap = []
        self.labels = {}

    def __bool__(self):
        return bool(self.labels)

    def insert(self, label):
        vertex = label[-1]
        if vertex not in self.labels or label < self.labels[vertex]:
            self.labels[vertex] = label
            heapq.heappush(self.heap, label)

    def _minimum(self):
        while self.heap:
            label = self.heap[0]
            if self.labels.get(label[-1]) == label:
                return label
            heapq.heappop(self.heap)
        return None

    def pull(self, size, bound):
        batch = set()
        while self and len(batch) < size:
            label = self._minimum()
            heapq.heappop(self.heap)
            vertex = label[-1]
            del self.labels[vertex]
            batch.add(vertex)
        return (self._minimum() if self else bound), batch
