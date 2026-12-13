"""Алгоритм Дуан та співавторів для орієнтованих графів.

Вхід: словник «вершина → список пар (сусід, вага)».
Ваги мають бути скінченними та невід’ємними.
Запуск прикладу: python3 duan_bmssp.py

Купа використовується лише в base_case. Для решти підзадач
працює блокова черга з леми 3.3 (arXiv:2504.17033v2).
"""

import heapq
import math


INF = float("inf")
NO_LIMIT = (INF, 0, 0)


# Алгоритм пошуку
def try_edge(labels, parents, vertex, neighbor, weight, limit):
    """Перевіряємо, чи можна дістатися до сусіда через поточну вершину."""
    distance, edge_count, _ = labels[vertex]
    candidate = (distance + weight, edge_count + 1, neighbor)
    old_label = labels[neighbor]

    # Межа строга: вершини на самій межі залишаємо для наступної групи.
    if candidate >= limit or candidate > old_label:
        return False
    if candidate == old_label and vertex > parents[neighbor]:
        return False

    # Рівний варіант теж може знадобитися: це ребро вже могли
    # перевірити глибше в рекурсії, але ми ще додаємо сусіда до черги.
    labels[neighbor] = candidate
    parents[neighbor] = vertex
    return True


def base_case(graph, labels, parents, seeds, limit, k):
    """Найменша підзадача: кілька кроків алгоритму Дейкстри."""
    heap = []
    for vertex in seeds:
        heapq.heappush(heap, labels[vertex])

    completed = set()
    while heap:
        label = heapq.heappop(heap)
        vertex = label[2]

        # У купі можуть лишитися записи зі старими відстанями.
        if vertex in completed or label != labels[vertex]:
            continue
        if len(completed) == k:
            return label, completed

        completed.add(vertex)
        for neighbor, weight in graph[vertex]:
            if neighbor in completed:
                continue
            if try_edge(labels, parents, vertex, neighbor, weight, limit):
                heapq.heappush(heap, labels[neighbor])

    return limit, completed


def find_pivots(graph, labels, parents, seeds, limit, k):
    """Шукаємо опорні вершини, через які проходить багато шляхів."""
    visited = set(seeds)
    current_group = set(seeds)
    for _ in range(k):
        next_group = set()
        for vertex in current_group:
            for neighbor, weight in graph[vertex]:
                if try_edge(labels, parents, vertex, neighbor, weight, limit):
                    next_group.add(neighbor)

        visited.update(next_group)
        if len(visited) > k * len(seeds):
            return seeds, visited
        if not next_group:
            break
        current_group = next_group

    # Будуємо дерева з ребер, які досі пояснюють записані відстані.
    tree_parent = {}
    child_count = {}
    for vertex in visited:
        child_count[vertex] = 0

    for vertex in visited:
        distance, edge_count, _ = labels[vertex]
        for neighbor, weight in graph[vertex]:
            if neighbor not in visited or parents.get(neighbor) != vertex:
                continue
            if neighbor in tree_parent:
                continue
            if (distance + weight, edge_count + 1, neighbor) == labels[neighbor]:
                tree_parent[neighbor] = vertex
                child_count[vertex] += 1

    # Ідемо від листків до коренів. Кожна вершина додає свій
    # розмір до розміру дерева свого попередника.
    sizes = {}
    leaves = []
    for vertex in visited:
        sizes[vertex] = 1
        if child_count[vertex] == 0:
            leaves.append(vertex)

    pivots = set()
    while leaves:
        vertex = leaves.pop()
        if vertex in tree_parent:
            parent = tree_parent[vertex]
            sizes[parent] += sizes[vertex]
            child_count[parent] -= 1
            if child_count[parent] == 0:
                leaves.append(parent)
        elif vertex in seeds and sizes[vertex] >= k:
            pivots.add(vertex)

    return pivots, visited


def solve_group(graph, labels, parents, seeds, limit, level, k, t):
    """Повертаємо досягнуту межу та вершини з остаточними відстанями."""
    if level == 0:
        return base_case(graph, labels, parents, seeds, limit, k)

    pivots, visited = find_pivots(graph, labels, parents, seeds, limit, k)
    group_size = 2 ** ((level - 1) * t)
    work_limit = k * 2 ** (level * t)

    queue = make_queue(group_size, limit)
    for vertex in pivots:
        queue_insert(queue, labels[vertex])

    completed = set()
    reached_limit = limit
    while queue["place"] and len(completed) < work_limit:
        group_limit, group = queue_pull(queue)
        reached_limit, finished = solve_group(
            graph, labels, parents, group, group_limit, level - 1, k, t
        )
        completed.update(finished)

        # Мітки з поточного діапазону повертаємо групою на початок.
        # Мітки за межами групи додаємо окремо у звичайні блоки.
        close_labels = []
        for vertex in finished:
            for neighbor, weight in graph[vertex]:
                if try_edge(labels, parents, vertex, neighbor, weight, NO_LIMIT):
                    label = labels[neighbor]
                    if group_limit <= label < limit:
                        queue_insert(queue, label)
                    elif reached_limit <= label < group_limit:
                        close_labels.append(label)
        for vertex in group:
            if reached_limit <= labels[vertex] < group_limit:
                close_labels.append(labels[vertex])
        queue_prepend(queue, close_labels)

    if not queue["place"]:
        reached_limit = limit
    for vertex in visited:
        if labels[vertex] < reached_limit:
            completed.add(vertex)

    return reached_limit, completed


