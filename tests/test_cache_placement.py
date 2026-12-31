"""Independent counting and adverse controls for the small placement model."""
from math import comb
import unittest

from research.cache_example.placement import candidates, census, explain, feasible


def by_field(line, layout):
    # Work directly on two-bit fields, independent of the model's lookup table.
    def transform(field):
        top, bottom = divmod(field, 2)
        return 2 * (top ^ bottom) + top

    x, y = line & 3, line >> 2
    if layout == "row":
        return ((x, 0), (x, 1))
    mixed = transform(x) ^ transform(y)
    return ((mixed ^ y, 0), (mixed ^ x, 1))


def shortage_free(layout):
    # A subset with too few slots rules out every superset. Check that the
    # constructive enumeration covers every subset that survives this test.
    pairs = [set(by_field(line, layout)) for line in range(16)]
    bad = set()
    good = {0}
    for mask in range(1, 1 << 16):
        lines = [i for i in range(16) if mask & (1 << i)]
        if any(mask ^ (1 << i) in bad for i in lines):
            bad.add(mask)
        elif len(set().union(*(pairs[i] for i in lines))) < len(lines):
            bad.add(mask)
        else:
            good.add(mask)
    return good


class Placement(unittest.TestCase):
    def test_two_bit_fields(self):
        for address in range(128):
            for layout in ("row", "skew"):
                self.assertEqual(candidates(address // 8, layout), by_field(address >> 3, layout))
        self.assertEqual(candidates(0, "skew"), ((0, 0), (0, 1)))
        self.assertEqual(candidates(1, "skew"), ((2, 0), (3, 1)))
        same_row = [i for i in range(16) if len({s for s, _ in candidates(i, "skew")}) == 1]
        self.assertEqual(same_row, [0, 5, 10, 15])

    def test_changed_line(self):
        for second, fits, blocked, shortage in [
            (1, "row", "skew", [0, 1, 6, 7, 8, 14]),
            (4, "skew", "row", [0, 4, 8]),
        ]:
            lines = [0, second, 6, 7, 8, 14]
            assignment = explain(lines, fits)["placement"]
            self.assertEqual(lines, [line for line, _ in assignment])
            self.assertEqual(len({slot for _, slot in assignment}), 6)
            for line, slot in assignment:
                self.assertIn(slot, by_field(line, fits))
            failure = explain(lines, blocked)
            self.assertEqual(failure["blocked"], shortage)
            expected = {slot for line in shortage for slot in by_field(line, blocked)}
            self.assertEqual(failure["slots"], sorted(expected))
            self.assertLess(len(expected), len(shortage))
            for layout in ("row", "skew"):
                self.assertEqual(explain(reversed(lines * 2), layout), explain(lines, layout))

    def test_small_requests_and_boundaries(self):
        for layout in ("row", "skew"):
            self.assertEqual(explain([], layout), {"placement": []})
            self.assertIn("placement", explain([0, 4], layout))
            self.assertIn("blocked", explain(range(9), layout))
            for line in (-1, True, 1.0, None, 16):
                with self.assertRaises(ValueError):
                    explain([line], layout)
        with self.assertRaises(ValueError):
            explain([], "other")

    def test_every_subset(self):
        for layout in ("row", "skew"):
            self.assertEqual(feasible(layout), shortage_free(layout))
        table = census()
        self.assertEqual(list(map(sum, table)), [comb(16, k) for k in range(17)])
        self.assertEqual(list(map(sum, zip(*table))), [13525, 1116, 20434, 30461])
        self.assertEqual(table[6], [4272, 48, 3688, 0])
        self.assertEqual([row[1] for row in table[:6]], [0] * 6)
        self.assertEqual([row[2] for row in table[:4]], [0, 0, 0, 16])
