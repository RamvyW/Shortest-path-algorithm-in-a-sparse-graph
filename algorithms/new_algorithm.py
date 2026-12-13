import math
import heapq
from algorithms.block_queue import make_queue, queue_insert, queue_prepend, queue_pull

INF = float("inf")
WITHOUT_LIMIT = (
    INF,
    0,
    0,
)  # де INF - найбільша межа, перший 0 це к-ть ребер, а другий - вершина


def try_edge(best_path, parents, vertex, neighbor, weight, limit):
    distance, edge_count, _ = best_path[vertex]
    candidate = (distance + weight, edge_count + 1, neighbor)
    old = best_path[neighbor]
    if (
        candidate >= limit
        or candidate > old
        or (candidate == old and vertex != parents[neighbor])
    ):
        return False
    best_path[neighbor] = candidate
    parents[neighbor] = vertex
    return True


def base_case(graph, best_path, parents, seeds, limit, k):
    heap = []
    for vertex in seeds:
        heapq.heappush(heap, best_path[vertex])

    completed = set()
    while heap:
        triple = heapq.heappop(heap)
        vertex = triple[2]
        if vertex in completed or triple != best_path[vertex]:
            continue
        if len(completed) == k:
            return triple, completed
        completed.add(vertex)

        for neighbor, weight in graph[vertex]:
            if neighbor in completed:
                continue
            elif try_edge(best_path, parents, vertex, neighbor, weight, limit):
                heapq.heappush(heap, best_path[neighbor])
    return limit, completed


def find_pivots(graph, best_path, parents, seeds, limit, k):
    """k раундів Беллмана-Форда, потім вибираємо seeds з великими деревами."""
    visited = set(seeds)  # усі вершини, яких торкнулися
    current = set(seeds)  # вершини, які змінилися в минулому раунді

    for round_number in range(k):
        next_round = set()
        for vertex in current:
            for neighbor, weight in graph[vertex]:
                if try_edge(best_path, parents, vertex, neighbor, weight, limit):
                    next_round.add(neighbor)
        visited.update(next_round)

        if len(visited) > k * len(seeds):
            return seeds, visited

        current = next_round

    # скільки вершин у дереві кожного seedу
    # від кожної вершини йдемо по parents назад поки можемо
    tree_size = {}
    for seed in seeds:
        tree_size[seed] = 0

    for vertex in visited:
        root = vertex
        while root in parents and parents[root] in visited:
            root = parents[root]
        if root in seeds:
            tree_size[root] = tree_size[root] + 1

    # рпорні вершини (seeds) у дереві яких як мінімум k вершин
    main_seeds = set()
    for seed in seeds:
        if tree_size[seed] >= k:
            main_seeds.add(seed)

    return main_seeds, visited


def solve_group(graph, best_path, parents, seeds, limit, level, k, t):
    if level == 0:
        return base_case(graph, best_path, parents, seeds, limit, k)
    main_seeds, visited = find_pivots(graph, best_path, parents, seeds, limit, k)
    group_size = 2 ** ((level - 1) * t)
    work_limit = k * 2 ** (level * t)
    queue = make_queue(group_size, limit)
    for vertex in main_seeds:
        queue_insert(queue, best_path[vertex])

    completed = set()  # вершини які дороблені
    reached_limit = limit  # межа до якої дійшли
    while len(queue["place"]) > 0 and len(completed) < work_limit:

        group_limit, group = queue_pull(queue)
        reached_limit, finished = solve_group(
            graph, best_path, parents, group, group_limit, level - 1, k, t
        )
        for vertex in finished:
            completed.add(vertex)

        # оновлюєм сусіднів від готових вершин
        close_ones = []
        for vertex in finished:
            for neighbor, weight in graph[vertex]:
                if try_edge(
                    best_path, parents, vertex, neighbor, weight, WITHOUT_LIMIT
                ):
                    triple = best_path[neighbor]
                    if group_limit <= triple < limit:
                        queue_insert(queue, triple)
                    elif reached_limit <= triple < group_limit:
                        close_ones.append(triple)

        # повертаємо вершини які не доробили
        for vertex in group:
            triple = best_path[vertex]
            if reached_limit <= triple < group_limit:
                close_ones.append(triple)

        queue_prepend(queue, close_ones)

    # якщо черга спорожніла то ми дійшли до кінця свого шару
    if len(queue["place"]) == 0:
        reached_limit = limit

    # вершини які доробив find_pivots і які ближчі за межу
    for vertex in visited:
        if best_path[vertex] < reached_limit:
            completed.add(vertex)

    return reached_limit, completed


def new_algorithm(graph, start) -> tuple[dict, dict]:
    """Повертає (dist, parent), як dijkstra."""
    best_path = {}
    parents = {}

    if start not in graph:
        raise ValueError("Стартова вершина відсутня у графі")
    log_n = math.log2(len(graph))
    k = max(
        1, int(log_n ** (1 / 3))
    )  # потрібен для к-ті раундів у алгоритмі Белмана Форда. (к-ть вершин за проходку базового випадку)
    t = max(1, int(log_n ** (2 / 3)))  # кожен рівень ділить свій шар на 2^t шматків
    levels = math.ceil(log_n / t)  # к-ть рівнів рекурсії щоб дійти до найменших партів
    for vertex in graph:
        best_path[vertex] = (INF, 0, vertex)
    best_path[start] = (0, 0, start)

    solve_group(graph, best_path, parents, {start}, WITHOUT_LIMIT, levels, k, t)

    dist = {}
    for vertex in graph:
        dist[vertex] = best_path[vertex][0]
    return dist, parents


if __name__ == "__main__":
    print(new_algorithm({0: [(1, 4), (2, 1)], 1: [], 2: [(1, 1)]}, 0))
