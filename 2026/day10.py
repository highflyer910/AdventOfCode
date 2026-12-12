
from array import array
from collections import deque
from heapq import heappop, heappush
from itertools import combinations
from math import prod
from pathlib import Path

DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
]


def parse_input(text):
    return [
        region.splitlines()
        for region in text.strip().split("\n\n")
    ]


def build_robots(region):
    tiles = {
        (r, c): ch
        for r, row in enumerate(region)
        for c, ch in enumerate(row)
        if ch != "#"
    }

    robots = []
    occupied = set()

    for start, ch in tiles.items():
        if ch != "@":
            continue

        # Find the robot's reachable area.
        queue = deque([start])
        component = {start}

        while queue:
            r, c = queue.popleft()

            for dr, dc in DIRECTIONS:
                pos = (r + dr, c + dc)

                if pos in tiles and pos not in component:
                    component.add(pos)
                    queue.append(pos)

        shelters = [
            pos for pos in component
            if tiles[pos] == "S"
        ]

        if (
            len(shelters) != 1
            or component & occupied
        ):
            raise ValueError("Robot areas are not independent")

        occupied.update(component)

        positions = sorted(component)
        index = {
            pos: i for i, pos in enumerate(positions)
        }

        # Precompute movement transitions.
        moves = []

        for r, c in positions:
            moves.append(tuple(
                index.get((r + dr, c + dc), index[(r, c)])
                for dr, dc in DIRECTIONS
            ))

        goal = index[shelters[0]]

        # Reverse transitions, including blocked movements.
        reverse = [
            [[] for _ in DIRECTIONS]
            for _ in positions
        ]

        for src, targets in enumerate(moves):
            for direction, dst in enumerate(targets):
                reverse[dst][direction].append(src)

        # Shortest distance from every position to shelter.
        distances = [-1] * len(positions)
        distances[goal] = 0
        queue = deque([goal])

        while queue:
            pos = queue.popleft()

            for predecessors in reverse[pos]:
                for prev in predecessors:
                    if distances[prev] == -1:
                        distances[prev] = distances[pos] + 1
                        queue.append(prev)

        robots.append({
            "start": index[start],
            "goal": goal,
            "moves": moves,
            "reverse": reverse,
            "distances": distances,
        })

    return robots


def pair_distances(a, b):
    """Exact broadcast distances for a pair of robots."""
    width = len(b["moves"])
    size = len(a["moves"]) * width

    distances = array("i", [-1]) * size

    goal = a["goal"] * width + b["goal"]
    distances[goal] = 0

    queue = deque([goal])

    while queue:
        state = queue.popleft()
        x, y = divmod(state, width)
        distance = distances[state] + 1

        for direction in range(4):
            for px in a["reverse"][x][direction]:
                for py in b["reverse"][y][direction]:
                    prev = px * width + py

                    if distances[prev] == -1:
                        distances[prev] = distance
                        queue.append(prev)

    return distances, width


def solve_broadcast(robots):
    start = tuple(r["start"] for r in robots)
    goal = tuple(r["goal"] for r in robots)

    if len(robots) == 1:
        return robots[0]["distances"][start[0]]

    # Two robots can be solved directly using reverse BFS.
    if len(robots) == 2:
        distances, width = pair_distances(*robots)
        result = distances[start[0] * width + start[1]]

        if result == -1:
            raise ValueError("No broadcast solution")

        return result

    # Pairwise pattern databases strengthen the heuristic.
    pairs = []

    for i, j in combinations(range(len(robots)), 2):
        size = (
            len(robots[i]["moves"])
            * len(robots[j]["moves"])
        )

        if size <= 250_000:
            distances, width = pair_distances(
                robots[i], robots[j]
            )
            pairs.append((i, j, distances, width))

    def heuristic(state):
        estimate = max(
            robot["distances"][pos]
            for robot, pos in zip(robots, state)
        )

        for i, j, distances, width in pairs:
            distance = distances[
                state[i] * width + state[j]
            ]

            if distance == -1:
                return float("inf")

            estimate = max(estimate, distance)

        return estimate

    # A* search over the combined robot positions.
    queue = [(heuristic(start), 0, start)]
    best = {start: 0}

    while queue:
        _, negative_cost, state = heappop(queue)
        cost = -negative_cost

        if cost != best[state]:
            continue

        if state == goal:
            return cost

        for direction in range(4):
            next_state = tuple(
                robot["moves"][pos][direction]
                for robot, pos in zip(robots, state)
            )

            if next_state == state:
                continue

            next_cost = cost + 1

            if next_cost >= best.get(next_state, float("inf")):
                continue

            h = heuristic(next_state)

            if h == float("inf"):
                continue

            best[next_state] = next_cost

            heappush(
                queue,
                (next_cost + h, -next_cost, next_state),
            )

    raise ValueError("No broadcast solution")


def part1(regions):
    return prod(
        sum(
            robot["distances"][robot["start"]]
            for robot in build_robots(region)
        )
        for region in regions
    )


def part2(regions):
    return prod(
        solve_broadcast(build_robots(region))
        for region in regions
    )


if __name__ == "__main__":
    path = (
        Path(__file__).resolve().parent.parent
        / "inputs"
        / "day10.txt"
    )

    regions = parse_input(path.read_text())

    print("Part 1:", part1(regions))
    print("Part 2:", part2(regions))