def new_algorithm(graph, start, *, return_parents=False):
    """Повертаємо відстані від start, за потреби разом із попередниками.

    Пара (відстані, попередники) має той самий формат, що й у Дейкстри.
    Відстань до недосяжної вершини дорівнює INF.
    """
    numbers = {}
    for vertex in graph:
        numbers[vertex] = len(numbers)

    numbered_graph = {}
    for vertex, edges in graph.items():
        numbered_edges = []
        for neighbor, weight in edges:
            if not 0 <= weight < INF:
                raise ValueError("Вага ребра має бути скінченною і невід’ємною")
            if neighbor not in numbers:
                numbers[neighbor] = len(numbers)
            numbered_edges.append((numbers[neighbor], weight))
        numbered_graph[numbers[vertex]] = numbered_edges

    start_number = numbers[start]
    labels = {}
    parents = {}
    for number in numbers.values():
        if number not in numbered_graph:
            numbered_graph[number] = []

        # Порівнюємо спочатку відстань, потім кількість ребер і номер
        # вершини. Так однакові відстані мають однозначний порядок.
        labels[number] = (INF, 0, number)
    labels[start_number] = (0, 0, start_number)

    # Параметри статті. На малих графах залишаємо k і t не меншими за 1.
    log_size = math.log2(len(numbers))
    k = max(1, int(log_size ** (1 / 3)))
    t = max(1, int(log_size ** (2 / 3)))
    level = math.ceil(log_size / t)
    solve_group(numbered_graph, labels, parents, {start_number}, NO_LIMIT, level, k, t)

    result = {}
    for vertex, number in numbers.items():
        result[vertex] = labels[number][0]
    if return_parents:
        vertices = list(numbers)
        previous = {}
        for vertex, parent in parents.items():
            previous[vertices[vertex]] = vertices[parent]
        return result, previous
    return result


# Блокова черга та її AVL-дерево
def make_queue(size, limit):
    """Створюємо два порожні списки й індекс меж для D1."""
    return {
        "size": size, "limit": limit, "place": {},
        "heads": [None, None], "tree": None,
    }


def _height(node):
    return node[4] if node is not None else 0


def _update_height(node):
    node[4] = 1 + max(_height(node[2]), _height(node[3]))


def _rotate(node, side):
    # Піднімаємо важчу дитину, а її внутрішню гілку віддаємо старому кореню.
    other = 5 - side
    child = node[side]
    node[side] = child[other]
    child[other] = node
    _update_height(node)
    _update_height(child)
    return child


def _balance(node):
    _update_height(node)
    left, right = node[2], node[3]
    difference = _height(left) - _height(right)
    if difference > 1:
        if _height(left[3]) > _height(left[2]):
            node[2] = _rotate(left, 3)
        return _rotate(node, 2)
    if difference < -1:
        if _height(right[2]) > _height(right[3]):
            node[3] = _rotate(right, 2)
        return _rotate(node, 3)
    return node


def _tree_insert(node, bound, block):
    # Вузол AVL: [межа, блок, ліва гілка, права гілка, висота].
    if node is None:
        return [bound, block, None, None, 1]
    side = 2 if bound < node[0] else 3
    node[side] = _tree_insert(node[side], bound, block)
    return _balance(node)


def _tree_delete(node, bound):
    if bound < node[0]:
        node[2] = _tree_delete(node[2], bound)
    elif bound > node[0]:
        node[3] = _tree_delete(node[3], bound)
    elif node[2] is None:
        return node[3]
    elif node[3] is None:
        return node[2]
    else:
        successor = node[3]
        while successor[2] is not None:
            successor = successor[2]
        node[0], node[1] = successor[0], successor[1]
        node[3] = _tree_delete(node[3], successor[0])
    return _balance(node)


def _find_block(node, label):
    """Шукаємо перший блок D1, межа якого не менша за мітку."""
    result = None
    while node is not None:
        if label <= node[0]:
            result = node[1]
            node = node[2]
        else:
            node = node[3]
    return result


def _new_block(sequence, bound):
    return {"sequence": sequence, "bound": bound, "items": {},
            "prev": None, "next": None}


