"""Run from the repository root with unittest discovery."""
import json
import unittest
from pathlib import Path
from typing import get_args

from pydantic import ValidationError

from data.schemas.v1 import (
    Composition, Entity, Interval, Recommendation, Record, Request, Response, Snapshot, TARGETS,
)

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def example(name):
    return json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf-8"))


class Contracts(unittest.TestCase):
    def rejects(self, model, payload):
        with self.assertRaises(ValidationError):
            model.model_validate_json(json.dumps(payload))

    def test_examples(self):
        for model in [Request, Response, Snapshot]:
            model.model_validate_json(json.dumps(example(model.__name__.lower())))
            model.model_json_schema()

    def test_reference_inventory(self):
        self.assertEqual(set(get_args(Entity)), set(Record.__subclasses__()))
        self.assertEqual(len(get_args(Entity)), 26)
        for model in get_args(Entity):
            for key, spec in model.model_json_schema()["properties"].items():
                if key != "id" and "pattern" in str(spec) and "[a-z0-9_-]" in str(spec):
                    self.assertIn(key, TARGETS)

    def test_links(self):
        snapshot = example("snapshot")
        family, grade = snapshot["records"]
        snapshot["records"].append(family)
        self.rejects(Snapshot, snapshot)
        snapshot["records"].pop()
        for ref in ["family:missing", grade["id"]]:
            grade["family"] = ref
            self.rejects(Snapshot, snapshot)

    def test_review(self):
        snapshot = example("snapshot")
        snapshot["records"][0].update(verification="verified", reviewer="other")
        self.rejects(Snapshot, snapshot)

    def test_request(self):
        request = example("request")
        self.rejects(Request, dict(request, industry="industry:other"))
        self.rejects(Request, dict(request, missing=[]))
        self.rejects(Request, dict(request, origins={}))
        self.rejects(Request, dict(request, version="2.0"))
        self.rejects(Request, dict(request, missing=request["missing"] + ["unknown"]))
        request["waste"]["family"] = "grade:example"
        self.rejects(Request, request)

    def test_abstention(self):
        response = example("response")
        self.rejects(Response, dict(response, outcome="results"))
        self.rejects(Response, dict(response, missing=[]))
        self.rejects(Response, dict(response, notice=""))
        Response.model_validate(dict(response, outcome="no_match", missing=[], reason="No eligible route"))

    def test_bounds(self):
        self.rejects(Interval, dict(low=1, high=0, unit="test"))
        self.rejects(Interval, dict(low=0, high=0, unit="test", uncertainty=-1))
        grade = example("snapshot")["records"][1]
        del grade["designation"]
        self.rejects(Composition, dict(grade, id="composition:test", constituents={"test": 101}, complete=True))

    def test_gate_precedence(self):
        # Exercise invariants in memory without creating industrial results.
        from data.schemas.v1 import Check

        check = Check(rule="rule:test", mandatory=True, result="fail", reason="test", evidence=[])
        item = Recommendation.model_construct(mode="internal", checks=[check], evidence=[], status="compatible")
        for result in ["fail", "unknown", "pass"]:
            check.result = result
            with self.assertRaisesRegex(ValueError, "mandatory checks"):
                item.gates()
