from collections import defaultdict, deque
from itertools import product
from pathlib import Path


def parse(lines):
    graph = defaultdict(set)

    for line in lines:
        a, neighbors = line.split("-")
        a = int(a)

        for b in map(int, neighbors.split(",")):
            graph[a].add(b)
            graph[b].add(a)

    return graph


def bfs(graph, sources):
    distances = dict.fromkeys(sources, 0)
    queue = deque(distances)

    while queue:
        node = queue.popleft()

        for neighbor in graph[node]:
            if neighbor not in distances:
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)

    return distances


def part1(graph):
    boundary = [n for n in graph if len(graph[n]) < 4]
    distances = bfs(graph, boundary)

    return max(distances, key=distances.get)


def part2(graph):
    anchors = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }

    corners = [n for n in graph if len(graph[n]) == 2]

    a = corners[0]
    da = bfs(graph, [a])

    b = min(corners[1:], key=da.get)
    db = bfs(graph, [b])

    length = da[b]

    def position(node):
        x = (da[node] - db[node] + length) // 2
        return x, da[node] - x

    # Try all eight symmetries of a square.
    for swap, sx, sy in product(
        (False, True), (-1, 1), (-1, 1)
    ):
        def transform(node):
            x, y = position(node)

            if swap:
                x, y = y, x

            return sx * x, sy * y

        x, y = transform(1)
        tx = anchors[1][0] - x
        ty = anchors[1][1] - y

        def world(node):
            x, y = transform(node)
            return x + tx, y + ty

        if all(world(n) == p for n, p in anchors.items()):
            return world(2026)

    raise ValueError("No matching grid orientation")


if __name__ == "__main__":
    script = Path(__file__)
    lines = (
        script.parent.parent / "inputs" / f"{script.stem}.txt"
    ).read_text().splitlines()

    graph = parse(lines)

    print("Part 1:", part1(graph))

    x, y = part2(graph)
    print(f"Part 2: {x},{y}")