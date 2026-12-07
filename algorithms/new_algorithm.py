"""Bounded shortest-path routines from Duan et al. (arXiv:2504.17033)."""

import heapq
from itertools import count

INF = float("inf")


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
