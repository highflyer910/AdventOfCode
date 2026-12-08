from collections import defaultdict
from fractions import Fraction
from pathlib import Path


def parse(lines):
    equations = []

    for line in lines:
        if not line.strip():
            continue

        name, _, *args = line.split()
        coeffs = defaultdict(int)
        coeffs[name] = 1

        if args[0] == "at":
            x, y = map(int, args[1].split(","))

        elif args[0] == "between":
            # C = (A + B) / 2 -> 2C - A - B = 0
            coeffs[name] = 2
            coeffs[args[1]] -= 1
            coeffs[args[3]] -= 1
            x, y = 0, 0

        else:
            # B = A + offset -> B - A = offset
            coeffs[args[2]] -= 1
            x, y = map(int, args[0].split(","))

        equations.append((
            {k: v for k, v in coeffs.items() if v},
            (x, y)
        ))

    return equations


def solve_forward(lines, target="SHOVEL"):
    """Resolve locations using forward deduction only."""
    known = {}
    pending = []

    for line in lines:
        if not line.strip():
            continue

        name, _, *args = line.split()

        if args[0] == "at":
            known[name] = tuple(
                map(Fraction, args[1].split(","))
            )
        else:
            pending.append((name, args))

    while target not in known:
        remaining = []

        for name, args in pending:
            if args[0] == "between":
                a, b = args[1], args[3]

                if a not in known or b not in known:
                    remaining.append((name, args))
                    continue

                known[name] = tuple(
                    (x + y) / 2
                    for x, y in zip(known[a], known[b])
                )

            else:
                source = args[2]

                if source not in known:
                    remaining.append((name, args))
                    continue

                offset = map(Fraction, args[0].split(","))
                known[name] = tuple(
                    x + d for x, d in zip(known[source], offset)
                )

        if len(remaining) == len(pending):
            raise ValueError(
                f"Cannot resolve {target} using forward deduction"
            )

        pending = remaining

    return known[target]


def eliminate(row, pivot, factor):
    """Subtract a scaled pivot row, removing zero entries."""
    for j, value in pivot.items():
        result = row.get(j, 0) - factor * value

        if result:
            row[j] = result
        else:
            row.pop(j, None)


def solve(equations):
    """Solve linear constraints using sparse Gaussian elimination.

    Forward and simple reverse deduction cannot resolve X
    in this input, so we solve the equations simultaneously.
    """
    names = sorted({
        name
        for coeffs, _ in equations
        for name in coeffs
    })

    indices = {name: i for i, name in enumerate(names)}
    n = len(names)
    pivots = {}

    # Sparse augmented matrix:
    # columns 0..n-1 represent location variables,
    # column n is the x RHS, column n+1 is the y RHS.

    # Forward elimination: build row echelon form.
    for coeffs, (x, y) in equations:
        row = {
            indices[name]: Fraction(value)
            for name, value in coeffs.items()
        }

        if x:
            row[n] = Fraction(x)
        if y:
            row[n + 1] = Fraction(y)

        while row and min(row) < n:
            k = min(row)
            factor = row[k]

            if k not in pivots:
                # Normalize the pivot coefficient to 1.
                pivots[k] = {
                    j: value / factor
                    for j, value in row.items()
                }
                break

            eliminate(row, pivots[k], factor)

        else:
            if row:
                raise ValueError("Inconsistent equations")

    # Backward elimination: clear remaining pivot columns.
    for k in sorted(pivots, reverse=True):
        row = pivots[k]

        for j in sorted((row.keys() & pivots.keys()) - {k}):
            eliminate(row, pivots[j], row[j])

    # A location is uniquely determined only if its row
    # contains no other variable coefficients.
    return {
        names[k]: (
            row.get(n, 0),
            row.get(n + 1, 0)
        )
        for k, row in pivots.items()
        if all(j == k or j >= n for j in row)
    }


def coordinates(positions, target):
    if target not in positions:
        raise ValueError(
            f"{target} is missing or not uniquely determined"
        )

    return positions[target]


def format_position(position):
    return ",".join(map(str, position))


if __name__ == "__main__":
    script = Path(__file__)
    lines = (
        script.parent.parent / "inputs" / f"{script.stem}.txt"
    ).read_text().splitlines()

    positions = solve(parse(lines))

    part1 = coordinates(positions, "SHOVEL")
    part2 = coordinates(positions, "X")

    # Cross-check Part One with the simpler approach.
    assert solve_forward(lines) == part1

    print("Part 1:", format_position(part1))
    print("Part 2:", format_position(part2))