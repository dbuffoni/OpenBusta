import json
import unittest
from pathlib import Path
from openbusta.engine import evaluate


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.rule = json.loads((Path(__file__).resolve().parents[1] / "examples/synthetic-rule.json").read_text())
        self.facts = {"scenario": "demo", "amount": "100"}

    def run_rule(self, valid="2026-06-01T00:00:00Z", known="2026-06-01T00:00:00Z"):
        return evaluate(self.rule, self.facts, valid, known)

    def test_golden(self):
        for case in self.rule["golden_tests"]:
            self.facts["amount"] = case["input"]
            self.assertEqual(self.run_rule()["result"], case["expected"])

    def test_valid_end_excluded(self):
        with self.assertRaises(ValueError):
            self.run_rule(valid="2027-01-01T00:00:00Z")

    def test_not_yet_known(self):
        with self.assertRaises(ValueError):
            self.run_rule(known="2026-01-01T00:00:00Z")

    def test_draft_rejected(self):
        self.rule["status"] = "draft"
        with self.assertRaises(ValueError):
            self.run_rule()

    def test_override_rejected(self):
        self.rule["defeated_by"] = ["other"]
        with self.assertRaises(ValueError):
            self.run_rule()

    def test_scope_mismatch(self):
        self.facts.pop("scenario")
        with self.assertRaises(ValueError):
            self.run_rule()
