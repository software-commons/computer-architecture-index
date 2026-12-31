"""Verify the independent review offline. Raw source inspections require separate access."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

from research.cache_example import placement


ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "sces/records"
ART = ROOT / "sces/artifacts/cache-indexing-02"
CLAIM = "gem5-skew-pair"
CONTEXT = ART / "review-context.json"
TRACE = ART / "review.jsonl"
REPORT = ART / "review-calculations.json"
REPLAY = ROOT / "tests/cache_indexing_02/recompute.py"


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reference(path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": digest(path)}


def record(kind, name):
    return RECORDS / kind / (name + "--1.json")


def has_assignment(request, candidates):
    # An occupied slot can be freed if its occupant has another path to a free slot.
    held = {}

    def place(line, seen):
        for slot in candidates[line]:
            if slot in seen:
                continue
            seen.add(slot)
            if slot not in held or place(held[slot], seen):
                held[slot] = line
                return True
        return False

    return all(place(line, set()) for line in reversed(request))


class SkewReview(unittest.TestCase):
    def test_distinct_runs_and_bindings(self):
        original = read(record("verification", CLAIM + "-research"))
        review = read(record("verification", CLAIM + "-review"))
        run = review["run"]
        self.assertEqual(review["phase"], "independent-review")
        self.assertEqual(review["claim"], original["claim"])
        self.assertEqual(review["claim_sha256"], digest(record("claim", CLAIM)))
        self.assertEqual(review["claim_sha256"], original["claim_sha256"])
        self.assertTrue(review["challenge"]["targeted"])
        self.assertNotEqual(original["run"]["execution"], run["execution"])
        self.assertLess(original["run"]["completed"], run["started"])
        self.assertEqual(run["trace"], reference(TRACE))
        self.assertEqual(digest(TRACE), "e8b46592818cc5a76c4342684d59afcd6180af963ac45d38a74ebb2e280d7ac3")
        events = [json.loads(row) for row in TRACE.read_bytes().splitlines()]
        self.assertEqual(len(events), 6)
        self.assertEqual(len({r["capture"] for r in events}), 6)
        previous = {a["capture"] for a in original["acquisitions"]}
        self.assertTrue(previous.isdisjoint(r["capture"] for r in events))
        expected = sorted(a["dependency"]["id"] for a in original["acquisitions"])
        for key in ("acquisitions", "assessments"):
            self.assertEqual(sorted(a["dependency"]["id"] for a in review[key]), expected)
        for acquisition, event in zip(review["acquisitions"], events, strict=True):
            expected_event = {k: v for k, v in acquisition.items() if k != "dependency"}
            expected_event.update(event="direct-inspection", execution=run["execution"])
            self.assertEqual(expected_event, event)
            self.assertLessEqual(run["started"], event["retrieved_at"])
            self.assertLessEqual(event["retrieved_at"], run["completed"])
            dep = read(record("dependency", acquisition["dependency"]["id"]))
            self.assertEqual(dep["claim"], review["claim"])
            self.assertEqual(dep["basis"], event["source"])
            src = read(record("source", event["source"]["id"]))
            self.assertEqual(src["captured_sha256"], event["sha256"])
            self.assertEqual(src["locator"], event["locator"])
            self.assertIn(src["release"].split()[-1], event["capture"])

    def test_later_passage_comparison(self):
        run = read(record("verification", CLAIM + "-review"))["run"]
        self.assertEqual(digest(CONTEXT), "287a0cc738a5accac369756b7ae52223c8f5abeadc82b3ca7d71d1a5aed6483a")
        context = read(CONTEXT)
        self.assertEqual(context["execution"], run["execution"])
        for event in [context["commit_lookup"], *context["challenge_files"]]:
            self.assertLessEqual(run["started"], event["retrieved_at"])
            self.assertLessEqual(event["retrieved_at"], run["completed"])
        comparison = context["comparison"]
        snapshot = ROOT / "registry/coverage/snapshots/cache-indexing-02.json"
        self.assertEqual(comparison["snapshot"], reference(snapshot))
        self.assertEqual(comparison["passages"], reference(ART / "passages.json"))
        passages = read(ART / "passages.json")["files"]
        later = comparison["checked_after_assessment"]
        self.assertEqual(len(later), 6)
        self.assertEqual(sum(r["matched_ranges"] for r in later), 16)
        for check, source in zip(later, passages, strict=True):
            self.assertLess(run["completed"], check["retrieved_at"])
            self.assertLess(datetime.fromisoformat(check["retrieved_at"]),
                            datetime.fromisoformat(comparison["completed"]))
            self.assertEqual(check["source"], source["source"])
            self.assertEqual(check["sha256"], source["sha256"])
            self.assertEqual(check["matched_ranges"], len(source["ranges"]))
            src = read(record("source", source["source"]["id"]))
            self.assertTrue(src["release"].endswith(check["blob"]))

    def test_independent_output(self):
        replay = read(record("verification", CLAIM + "-review"))["reproduction"]
        self.assertEqual(replay["result"], "reproduced")
        self.assertEqual(replay["artifact"], reference(REPORT))
        self.assertEqual(digest(REPORT), "df58106922d4b97cb6fb8eadb531a8058dd16a967502fa6a5a23a74498c04f02")
        data = subprocess.check_output([sys.executable, "-I", "-B", REPLAY], cwd=ROOT)
        self.assertEqual(data, REPORT.read_bytes())

    def test_augmenting_paths(self):
        report = read(REPORT)
        comparison = read(CONTEXT)["comparison"]
        status = bytearray(1 << 16)
        for bit, layout in enumerate(("row", "skew")):
            pairs = [[i % 4] * 2 for i in range(16)] if layout == "row" else report["skew_pairs"]
            options = [((p, 0), (q, 1)) for p, q in pairs]
            self.assertEqual(options, [placement.candidates(i, layout) for i in range(16)])
            feasible = placement.feasible(layout)
            for mask in range(len(status)):
                request = [i for i in range(16) if mask & (1 << i)]
                fits = has_assignment(request, options)
                self.assertEqual(mask in feasible, fits, (layout, mask))
                status[mask] |= int(fits) << bit
        self.assertEqual(comparison["decisions"], 2 * len(status))
        self.assertEqual(hashlib.sha256(status).hexdigest(), report["classification_sha256"])
        self.assertEqual(comparison["classification_sha256"], report["classification_sha256"])
        lines = [0, 2, 3, 4, 5, 10, 12]
        self.assertEqual(report["skew"]["first_such_example"], lines)
        self.assertEqual(len({p for i in lines for p in placement.candidates(i, "skew")}), 7)
        witness = placement.explain(lines, "skew")
        self.assertEqual(witness["blocked"], lines[1:])
        self.assertEqual(len(witness["slots"]), 5)
