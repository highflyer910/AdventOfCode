
from collections import deque
from pathlib import Path

SHAPES = {
    "|": 5,
    "-": 10,
    "F": 6,
    "7": 12,
    "L": 3,
    "J": 9,
}

COSTS = {
    5: 2,
    10: 3,
    6: 5,
    12: 7,
    3: 11,
    9: 13,
}

DIRECTIONS = [
    (-1, 0, 1),
    (0, 1, 2),
    (1, 0, 4),
    (0, -1, 8),
]

UNKNOWN, CONNECTED, BLOCKED = 0, 1, -1


class UnionFind:
    def __init__(self, vertices):
        self.parent = {v: v for v in vertices}
        self.size = {v: 1 for v in vertices}

    def find(self, v):
        while self.parent[v] != v:
            self.parent[v] = self.parent[self.parent[v]]
            v = self.parent[v]

        return v

    def union(self, a, b):
        a, b = self.find(a), self.find(b)

        if a == b:
            return

        if self.size[a] < self.size[b]:
            a, b = b, a

        self.parent[b] = a
        self.size[a] += self.size[b]


def edge(a, b):
    return tuple(sorted((a, b)))


def solve(board, single_loop=False):
    tiles = {
        (r, c): ch
        for r, row in enumerate(board)
        for c, ch in enumerate(row)
        if ch != "#"
    }

    total = len(tiles)
    edges = {}
    adjacent = {v: set() for v in tiles}
    queue = deque()
    uf = UnionFind(tiles)

    # Build the graph of all possible connections.
    for r, c in tiles:
        v = (r, c)

        for dr, dc, _ in DIRECTIONS:
            w = (r + dr, c + dc)

            if w in tiles:
                e = edge(v, w)
                edges[e] = UNKNOWN
                adjacent[v].add(e)

    def set_edge(e, state):
        if edges[e] != UNKNOWN:
            if edges[e] != state:
                raise ValueError(f"Conflicting edge: {e}")
            return

        a, b = e

        if state == CONNECTED:
            root_a = uf.find(a)
            root_b = uf.find(b)

            if (
                single_loop
                and root_a == root_b
                and uf.size[root_a] < total
            ):
                raise ValueError("Premature closed loop")

            uf.union(a, b)

        edges[e] = state
        queue.extend(e)

    # Initialize connections from undamaged traces.
    for (r, c), ch in tiles.items():
        if ch == ".":
            continue

        mask = SHAPES[ch]

        for dr, dc, bit in DIRECTIONS:
            w = (r + dr, c + dc)

            if w in tiles:
                state = CONNECTED if mask & bit else BLOCKED
                set_edge(edge((r, c), w), state)
            elif mask & bit:
                raise ValueError("Invalid fixed trace")

    queue.extend(tiles)

    def propagate():
        while queue:
            v = queue.popleft()

            connected = sum(
                edges[e] == CONNECTED
                for e in adjacent[v]
            )

            unknown = [
                e for e in adjacent[v]
                if edges[e] == UNKNOWN
            ]

            if not connected <= 2 <= connected + len(unknown):
                raise ValueError(f"Contradiction at {v}")

            # Exactly two connections are already established.
            if connected == 2:
                for e in unknown:
                    set_edge(e, BLOCKED)

            # Every remaining possible connection is required.
            elif connected + len(unknown) == 2:
                for e in unknown:
                    set_edge(e, CONNECTED)

    propagate()

    if single_loop:
        while True:
            changed = False

            # Prevent smaller independent circuits.
            for e, state in edges.items():
                if state != UNKNOWN:
                    continue

                a, b = e
                root = uf.find(a)

                if root == uf.find(b) and uf.size[root] < total:
                    set_edge(e, BLOCKED)
                    changed = True

            if not changed:
                break

            propagate()

        # Verify that the entire board forms one closed circuit.
        if any(state == UNKNOWN for state in edges.values()):
            raise ValueError("Circuit remains unresolved")

        if len({uf.find(v) for v in tiles}) != 1:
            raise ValueError("Circuit is disconnected")

    # Calculate printing time for all determined traces.
    result = 0

    for r, c in tiles:
        mask = 0

        for dr, dc, bit in DIRECTIONS:
            e = edge((r, c), (r + dr, c + dc))

            if edges.get(e) == CONNECTED:
                mask |= bit

        result += COSTS.get(mask, 0) * (1 + r + 1000 * c)

    return result


def part1(board):
    return solve(board)


def part2(board):
    return solve(board, single_loop=True)


if __name__ == "__main__":
    script = Path(__file__)
    board = (script.parent.parent / "inputs" / f"{script.stem}.txt").read_text().splitlines()

    print("Part 1:", part1(board))
    print("Part 2:", part2(board))
