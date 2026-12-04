from pathlib import Path


def min_period(barcode):
    for p in range(1, len(barcode) + 1):
        pattern = ["?"] * p

        for i, color in enumerate(barcode):
            if color == "?":
                continue

            slot = i % p

            if pattern[slot] not in ("?", color):
                break

            pattern[slot] = color
        else:
            return p


def part1(barcodes):
    return sum(map(min_period, barcodes))


def part2(barcodes):
    return min_period("".join(barcodes))


if __name__ == "__main__":
    script = Path(__file__)
    barcodes = (
        script.parent.parent / "inputs" / f"{script.stem}.txt"
    ).read_text().splitlines()

    print("Part 1:", part1(barcodes))
    print("Part 2:", part2(barcodes))