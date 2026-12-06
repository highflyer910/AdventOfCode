from pathlib import Path


def press(n, button):
    if button == "oct":
        return int(format(n, "o"))

    if button == "bksp":
        return n // 10

    if button.startswith("*"):
        return n * int(button[1:])

    if button.startswith("/"):
        return n // int(button[1:])

    if "->" in button:
        a, b = button.split("->")
        return int(str(n).replace(a, b))

    return int(str(n) + button)


def solve(buttons, steps=None, limit=None):
    seen = {0}
    frontier = {0}
    depth = 0

    while frontier and (steps is None or depth < steps):
        frontier = {
            press(n, button)
            for n in frontier
            for button in buttons
        } - seen

        if limit is not None:
            frontier = {n for n in frontier if n <= limit}

        seen.update(frontier)
        depth += 1

    return sum(seen)


if __name__ == "__main__":
    script = Path(__file__)
    text = (
        script.parent.parent / "inputs" / f"{script.stem}.txt"
    ).read_text()

    buttons = [b.strip("[]") for b in text.split()]

    print("Part 1:", solve(buttons, steps=3))
    print("Part 2:", solve(buttons, limit=9999))