"""Static placement puzzle for 16 lines in an invented eight-slot cache."""
import argparse
from itertools import combinations, product


LINES = range(16)
SLOTS = tuple((row, way) for row in range(4) for way in range(2))
LAYOUTS = ("row", "skew")


def candidates(line, layout):
    """Return both (set, way) choices for a line number, not a byte address."""
    if type(line) is not int or line not in LINES:
        raise ValueError("Use integer line numbers from 0 through 15")
    high, low = divmod(line, 4)
    if layout == "row":
        return ((low, 0), (low, 1))
    if layout == "skew":
        # Two-bit truth table, indexed by the XOR of the two fields.
        common = (0, 2, 3, 1)[high ^ low]
        return ((common ^ high, 0), (common ^ low, 1))
    raise ValueError("Unknown layout")


def explain(lines, layout):
    """Return a legal assignment or a subset that needs more slots than it has."""
    if layout not in LAYOUTS:
        raise ValueError("Unknown layout")
    choices = {}
    for line in lines:
        choices[line] = candidates(line, layout)
    ordered = sorted(choices)
    if len(ordered) <= len(SLOTS):
        for assignment in product(*(choices[line] for line in ordered)):
            if len(set(assignment)) == len(ordered):
                return {"placement": list(zip(ordered, assignment))}
    for count in range(1, len(ordered) + 1):
        for subset in combinations(ordered, count):
            slots = {slot for line in subset for slot in choices[line]}
            if len(slots) < count:
                return {"blocked": list(subset), "slots": sorted(slots)}
    raise RuntimeError("No placement or shortage witness found")


def feasible(layout):
    """Enumerate subsets with a placement by adding at most one line per slot."""
    masks = {0}
    for slot in SLOTS:
        eligible = [1 << line for line in LINES if slot in candidates(line, layout)]
        # Read only the previous frontier. Reusing the slot would overcount.
        masks |= {mask | bit for mask in masks for bit in eligible if not mask & bit}
    return masks


def census():
    row, skew = map(feasible, LAYOUTS)
    counts = [[0] * 4 for _ in range(len(LINES) + 1)]
    for mask in range(1 << len(LINES)):
        # Column order is both, row only, skew only, neither.
        column = 2 * (mask not in row) + (mask not in skew)
        counts[mask.bit_count()][column] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lines", type=int, nargs="*", help="simultaneously requested lines, 0 to 15")
    parser.add_argument("--census", action="store_true", help="classify all subsets")
    args = parser.parse_args()
    if args.census:
        if args.lines:
            parser.error("Omit line numbers with --census")
        print("lines   both   row-only   skew-only   neither")
        for size, (both, row, skew, neither) in enumerate(census()):
            print(f"{size:5} {both:6} {row:10} {skew:11} {neither:9}")
        return
    if any(line not in LINES for line in args.lines):
        parser.error("Use integer line numbers from 0 through 15")
    print("Static placement only. Each slot is (set, way).")
    for layout in LAYOUTS:
        print(layout)
        result = explain(args.lines, layout)
        if "placement" in result:
            print("  fits", result["placement"])
        else:
            print("  blocked lines", result["blocked"], "share only", result["slots"])


if __name__ == "__main__":
    main()
