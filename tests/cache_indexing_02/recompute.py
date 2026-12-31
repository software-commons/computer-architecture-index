"""Independent, finite, static placement check. Python 3.10+ standard library.

Run python -B recompute.py to print the canonical JSON result or pass a path
to write that result. Pass --check PATH to byte-compare an existing report.
No simulator invocation, traces, replacement policy or upstream code needed.
"""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path


LINES = range(16)
SLOTS = range(8)
MASKS = range(1 << len(LINES))
CATEGORIES = ("neither", "conventional_only", "skew_only", "both")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def mapping():
    # A two-bit field 00, 01, 10, 11 maps respectively to 00, 10, 11, 01.
    trans = (0, 2, 3, 1)
    pairs = {}
    for byte in range(128):
        line, offset = divmod(byte, 8)
        y, x = divmod(line, 4)
        # The bit transform is XOR-linear. Compute it once on the difference.
        change = trans[x ^ y]
        pair = (y ^ change, x ^ change)
        # Cross-check via direct per-bit output equations. Let bits 3..6 of
        # the byte address be a,b,c,d in ascending order of significance.
        a, b, c, d = ((byte >> k) & 1 for k in range(3, 7))
        direct = (2 * (a ^ b ^ c) + (b ^ c ^ d),
                  2 * (a ^ c ^ d) + (a ^ b ^ d))
        require(pair == direct, ("field transform", byte))
        require((pair[0] == pair[1]) == (x == y), ("equal sets", byte))
        if offset == 0:
            pairs[line] = pair
        require(pairs[line] == pair, ("offset invariance", byte))
    require(len(set(pairs.values())) == 16, "ordered pair bijection")
    return [(line % 4, line % 4) for line in LINES], list(pairs.values())


def members(mask):
    return [i for i in LINES if mask & (1 << i)]


def slot_placements(slot_masks, order):
    # Process each physical slot once. It can be left empty or hold any
    # previously absent incident line. Add counts from disjoint choices.
    hist = {0: 1}
    for slot in order:
        options = [1 << i for i in LINES if slot_masks[i] & (1 << slot)]
        nxt = hist.copy()
        for held, count in hist.items():
            for bit in options:
                if not held & bit:
                    target = held | bit
                    nxt[target] = nxt.get(target, 0) + count
        hist = nxt
    return hist


def analyze(pairs):
    # Slot i denotes (way 0, set i) for i < 4 and (way 1, set i-4) otherwise.
    slots = [(1 << left) | (1 << (right + 4)) for left, right in pairs]
    counts = slot_placements(slots, SLOTS)
    require(counts == slot_placements(slots, reversed(SLOTS)), "slot order")
    # Independently test every subset for shortage of reachable slots.
    # Propagate shortages to supersets, one line bit at a time. This detects
    # a deficient proper subset even if the whole set has enough neighbors.
    unions = [0] * len(MASKS)
    shortage = bytearray(len(MASKS))
    for m in MASKS[1:]:
        bit = m & -m
        unions[m] = unions[m ^ bit] | slots[bit.bit_length() - 1]
        shortage[m] = unions[m].bit_count() < m.bit_count()
    failures = shortage.copy()
    for i in LINES:
        bit = 1 << i
        for m in MASKS:
            if m & bit:
                failures[m] |= failures[m ^ bit]
    require(all((m in counts) == (not failures[m]) for m in MASKS), "shortage test")
    require(all(m.bit_count() <= len(SLOTS) for m in counts), "slot limit")
    hidden = [m for m in MASKS if failures[m] and not shortage[m]]
    summary = dict(
        feasible=len(counts),
        placements_across_feasible_subsets=sum(counts.values()),
        infeasible_with_sufficient_total_neighbors=len(hidden),
        first_such_example=members(min(hidden, key=lambda m: (m.bit_count(), m))) if hidden else None,
    )
    return counts, summary


def report():
    ordinary, skew = mapping()
    conv_counts, conventional_summary = analyze(ordinary)
    skew_counts, skew_summary = analyze(skew)
    # Four independent conventional sets. Each allows zero, one or two
    # lines among four possible lines, hence 1+4+6 choices per set.
    require(len(conv_counts) == (1 + 4 + math.comb(4, 2)) ** 4, "conventional product")
    require(all((m in conv_counts) == all((m & (0x1111 << j)).bit_count() <= 2
                                         for j in range(4)) for m in MASKS), "set occupancy")
    status = bytes((m in conv_counts) + 2 * (m in skew_counts) for m in MASKS)
    rows = [dict.fromkeys(CATEGORIES, 0) for _ in range(17)]
    for m, code in enumerate(status):
        rows[m.bit_count()][CATEGORIES[code]] += 1
    require(all(sum(row.values()) == math.comb(16, n) for n, row in enumerate(rows)), "row totals")
    witnesses = {}
    for code, name in enumerate(CATEGORIES):
        minimum = min((m for m in MASKS if status[m] == code), key=lambda m: (m.bit_count(), m))
        witnesses[name] = members(minimum)
    return {
        "scheme": "bit i selects line i, set pairs in way order, rows by subset size 0 through 16",
        "conventional": conventional_summary,
        "skew": skew_summary,
        "skew_pairs": skew,
        "equal_set_numbers": [i for i, (p, q) in enumerate(skew) if p == q],
        "rows": rows,
        "totals": {category: status.count(code) for code, category in enumerate(CATEGORIES)},
        "smallest_examples_by_size_then_mask": witnesses,
        "classification_sha256": hashlib.sha256(status).hexdigest(),
        "classification_encoding": "one byte per mask 0..65535, conventional feasible bit 0, skew feasible bit 1",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, nargs="?")
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    output = (json.dumps(report(), indent=2, sort_keys=True) + "\n").encode("utf-8")
    if args.check:
        require(output == args.check.read_bytes(), "report mismatch")
        print(hashlib.sha256(output).hexdigest())
    elif args.path:
        args.path.write_bytes(output)
    else:
        sys.stdout.buffer.write(output)
