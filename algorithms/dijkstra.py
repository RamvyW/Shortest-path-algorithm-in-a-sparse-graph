import heapq

graph = {
    "A": [("B", 4), ("C", 1)],
    "B": [("D", 2)],
    "C": [("B", 2), ("D", 7)],
    "D": []
}
    def dijkstra(graph: dict, start: str):
        dist = {vertex: float('inf') for vertex in graph}
        dist[start] = 0
        heap = [(0, start)]
        while heap:
            distance, vertex = heapq.heappop(heap)
            if  distance > dist[vertex]:
                continue
