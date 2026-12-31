"""Replay the integer checks from cache-indexing-01, using local records only."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CALCULATIONS = ROOT / "sces/artifacts/cache-indexing-01/review-calculations.json"
EXPECTED = "258ccc660d6c7e1a2182d9d8da84b5b6d67ed86214d0248ce9dd13c90584ad21"


def require(flag, message="Arithmetic mismatch"):
    if not flag:
        raise ValueError(message)


def encode(item):
    return (json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")


def recompute():
    entries = [1, 2, 8, 32, 64]
    ways = [1, 2, 3, 4, 7]
    counts = [1, 2, 4, 8, 16]
    score = dict(configurations=0, positions=0, addresses=0)
    position_hash = sha256()
    address_hash = sha256()
    # Compare the shift and mask with division within a whole set period.
    for entry, assoc, count in product(entries, ways, counts):
        capacity = entry * assoc * count
        shift = entry.bit_length() - 1
        n = (capacity // entry) // assoc
        require(n == count == capacity // (entry * assoc))
        score["configurations"] += 1
        slab = [[] for _ in range(count)]
        for slot in range(count * assoc):
            row, col = divmod(slot, assoc)
            require(col == len(slab[row]))
            slab[row].append(slot)
            score["positions"] += 1
            position_hash.update(encode([entry, assoc, count, slot, row, col]))
        for row, slots in enumerate(slab):
            require(slots == list(range(row * assoc, (row + 1) * assoc)))
        for address in range(2 * entry * count + 1):
            row = (address >> shift) & (n - 1)
            expected = address % (entry * count) // entry
            require(expected == row)
            require(slab[row] == [expected * assoc + column for column in range(assoc)])
            address_hash.update(encode([entry, assoc, count, address, row, slab[row]]))
            score["addresses"] += 1

    # Hold capacity constant in the three-way and six-way comparison.
    samples = []
    for capacity, entry, assoc, addresses in [
        (24, 8, 3, [0, 7, 8]),
        (32, 8, 1, [0, 7, 8, 31, 32]),
        (96, 8, 3, [0, 7, 8, 31, 32]),
        (96, 8, 6, [0, 7, 8, 31, 32]),
        (32, 1, 4, [0, 3, 7, 8]),
    ]:
        count = (capacity // entry) // assoc
        rows = [a % (count * entry) // entry for a in addresses]
        require(rows == [(a >> (entry.bit_length() - 1)) & (count - 1) for a in addresses])
        samples.append(dict(capacity=capacity, entry=entry, ways=assoc, sets=count,
                            addresses=addresses, selected_rows=rows,
                            last_row_slots=[s for s in range(capacity // entry) if s // assoc == rows[-1]]))

    # These arithmetic controls deliberately violate the stated conditions.
    invalid = []
    for entry, n, a in [(3, 4, 2), (8, 3, 8)]:
        masked = (a >> (entry.bit_length() - 1)) & (n - 1)
        mod = a % (entry * n) // entry
        require(masked != mod)
        invalid.append(dict(entry=entry, sets=n, address=a, mask_result=masked, periodic_result=mod))
    return dict(
        inputs=dict(entry_bytes=entries, ways=ways, set_count=counts),
        checked=score,
        mismatches_in_grid=0,
        position_sha256=position_hash.hexdigest(),
        address_sha256=address_hash.hexdigest(),
        examples=samples,
        out_of_scope=invalid,
    )


def main():
    raw = CALCULATIONS.read_bytes()
    require(sha256(raw).hexdigest() == EXPECTED, "Review artifact changed")
    record = json.loads(raw)
    wanted = record["input_record_sha256"]
    actual = {}
    for kind in ("claim", "source", "dependency"):
        for path in (ROOT / "sces/records" / kind).glob("*.json"):
            if path.name in wanted:
                require(path.name not in actual, "Ambiguous input")
                actual[path.name] = sha256(path.read_bytes()).hexdigest()
    require(actual == wanted, "Review input missing or changed")
    replay = recompute()
    for key, result in replay.items():
        require(result == record[key], f"Review calculation differs for {key}")
    print("Arithmetic replay passed", replay["checked"])


if __name__ == "__main__":
    main()
