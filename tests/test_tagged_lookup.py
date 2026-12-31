"""Historical record links and finite arithmetic for cache-indexing-03."""

from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from tools.replay_cache_indexing_03 import (
    ART, CLAIM, EMPTY, REPORT, SOURCES, checked_report, inputs, lookup, record, replay,
)


ROOT = Path(__file__).resolve().parents[1]
REVISION = "63d25922a2db14643f132c0f62a224c7f7991c49"
CLAIM_PATH = record("claim", CLAIM)
CONTEXT = ART / "review-context.json"


def read(path):
    return json.loads((ROOT / path).read_bytes())


def reference(path):
    return dict(path=path.as_posix(), sha256=sha256((ROOT / path).read_bytes()).hexdigest())


def ref(kind, name):
    return dict(kind=kind, id=name, revision=1)


class TaggedLookup(unittest.TestCase):
    def test_claim_and_passages(self):
        claim = read(CLAIM_PATH)
        self.assertEqual(claim["subject"], "b47a7e3baf324594aa04b116d6b0cf6a")
        self.assertEqual((claim["category"], claim["predicate"]), ("descriptive", "identity"))
        self.assertEqual(claim["scope"], dict(
            implementation="gem5", revision=REVISION, edition="v24.1.0.0",
            mechanism="tagged-row-then-match", organization="gem5::TaggedSetAssociative",
            configuration="BaseSetAssoc.TaggedTypes.64-byte-capacity.8-byte-block.8-byte-entry.4-sets.2-ways"))
        passages = read(ART / "passages.json")["files"]
        self.assertCountEqual([p["source"]["id"] for p in passages], ["gem5-" + s for s in SOURCES])
        captures = {f["id"]: f for f in read(CONTEXT)["captures"]["files"]}
        for passage in passages:
            name = passage["source"]["id"]
            source = read(record("source", name))
            dep = read(record("dependency", CLAIM + "-" + name.removeprefix("gem5-")))
            self.assertEqual(dep["claim"], ref("claim", CLAIM))
            self.assertEqual(dep["relation"], "support")
            self.assertEqual(dep["basis"], passage["source"])
            self.assertEqual(source["scope"]["revision"], REVISION)
            self.assertEqual(source["captured_sha256"], passage["sha256"])
            self.assertEqual(source["locator"], captures[name]["locator"])
            self.assertIn("/blob/" + REVISION + "/", source["locator"])
            for key in ("bytes", "blob", "sha256"):
                self.assertEqual(passage[key], captures[name][key])
            links = []
            for span in passage["ranges"]:
                self.assertIn(span, captures[name]["ranges"])
                start, end = span["lines"]
                links.append(f"{source['locator']}#L{start}-L{end}")
            self.assertEqual(dep["citation"]["locator"], ", ".join(links))

    def test_two_verifications(self):
        research = read(record("verification", CLAIM + "-research"))
        review = read(record("verification", CLAIM + "-review"))
        self.assertNotEqual(research["run"]["execution"], review["run"]["execution"])
        self.assertLess(research["run"]["completed"], review["run"]["started"])
        seen = set()
        for label, phase, check in (("research", "research", research),
                                    ("review", "independent-review", review)):
            self.assertEqual(check["phase"], phase)
            self.assertEqual(check["claim"], ref("claim", CLAIM))
            self.assertEqual(check["claim_sha256"], reference(CLAIM_PATH)["sha256"])
            self.assertEqual(check["conclusion"], "supported")
            self.assertTrue(check["challenge"]["targeted"])
            trace = ART / f"{label}.jsonl"
            run = check["run"]
            self.assertEqual(run["trace"], reference(trace))
            events = [json.loads(line) for line in (ROOT / trace).read_bytes().splitlines()]
            self.assertEqual(len(events), 10)
            deps = [ref("dependency", CLAIM + "-" + s) for s in SOURCES]
            for field in ("acquisitions", "assessments"):
                self.assertCountEqual([a["dependency"] for a in check[field]], deps)
            for assessment in check["assessments"]:
                self.assertEqual(assessment["outcome"], "supports")
                self.assertEqual(set(assessment["checks"].values()), {"pass"})
            for acquisition in check["acquisitions"]:
                event = {k: v for k, v in acquisition.items() if k != "dependency"}
                event.update(event="direct-inspection", execution=run["execution"])
                self.assertIn(event, events)
                self.assertNotIn(event["capture"], seen)
                seen.add(event["capture"])
                dep = read(record("dependency", acquisition["dependency"]["id"]))
                self.assertEqual(event["source"], dep["basis"])
                source = read(record("source", event["source"]["id"]))
                self.assertEqual(event["locator"], source["locator"])
                self.assertEqual(event["sha256"], source["captured_sha256"])
        self.assertEqual(review["reproduction"]["result"], "reproduced")
        self.assertEqual(review["reproduction"]["artifact"], reference(REPORT))
        self.assertEqual(read(REPORT)["context"], reference(CONTEXT))
        self.assertEqual(read(CONTEXT)["execution"], review["run"]["execution"])

    def test_replay(self):
        census, independent = replay()
        self.assertEqual(census["ordered_query_pairs"], 256**2)
        self.assertEqual(census["row_queries"], 4 * 73 * 256)
        self.assertEqual(independent["queries"], 20**2 * 256)
        self.assertEqual(independent["both"], 256)

    def test_fixed_state_examples(self):
        cases = read(REPORT)["standalone"]
        pair = cases["examples_pair"]
        for byte, flag, row, tag, way, matches in cases["examples"]:
            self.assertEqual(lookup(byte, flag, [pair] * 4), (row, tag, way))
            self.assertEqual(pair.count([True, tag, flag]), matches)
        rows = [(EMPTY, EMPTY)] * 4
        rows[3] = pair
        self.assertEqual(lookup(87, True, rows), (2, 2, None))
        rows[3] = ((False, 2, True), pair[1])
        self.assertEqual(lookup(88, True, rows), (3, 2, None))
        rows[3] = (pair[0], pair[0])
        self.assertEqual(lookup(88, True, rows), (3, 2, 0))

    def test_bounds(self):
        rows = [(EMPTY, EMPTY)] * 4
        for byte, flag in ((-1, True), (128, False), (True, False), (1.0, True), (0, 1)):
            with self.assertRaises(ValueError):
                lookup(byte, flag, rows)
        for wrong in (rows[1:], rows + rows[:1], [(EMPTY,)] * 4):
            with self.assertRaises(ValueError):
                lookup(0, True, wrong)
        for entry in ((True, -1, True), (True, 5, True), (True, False, True),
                      (1, 0, False), (True, 0, 1)):
            with self.assertRaises(ValueError):
                lookup(0, False, [(entry, EMPTY)] * 4)

    def test_changed_inputs_and_later_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path in inputs():
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes((ROOT / path).read_bytes())
            (root / CLAIM_PATH.with_name(CLAIM + "--2.json")).write_bytes(b"{}")
            self.assertEqual(checked_report(root), read(REPORT))
            for path in inputs():
                with self.subTest(path=path):
                    raw = (root / path).read_bytes()
                    (root / path).write_bytes(raw + b" ")
                    with self.assertRaisesRegex(ValueError, "input changed"):
                        checked_report(root)
                    (root / path).write_bytes(raw)
