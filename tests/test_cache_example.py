"""Checks for the synthetic cache lesson and its four-way fixture boundary."""

import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from commons_engine import Engine, parse
from research.cache_example.model import Pressure, Step, main, pressure, trace


class CacheExampleTests(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(pressure([0, 0, 2, 1, 3], capacity=4, ways=2),
                         [Pressure(0, 2, False), Pressure(1, 2, False)])
        self.assertEqual(pressure([0, 2, 4, 1], capacity=4, ways=2),
                         [Pressure(0, 3, True), Pressure(1, 1, False)])
        self.assertEqual(pressure([], capacity=1, ways=1), [Pressure(0, 0, False)])
        self.assertEqual(trace([], capacity=1, ways=1), [])

    def test_fixture_receives_each_set_separately(self):
        path = Path(__file__).resolve().parents[1] / "fixtures/overfill-set/knowledge.json"
        engine = Engine(parse(path.read_bytes()))
        for n in (0, 3, 4, 5, 7):
            active = list(range(0, 2 * n, 2)) + [1, 1, 3, 5, 7]
            rows = pressure(active, capacity=8, ways=4)
            self.assertEqual([row.distinct for row in rows], [n, 4])
            for row in rows:
                result = engine.run("overfill-set", id="premise",
                                    sameSet=True, distinctLines=row.distinct)
                self.assertEqual(result["status"], "unqualified")
                self.assertIs(result["value"], row.overfull)
        disputed = engine.run("overfill-set", id="conflict", sameSet=True, distinctLines=5)
        self.assertEqual(disputed["status"], "conflicting")
        self.assertIsNone(disputed["value"])

    def test_eviction_precedes_possible_conflict(self):
        steps = trace([0, 2, 4, 0], capacity=4, ways=2)
        self.assertEqual(steps, [
            Step(0, 0, "compulsory", None, False, None),
            Step(2, 0, "compulsory", None, False, None),
            Step(4, 0, "compulsory", 0, False, None),
            Step(0, 0, "conflict", 2, True, None),
        ])
        self.assertEqual(trace([0, 2, 4, 4], capacity=4, ways=2)[-1].result, "hit")

    def test_same_lines_in_two_orders(self):
        conflict = trace([1, 0, 2, 3, 4, 0], capacity=4, ways=2)
        capacity = trace([0, 1, 2, 3, 4, 0], capacity=4, ways=2)
        self.assertEqual(conflict[-1], Step(0, 0, "conflict", 2, True, None))
        self.assertEqual(capacity[-1], Step(0, 0, "capacity", 2, False, 1))

    def test_partitioned_hit_despite_reference_miss(self):
        steps = trace([0, 2, 1, 3, 5, 0], capacity=4, ways=2)
        self.assertEqual(steps[-2], Step(5, 1, "compulsory", 1, False, 0))
        self.assertEqual(steps[-1], Step(0, 0, "hit", None, False, 2))

    def test_hits_refresh_recency(self):
        steps = trace([0, 2, 0, 4, 0], capacity=4, ways=2)
        self.assertEqual(steps[3].evicted, 2)
        self.assertEqual(steps[4].result, "hit")

    def test_fixed_capacity(self):
        results = [trace([0, 4, 0], capacity=4, ways=w)[-1].result for w in (1, 2, 4)]
        self.assertEqual(results, ["conflict", "hit", "hit"])
        for step in trace([0, 1, 2, 3, 0, 4, 1], capacity=4, ways=4):
            self.assertEqual(step.result == "hit", step.reference_hit)
            self.assertEqual(step.evicted, step.reference_evicted)

    def test_invalid_inputs(self):
        for run in (pressure, trace):
            for capacity, ways in [(0, 1), (65, 1), (True, 1), (4, 0), (4, -1),
                                   (4, 3), (4, 8), (4, 2.0), (4, True)]:
                with self.assertRaises(ValueError):
                    run([], capacity=capacity, ways=ways)
            for lines in (None, "0", {1}, [-1], [False], [0.0], [256], [0] * 65):
                with self.assertRaises(ValueError):
                    run(lines, capacity=4, ways=2)

    def test_cli(self):
        output = io.StringIO()
        with redirect_stdout(output):
            main(["trace", "4", "2", "0", "2", "4"])
        self.assertIn("Synthetic, unqualified", output.getvalue())
        self.assertEqual(output.getvalue().splitlines()[-1].split(),
                         ["4", "0", "compulsory", "0", "miss", "-"])
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            main(["active", "4", "3"])
        self.assertEqual(exc.exception.code, 2)
