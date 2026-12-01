from collections import Counter
from heapq import nlargest, nsmallest
from math import prod
from pathlib import Path


def solve(counts, n=3, most=True):
    select = nlargest if most else nsmallest
    return prod(select(n, counts, key=counts.get))


if __name__ == "__main__":
    script = Path(__file__)
    text = (script.parent.parent / "inputs" / f"{script.stem}.txt").read_text()
    counts = Counter(map(int, text.split()))

    print("Part 1:", solve(counts))
    print("Part 2:", solve(counts, most=False))