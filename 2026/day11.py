import re
from pathlib import Path

PATTERN = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc ([<>]) (-?\d+))?"
)


def parse_input(text):
    instructions = []

    for line in text.splitlines():
        if not line.strip():
            continue

        match = PATTERN.fullmatch(line.strip())

        if not match:
            raise ValueError(f"Invalid instruction: {line}")

        add, subtract, condition, threshold = match.groups()

        operation = "+" if add is not None else "-"
        value = int(add if add is not None else subtract)
        threshold = int(threshold) if threshold is not None else None

        instructions.append(
            (operation, value, condition, threshold)
        )

    return instructions


def condition_met(acc, condition, threshold):
    if condition == "<":
        return acc < threshold

    if condition == ">":
        return acc > threshold

    return True


def execute(instructions, acc):
    for operation, value, condition, threshold in instructions:
        if condition_met(acc, condition, threshold):
            if operation == "+":
                acc += value
            else:
                acc = value - acc

    return acc


def merge_intervals(intervals):
    """Merge overlapping and adjacent integer intervals."""
    merged = []

    for lo, hi in sorted(intervals):
        if merged and lo <= merged[-1][1] + 1:
            prev_lo, prev_hi = merged[-1]
            merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))

    return merged


def reverse_execute(instructions, target):
    intervals = [(target, target)]

    for operation, value, condition, threshold in reversed(instructions):
        predecessors = []

        for lo, hi in intervals:
            # Case 1: The instruction was executed.
            if operation == "+":
                a, b = lo - value, hi - value
            else:
                a, b = value - hi, value - lo

            # Restrict predecessors to the true condition.
            if condition == "<":
                b = min(b, threshold - 1)
            elif condition == ">":
                a = max(a, threshold + 1)

            if a <= b:
                predecessors.append((a, b))

            # Case 2: The instruction was skipped
            if condition == "<":
                a, b = max(lo, threshold), hi
            elif condition == ">":
                a, b = lo, min(hi, threshold)
            else:
                continue

            if a <= b:
                predecessors.append((a, b))

        intervals = merge_intervals(predecessors)

    return intervals


def part1(instructions):
    return execute(instructions, 2026)


def part2(instructions):
    intervals = reverse_execute(instructions, 2026)

    return sum(hi - lo + 1 for lo, hi in intervals)


if __name__ == "__main__":
    path = Path("inputs/day11.txt")
    instructions = parse_input(path.read_text())

    print("Part 1:", part1(instructions))
    print("Part 2:", part2(instructions))