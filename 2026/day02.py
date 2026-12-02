from itertools import pairwise
from pathlib import Path

COLORS = "roygbv"

GREEDY_ORDER = "rvbgyo"


def part1(program):
    return sum(
        (COLORS.index(b) - COLORS.index(a)) % 6 or 6
        for a, b in pairwise("r" + program)
    )


def part2(program):
    return 6 * len(program) - max(GREEDY_ORDER.index(c) for c in program)


if __name__ == "__main__":
    script = Path(__file__)
    path = script.parent.parent / "inputs" / f"{script.stem}.txt"
    program = path.read_text().strip()

    print("Part 1:", part1(program))
    print("Part 2:", part2(program))