import heapq

INF = float("inf")  # бескінечність


def base_case(graph, dist, parent, B, S, k):
    h = []  # купа
    for x in S:
        heapq.heappush(h, (dist[x], x))
    completed_vertex = []
    while h != []:
        d, u = h[0]
        if u in completed_vertex or d > dist[u]:
            heapq.heappop(h)
            continue
        if len(completed_vertex) >= k + 1 and d > dist[completed_vertex[-1]]:
            return d, set(completed_vertex)
