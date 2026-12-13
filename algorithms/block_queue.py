"""Block queue for batches of shortest-path candidates."""

from bisect import bisect_left


def make_queue(M, B):
    """Create a queue with block size M and upper bound B."""
    if M < 1:
        raise ValueError("M must be positive")

    return {"M": M, "B": B, "d0": [], "d1": [{}], "bounds": [B], "place": {}}


def queue_delete(queue, vertex):
    """Remove a vertex from its block, if present."""
    block = queue["place"].pop(vertex, None)
    if block is None:
        return

    del block[vertex]
    if block:
        return

    for index, candidate in enumerate(queue["d1"]):
        if candidate is block:
            del queue["d1"][index]
            del queue["bounds"][index]
            return

    queue["d0"].remove(block)


def queue_insert(queue, triple):
    """Insert a candidate into d1, keeping the best candidate per vertex."""
    vertex = triple[2]
    block = queue["place"].get(vertex)
    if block is not None:
        if block[vertex] <= triple:
            return
        queue_delete(queue, vertex)

    index = bisect_left(queue["bounds"], triple)
    if index == len(queue["bounds"]):
        queue["d1"].append({})
        queue["bounds"].append(queue["B"])

    block = queue["d1"][index]
    block[vertex] = triple
    queue["place"][vertex] = block
    if len(block) > queue["M"]:
        split_block(queue, index)


def split_block(queue, index):
    """Move the smaller half of a full d1 block into a preceding block."""
    block = queue["d1"][index]
    ordered = sorted(block.values())
    half = len(ordered) // 2
    left = {}

    for triple in ordered[:half]:
        vertex = triple[2]
        left[vertex] = block.pop(vertex)
        queue["place"][vertex] = left

    queue["d1"].insert(index, left)
    queue["bounds"].insert(index, ordered[half - 1])


def queue_prepend(queue, triples):
    """Prepend a batch whose retained triples precede the queue contents."""
    best = {}
    for triple in triples:
        vertex = triple[2]
        if vertex not in best or triple < best[vertex]:
            best[vertex] = triple

    accepted = []
    for vertex, triple in best.items():
        block = queue["place"].get(vertex)
        if block is not None:
            if block[vertex] <= triple:
                continue
            queue_delete(queue, vertex)
        accepted.append(triple)

    if not accepted:
        return

    accepted.sort()
    size = queue["M"]
    if len(accepted) > size:
        size = (size + 1) // 2

    blocks = []
    for start in range(0, len(accepted), size):
        block = {}
        for triple in accepted[start:start + size]:
            vertex = triple[2]
            block[vertex] = triple
            queue["place"][vertex] = block
        blocks.append(block)

    queue["d0"][0:0] = blocks


def queue_pull(queue):
    """Remove up to M smallest candidates and return (boundary, vertices)."""
    size = queue["M"]
    candidates = []

    for blocks in (queue["d0"], queue["d1"]):
        count = 0
        for block in blocks:
            candidates.extend(block.values())
            count += len(block)
            if count >= size:
                break

    if len(candidates) > size:
        candidates.sort()
        candidates = candidates[:size]

    vertices = set()
    for triple in candidates:
        vertex = triple[2]
        vertices.add(vertex)
        queue_delete(queue, vertex)

    boundary = queue["B"]
    for blocks in (queue["d0"], queue["d1"]):
        for block in blocks:
            if block:
                boundary = min(boundary, min(block.values()))
                break

    return boundary, vertices
