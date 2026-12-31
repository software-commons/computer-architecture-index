"""Offline integrity checks. Exact upstream files must be reopened separately."""
import hashlib
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
COVERAGE = ROOT / "registry/coverage"
STUDY = "cache-indexing-02"
CLAIM = "gem5-skew-pair"
ARTIFACTS = ROOT / "sces/artifacts" / STUDY
SUBJECT = "d62a62977da04d4d965188c51bdc4a00"
REVISION = "63d25922a2db14643f132c0f62a224c7f7991c49"


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(kind, name):
    return ROOT / "sces/records" / kind / f"{name}--1.json"


class SkewStudy(unittest.TestCase):
    def test_snapshot_chain(self):
        previous = COVERAGE / "snapshots/cache-indexing-01.json"
        path = COVERAGE / "snapshots" / (STUDY + ".json")
        self.assertEqual(path.read_bytes(), (COVERAGE / "current.json").read_bytes())
        first, second = read(previous), read(path)
        schema = read(ROOT / "schemas/domain/discovery-snapshot.schema.json")
        Draft202012Validator(schema).validate(second)
        self.assertEqual(second["predecessor"], first["task"])
        self.assertEqual(second["task"], STUDY)
        self.assertGreater(second["cutoff"], first["cutoff"])
        self.assertEqual(second["depth"]["subject"], SUBJECT)
        self.assertEqual(second["depth"]["qualified"], 0)
        self.assertEqual(second["planned"], first["planned"][::-1])
        self.assertEqual(second["inspected"], second["planned"])
        for field in ("incidental", "dispositions"):
            self.assertEqual(second[field], first[field])
        expected = {previous, ARTIFACTS / "research.jsonl", ARTIFACTS / "passages.json",
                    record("claim", CLAIM), record("verification", CLAIM + "-research")}
        expected.update(ROOT / item["path"] for item in first["evidence"]
                        if item["path"].startswith(("registry/candidates/", "sces/records/source/")))
        for label in ("config", "base-hh", "intmath-hh", "bitfield-hh", "skewed-cc", "skewed-hh"):
            expected.add(record("source", "gem5-index-" + label))
            expected.add(record("dependency", CLAIM + "-" + label))
        wanted = {p.relative_to(ROOT).as_posix(): digest(p) for p in expected}
        self.assertEqual(len(second["evidence"]), len(expected))
        self.assertEqual({e["path"]: e["sha256"] for e in second["evidence"]}, wanted)

    def test_inspection_bindings(self):
        source_claim = record("claim", CLAIM)
        claim = read(source_claim)
        self.assertEqual(claim["subject"], SUBJECT)
        self.assertEqual(claim["scope"]["organization"], "gem5::SkewedAssociative")
        self.assertEqual(claim["scope"]["revision"], REVISION)
        self.assertEqual(claim["scope"]["configuration"], "Addr.64-byte-capacity.8-byte-entry.4-sets.2-ways")
        research = read(record("verification", CLAIM + "-research"))
        self.assertEqual(research["claim_sha256"], digest(source_claim))
        self.assertEqual(research["phase"], "research")
        self.assertTrue(research["challenge"]["targeted"])
        trace = ARTIFACTS / "research.jsonl"
        self.assertEqual(research["run"]["trace"]["sha256"], digest(trace))
        events = [json.loads(row) for row in trace.read_bytes().splitlines()]
        files = read(ARTIFACTS / "passages.json")["files"]
        by_id = {item["source"]["id"]: item for item in files}
        self.assertEqual(len(files), 6)
        self.assertEqual(len(by_id), 6)
        self.assertEqual(len(events), 6)
        for row in events:
            self.assertEqual(row["execution"], research["run"]["execution"])
            name = row["source"]["id"]
            item = by_id.pop(name)
            source = read(record("source", name))
            self.assertEqual(row["sha256"], item["sha256"])
            self.assertEqual(row["sha256"], source["captured_sha256"])
            self.assertEqual(row["locator"], source["locator"])
            self.assertIn("/blob/" + REVISION + "/", row["locator"])
            dependency = read(record("dependency", CLAIM + "-" + name.removeprefix("gem5-index-")))
            self.assertEqual(dependency["basis"], item["source"])
            self.assertEqual(dependency["claim"], research["claim"])
            self.assertEqual(dependency["relation"], "support")
            locators = []
            end = 0
            for span in item["ranges"]:
                self.assertLessEqual(end, span["offset"])
                self.assertLess(span["offset"], span["end"])
                self.assertLessEqual(span["end"], item["bytes"])
                self.assertRegex(span["sha256"], r"^[0-9a-f]{64}$")
                end = span["end"]
                locators.append(f"{row['locator']}#L{span['a']}-L{span['b']}")
            self.assertTrue(locators)
            self.assertEqual(dependency["citation"]["locator"], ", ".join(locators))
