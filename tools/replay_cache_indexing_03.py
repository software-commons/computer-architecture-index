"""Check the fixed-state arithmetic in cache-indexing-03 using local records only."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ART = Path("sces/artifacts/cache-indexing-03")
REPORT = ART / "review-calculations.json"
CLAIM = "gem5-tagged-lookup"
SOURCES = ("index-base-hh", "index-intmath-hh", "tag-base-cc", "tag-base-hh",
           "tag-base-sa-cc", "tag-base-sa-hh", "tag-cache-blk-hh", "tag-config",
           "tag-types-hh", "tagged-entry-hh")
INPUT_SHA256 = "8194b5a1c95eb0390fa80abfe667e3ed7e48e6f80591f148f1eaf1d345d8d21a"
BITS = (False, True)
KEYS = tuple(product(range(128), BITS))
EMPTY = (False, 0, False)


def record(kind, name):
    return Path("sces/records") / kind / f"{name}--1.json"


def inputs():
    yield record("claim", CLAIM)
    for label in ("research", "review"):
        yield record("verification", f"{CLAIM}-{label}")
        yield ART / f"{label}.jsonl"
    for name in SOURCES:
        yield record("source", f"gem5-{name}")
        yield record("dependency", f"{CLAIM}-{name}")
    yield ART / "passages.json"
    yield ART / "review-context.json"
    yield REPORT


def checked_report(root):
    # Bind only these historical inputs. Hash the sorted sha256sum lines with LF.
    data = {p: (root / p).read_bytes() for p in sorted(inputs(), key=Path.as_posix)}
    manifest = "".join(f"{sha256(raw).hexdigest()}  {p.as_posix()}\n" for p, raw in data.items())
    if sha256(manifest.encode("ascii")).hexdigest() != INPUT_SHA256:
        raise ValueError("Study 03 input changed")
    return json.loads(data[REPORT])


def lookup(byte, flag, rows):
    """Return the row, extracted tag and first matching way in a stipulated table."""
    if type(byte) is not int or not 0 <= byte < 128 or type(flag) is not bool:
        raise ValueError("Expected byte address 0..127 and Boolean query flag")
    if len(rows) != 4 or any(len(pair) != 2 for pair in rows):
        raise ValueError("Expected four rows of two ways")
    for pair in rows:
        for valid, stored, bit in pair:
            if (type(valid) is not bool or type(bit) is not bool or
                    type(stored) is not int or not 0 <= stored <= 4):
                raise ValueError("Expected Boolean validity, stored tag 0..4 and Boolean flag")
    row = (byte >> 3) & 3
    tag = byte >> 5
    for way, (valid, stored, bit) in enumerate(rows[row]):
        if valid and stored == tag and bit == flag:
            return row, tag, way
    return row, tag, None


def census():
    """Classify ordered keys, then populate just one designated row at a time."""
    pairs = Counter()
    for (a, left), (b, right) in product(KEYS, repeat=2):
        if (a // 8) % 4 != (b // 8) % 4:
            pairs["different_rows"] += 1
        elif a // 32 != b // 32:
            pairs["same_row_different_tag"] += 1
        elif left != right:
            pairs["same_row_and_tag_different_bit"] += 1
        else:
            pairs["same_key_after_removing_offset"] += 1

    labels = [EMPTY, *product((True,), range(4), BITS)]
    patterns = [*permutations(labels, 2), (EMPTY, EMPTY)]
    results = Counter()
    for designated, pair in product(range(4), patterns):
        rows = [(EMPTY, EMPTY)] * 4
        rows[designated] = pair
        # Index the live entries directly by whole line and flag.
        occupied = {(4 * tag + designated, bit): way
                    for way, (valid, tag, bit) in enumerate(pair) if valid}
        for byte, flag in KEYS:
            row, tag, way = lookup(byte, flag, rows)
            if (4 * tag + row, way) != (byte // 8, occupied.get((byte // 8, flag))):
                raise ValueError(("Designated row", designated, pair, byte, flag))
            results["none" if way is None else f"way_{way}"] += 1
    return dict(keys=len(KEYS), ordered_query_pairs=pairs.total(), pairs=dict(pairs),
                designated_rows=4, ordered_distinct_live_row_patterns=len(patterns),
                row_queries=results.total(), results=dict(results))


def standalone():
    """Allow stale labels, duplicates and stored tag 4 in the queried row."""
    entries = tuple(product(BITS, range(5), BITS))
    counts, differences = Counter(), Counter()
    for (byte, flag), pair in product(KEYS, product(entries, repeat=2)):
        # The pair is available whichever row is selected. Check row separately.
        row, tag, way = lookup(byte, flag, (pair,) * 4)
        expected_tag, expected_row = divmod(byte // 8, 4)
        matches = []
        for index, (valid, stored, bit) in enumerate(pair):
            start = 32 * stored + 8 * expected_row
            if valid and bit == flag and start <= byte < start + 8:
                matches.append(index)
        if (row, tag, way) != (expected_row, expected_tag, min(matches, default=None)):
            raise ValueError(("Resident interval", byte, flag, pair))
        counts["queries"] += 1
        counts[{None: "miss", 0: "first", 1: "second"}[way]] += 1
        counts["both"] += len(matches) == 2

        # A changed row or extracted tag alone already constitutes disagreement.
        differences["flag_in_row"] += (row ^ flag) != row
        differences["changed_extractor"] += (byte >> 4) != tag
        differences["reversed"] += max(matches, default=None) != way
        alternatives = {
            "ignore_valid": [t == tag and b == flag for v, t, b in pair],
            "ignore_tag": [v and b == flag for v, t, b in pair],
            "ignore_flag": [v and t == tag for v, t, b in pair],
            "narrow": [v and (t & 3) == tag and b == flag for v, t, b in pair],
        }
        for rule, mask in alternatives.items():
            differences[rule] += (mask.index(True) if any(mask) else None) != way
    return dict(counts), dict(differences)


def replay(root=ROOT):
    report = checked_report(root)
    designated = census()
    counts, changes = standalone()
    if designated != report["comparison"]["census"]:
        raise ValueError("Designated-row census differs")
    if counts != report["standalone"]["counts"]:
        raise ValueError("Independent query counts differ")
    if changes != report["standalone"]["variant_differences_in_row_tag_or_return"]:
        raise ValueError("Altered-rule counts differ")
    return designated, counts


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    original, independent = replay()
    results = original["results"]
    print(f"Study 03 static lookup arithmetic passed for {original['ordered_query_pairs']:,} ordered pairs.")
    print(f"{original['row_queries']:,} designated-row queries returned way 0 {results['way_0']:,} times, "
          f"way 1 {results['way_1']:,} times and no match {results['none']:,} times.")
    print(f"{independent['queries']:,} independent queries returned way 0 {independent['first']:,} times "
          f"(including {independent['both']:,} ties), way 1 {independent['second']:,} times "
          f"and no match {independent['miss']:,} times.")