def _link_before(queue, block, following):
    sequence = block["sequence"]
    previous = following["prev"] if following is not None else None
    block["prev"], block["next"] = previous, following
    if previous is None:
        queue["heads"][sequence] = block
    else:
        previous["next"] = block
    if following is not None:
        following["prev"] = block


def _remove(queue, vertex):
    label, block = queue["place"].pop(vertex)
    del block["items"][vertex]
    if block["items"] or block["bound"] == queue["limit"]:
        # Останній блок D1 з межею B лишається, навіть якщо він порожній.
        return

    previous, following = block["prev"], block["next"]
    if previous is None:
        queue["heads"][block["sequence"]] = following
    else:
        previous["next"] = following
    if following is not None:
        following["prev"] = previous
    if block["sequence"] == 1:
        queue["tree"] = _tree_delete(queue["tree"], block["bound"])


def _put(queue, block, label):
    vertex = label[2]
    block["items"][vertex] = label
    queue["place"][vertex] = (label, block)


def _select(labels, index):
    """Знаходимо мітку за рангом за лінійний час методом медіан п’ятірок."""
    while len(labels) > 5:
        medians = []
        for start in range(0, len(labels), 5):
            group = sorted(labels[start:start + 5])
            medians.append(group[len(group) // 2])
        pivot = _select(medians, len(medians) // 2)
        lower, higher = [], []
        for label in labels:
            if label < pivot:
                lower.append(label)
            elif label > pivot:
                higher.append(label)

        if index < len(lower):
            labels = lower
        elif index == len(lower):
            return pivot
        else:
            index -= len(lower) + 1
            labels = higher

    return sorted(labels)[index]


def queue_insert(queue, label):
    """Оновлюємо одну мітку в D1 і за потреби ділимо її блок навпіл."""
    previous = queue["place"].get(label[2])
    if previous is not None:
        if previous[0] <= label:
            return
        _remove(queue, label[2])

    if queue["tree"] is None:
        block = _new_block(1, queue["limit"])
        _link_before(queue, block, None)
        queue["tree"] = _tree_insert(None, block["bound"], block)
    else:
        block = _find_block(queue["tree"], label)
    _put(queue, block, label)

    if len(block["items"]) > queue["size"]:
        labels = list(block["items"].values())
        bound = _select(labels, len(labels) // 2 - 1)
        left = _new_block(1, bound)
        _link_before(queue, left, block)
        for item in labels:
            if item <= bound:
                del block["items"][item[2]]
                _put(queue, left, item)
        queue["tree"] = _tree_insert(queue["tree"], bound, left)


def _prepend_blocks(queue, labels):
    size = queue["size"]
    if len(labels) <= size:
        block = _new_block(0, None)
        _link_before(queue, block, queue["heads"][0])
        for label in labels:
            _put(queue, block, label)
        return

    bound = _select(labels, len(labels) // 2 - 1)
    lower, higher = [], []
    for label in labels:
        if label <= bound:
            lower.append(label)
        else:
            higher.append(label)

    # Спочатку кладемо дальшу половину, потім ближчу перед нею.
    _prepend_blocks(queue, higher)
    _prepend_blocks(queue, lower)


def queue_prepend(queue, labels):
    """Додаємо до D0 групу, мітки якої менші за решту поточної черги."""
    best = {}
    for label in labels:
        vertex = label[2]
        if vertex not in best or label < best[vertex]:
            best[vertex] = label

    added = []
    for vertex, label in best.items():
        previous = queue["place"].get(vertex)
        if previous is not None:
            if previous[0] <= label:
                continue
            _remove(queue, vertex)
        added.append(label)

    if added:
        _prepend_blocks(queue, added)


def queue_pull(queue):
    """Беремо найближчу групу й знаходимо першу мітку за її межею."""
    size = queue["size"]
    candidates = []
    # З кожного списку беремо початкові блоки. Ще одна мітка потрібна,
    # щоб знайти точну межу після вилучення size вершин.
    for block in queue["heads"]:
        collected = 0
        while block is not None and collected <= size:
            items = block["items"]
            candidates.extend(items.values())
            collected += len(items)
            block = block["next"]

    boundary = queue["limit"]
    if len(candidates) > size:
        boundary = _select(candidates, size)

    group = set()
    for label in candidates:
        if label < boundary:
            vertex = label[2]
            group.add(vertex)
            _remove(queue, vertex)
    return boundary, group


if __name__ == "__main__":
    graph = {
        "A": [("B", 4), ("C", 1)],
        "B": [("D", 2)],
        "C": [("B", 2)],
        "D": [],
        "E": [],
    }
    distances, parents = new_algorithm(graph, "A", return_parents=True)
    print("Відстані від A:", distances)
    print("Попередники на найкоротших шляхах:", parents)
