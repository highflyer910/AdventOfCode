from itertools import combinations
from pathlib import Path


def solve(trees, rotated=False):
    total = 0

    for (x1, y1), (x2, y2) in combinations(trees, 2):
        dx, dy = x2 - x1, y2 - y1

        if not rotated and dx and dy:
            continue

        for rx, ry in [(-dy, dx), (dy, -dx)]:
            if (
                (x1 + rx, y1 + ry) in trees
                and (x2 + rx, y2 + ry) in trees
            ):
                total += 1

    return total // 4


if __name__ == "__main__":
    script = Path(__file__)
    grid = (
        script.parent.parent / "inputs" / f"{script.stem}.txt"
    ).read_text().splitlines()

    trees = {
        (x, y)
        for y, row in enumerate(grid)
        for x, cell in enumerate(row)
        if cell == "#"
    }

    print("Part 1:", solve(trees))
    print("Part 2:", solve(trees, rotated=True))