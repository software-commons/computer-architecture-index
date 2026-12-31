"""Recheck the provisional cache study independently of the LRU lesson."""
import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from tools.replay_cache_indexing_01 import recompute


ROOT = Path(__file__).resolve().parents[1]
COVERAGE = ROOT / "registry/coverage"
RECORDS = ROOT / "sces/records"
STUDY = "cache-indexing-01"
ARTIFACTS = ROOT / "sces/artifacts" / STUDY
SUBJECT = "bab062c69c2c45578f3f769a6e8ad64a"
REVISION = "63d25922a2db14643f132c0f62a224c7f7991c49"


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(name, data):
    schema = read(ROOT / f"schemas/domain/{name}.schema.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(data)


def record(ref):
    return RECORDS / ref["kind"] / f'{ref["id"]}--{ref["revision"]}.json'


class CacheStudy(unittest.TestCase):
    def test_discovery(self):
        path = COVERAGE / "snapshots" / (STUDY + ".json")
        self.assertEqual(digest(path), "e9cc0692b1db85a8ae62bbbe217e9fa05be571ba96ffb57ae403d8b96f684018")
        snapshot = read(path)
        validate("discovery-snapshot", snapshot)
        self.assertEqual(snapshot["task"], STUDY)
        self.assertEqual(snapshot["depth"]["subject"], SUBJECT)
        self.assertEqual(snapshot["depth"]["qualified"], 0)
        leads = {}
        for f in (ROOT / "registry/candidates").rglob("*.json"):
            data = read(f)
            if data["task"] != STUDY:
                continue
            validate("open-lead", data)
            self.assertEqual(f.name, data["id"] + ".json")
            self.assertNotIn(data["id"], leads)
            leads[data["id"]] = data["role"]
            self.assertLessEqual(data.get("recorded_at", data.get("discovered_at")), snapshot["cutoff"])
        self.assertEqual(snapshot["planned"], snapshot["inspected"])
        self.assertEqual([leads[k] for k in snapshot["planned"]], ["candidate", "challenge"])
        self.assertEqual(leads[SUBJECT], "candidate")
        self.assertEqual([leads[k] for k in snapshot["incidental"]], ["incidental comparison"])
        self.assertEqual(len(leads), 3)
        self.assertEqual(snapshot["dispositions"], dict(open=3, admitted=0, rejected=0, duplicate=0))

    def test_evidence_snapshot(self):
        evidence = read(COVERAGE / "snapshots" / (STUDY + ".json"))["evidence"]
        checks = read(ARTIFACTS / "review-calculations.json")
        paths = {p.relative_to(ROOT).as_posix() for p in RECORDS.rglob("*.json")
                 if p.name in checks["input_record_sha256"]}
        for suffix in ("index", "ways"):
            for phase in ("research", "review"):
                paths.add(f"sces/records/verification/gem5-set-{suffix}-{phase}--1.json")
        paths.update(p.relative_to(ROOT).as_posix() for p in ARTIFACTS.iterdir())
        paths.update(f"registry/candidates/{uid}.json" for uid in
                     ("b47a7e3baf324594aa04b116d6b0cf6a", SUBJECT, "d62a62977da04d4d965188c51bdc4a00"))
        self.assertEqual(len(paths), len(evidence))
        self.assertEqual(paths, {r["path"] for r in evidence})
        for row in evidence:
            self.assertEqual(digest(ROOT / row["path"]), row["sha256"], row["path"])

    def test_readings(self):
        executions = {"research": set(), "independent-review": set()}
        files = set()
        for suffix, mechanism in [("index", "address-to-set"), ("ways", "set-to-candidate-ways")]:
            stem = f"gem5-set-{suffix}"
            claim = RECORDS / "claim" / (stem + "--1.json")
            fact = read(claim)
            self.assertEqual(fact["subject"], SUBJECT)
            self.assertEqual(fact["scope"]["mechanism"], mechanism)
            self.assertEqual(fact["scope"]["organization"], "gem5::SetAssociative")
            self.assertEqual(fact["scope"]["revision"], REVISION)
            self.assertEqual(fact["predicate"], "identity")
            self.assertEqual(fact["category"], "descriptive")
            dependencies = set((RECORDS / "dependency").glob(stem + "-*--1.json"))
            self.assertEqual(len(dependencies), 3)
            for label, phase in [("research", "research"), ("review", "independent-review")]:
                review = read(RECORDS / "verification" / f"{stem}-{label}--1.json")
                self.assertEqual(review["phase"], phase)
                self.assertTrue(review["challenge"]["targeted"])
                self.assertEqual(record(review["claim"]), claim)
                self.assertEqual(review["claim_sha256"], digest(claim))
                run = review["run"]
                executions[phase].add(run["execution"])
                trace = ARTIFACTS / (label + ".jsonl")
                self.assertEqual(ROOT / run["trace"]["path"], trace)
                self.assertEqual(digest(trace), run["trace"]["sha256"])
                events = [json.loads(line) for line in trace.read_bytes().splitlines()]
                receipts = {e["capture"]: e for e in events}
                self.assertEqual(len(events), 4)
                self.assertEqual(len(receipts), 4)
                self.assertEqual({record(a["dependency"]) for a in review["acquisitions"]}, dependencies)
                for acquisition in review["acquisitions"]:
                    event = receipts[acquisition["capture"]]
                    self.assertEqual(event["execution"], run["execution"])
                    for field in ("source", "sha256", "retrieved_at", "locator"):
                        self.assertEqual(acquisition[field], event[field])
                    dep = read(record(acquisition["dependency"]))
                    self.assertEqual(dep["claim"], review["claim"])
                    self.assertEqual(dep["basis"], acquisition["source"])
                    source = read(record(dep["basis"]))
                    files.add(source["locator"])
                    self.assertEqual(source["captured_sha256"], acquisition["sha256"])
                    self.assertEqual(source["locator"], acquisition["locator"])
                    self.assertIn("/blob/" + REVISION + "/", source["locator"])
                    self.assertTrue(dep["citation"]["locator"].startswith(source["locator"] + "#L"))
        self.assertEqual(len(files), 4)
        self.assertEqual([len(v) for v in executions.values()], [1, 1])
        self.assertTrue(executions["research"].isdisjoint(executions["independent-review"]))

    def test_definition_grid(self):
        table = read(ARTIFACTS / "review-calculations.json")
        self.assertEqual(table["checked"], dict(configurations=125, addresses=33295, positions=2635))
        for field, value in recompute().items():
            self.assertEqual(table[field], value, field)
        for case in table["examples"]:
            lines = [a // case["entry"] for a in case["addresses"]]
            self.assertEqual(case["selected_rows"], [line % case["sets"] for line in lines])
        for case in table["out_of_scope"]:
            self.assertNotEqual(case["mask_result"], case["periodic_result"])
