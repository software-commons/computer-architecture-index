"""Synthetic, unqualified cache lesson using invented line numbers."""

import argparse
from typing import NamedTuple


class Pressure(NamedTuple):
    set_id: int
    distinct: int
    overfull: bool


class Step(NamedTuple):
    line: int
    set_id: int
    result: str
    evicted: int | None
    reference_hit: bool
    reference_evicted: int | None


def _set_count(lines, capacity, ways):
    if type(capacity) is not int or not 1 <= capacity <= 64:
        raise ValueError("capacity must be an integer from 1 to 64")
    if type(ways) is not int or ways < 1 or capacity % ways:
        raise ValueError("ways must be a positive integer dividing capacity")
    if not isinstance(lines, (list, tuple)) or len(lines) > 64:
        raise ValueError("supply a list or tuple of at most 64 line numbers")
    if any(type(line) is not int or not 0 <= line <= 255 for line in lines):
        raise ValueError("line numbers must be integers from 0 to 255")
    return capacity // ways


def pressure(lines, *, capacity, ways) -> list[Pressure]:
    """Count distinct lines needed simultaneously, independently in each set."""
    counts = [0] * _set_count(lines, capacity, ways)
    for line in set(lines):
        counts[line % len(counts)] += 1
    return [Pressure(i, n, n > ways) for i, n in enumerate(counts)]


def _touch(residents, line, limit):
    """Keep the least recently used line first and the newest last."""
    hit = line in residents
    evicted = None
    if hit:
        residents.remove(line)
    elif len(residents) == limit:
        evicted = residents.pop(0)
    residents.append(line)
    return hit, evicted


def trace(lines, *, capacity, ways) -> list[Step]:
    """Replay both empty caches in lockstep. Classify partitioned misses only."""
    sets = [[] for _ in range(_set_count(lines, capacity, ways))]
    reference = []
    seen = set()
    steps = []
    for line in lines:
        index = line % len(sets)
        hit, evicted = _touch(sets[index], line, ways)
        ref_hit, ref_evicted = _touch(reference, line, capacity)
        if hit:
            result = "hit"
        elif line not in seen:
            result = "compulsory"
        elif ref_hit:
            result = "conflict"
        else:
            result = "capacity"
        seen.add(line)
        steps.append(Step(line, index, result, evicted, ref_hit, ref_evicted))
    return steps


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("active", "trace"),
                        help="simultaneous demand or ordered accesses")
    parser.add_argument("capacity", type=int, help="total line slots (1 to 64)")
    parser.add_argument("ways", type=int, help="slots per set, must divide capacity")
    parser.add_argument("lines", type=int, nargs="*", help="up to 64 labels (0 to 255)")
    args = parser.parse_args(argv)
    simulate = pressure if args.mode == "active" else trace
    try:
        rows = simulate(args.lines, capacity=args.capacity, ways=args.ways)
    except ValueError as exc:
        parser.error(str(exc))

    print(f"Synthetic, unqualified | {args.capacity} slots | {args.ways} ways")
    if args.mode == "active":
        print("set  distinct  demand")
        for row in rows:
            state = "overfull" if row.overfull else "fits"
            print(f"{row.set_id:3}  {row.distinct:8}  {state}")
    else:
        print("line  set  result      evicted  reference  ref-evicted")
        for row in rows:
            victim = "-" if row.evicted is None else row.evicted
            ref_victim = "-" if row.reference_evicted is None else row.reference_evicted
            ref = "hit" if row.reference_hit else "miss"
            print(f"{row.line:4}  {row.set_id:3}  {row.result:10}  {victim:>7}  {ref:9}  {ref_victim:>11}")


if __name__ == "__main__":
    main()
