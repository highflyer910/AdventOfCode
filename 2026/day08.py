from math import isqrt
from pathlib import Path

SHIFT = 10**14


def parse(lines):
    params = dict(
        line.split(": ", 1)
        for line in lines
        if line.strip()
    )

    return (
        params["Seed"],
        int(params["Password start"]),
        int(params["Password length"]),
    )


def part1(seed, start, length):
    """Extend the string directly until the password is available."""
    text = seed
    end = start - 1 + length
    n = 1

    while len(text) < end:
        text += text[n - 1:2 * n - 1][::-1]
        n += 1

    return text[start - 1:end]


def char_at(seed, i):
    """Trace a zero-based character index back to the seed."""
    s = len(seed)

    while i >= s:
        n = (1 + isqrt(8 * (i - s) + 1)) // 2

        block_start = s + n * (n - 1) // 2
        offset = i - block_start

        i = 2 * n - 2 - offset

    return seed[i]


def password(seed, start, length):
    """Extract the password without generating the full string."""
    return "".join(
        char_at(seed, i)
        for i in range(start - 1, start - 1 + length)
    )


def part2(seed, start, length):
    return password(seed, start + SHIFT, length)


if __name__ == "__main__":
    script = Path(__file__)
    lines = (
        script.parent.parent / "inputs" / f"{script.stem}.txt"
    ).read_text().splitlines()

    seed, start, length = parse(lines)

    result1 = part1(seed, start, length)

    assert result1 == password(seed, start, length)

    print("Part 1:", result1)
    print("Part 2:", part2(seed, start, length))