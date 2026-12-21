import unittest
from dataclasses import replace
from openbusta.engine import evaluate
from openbusta.parameters import Parameter, ParameterRegistry

START = "2026-01-01T00:00:00Z"
CHANGE = "2026-06-01T00:00:00Z"


class ParameterReferenceTests(unittest.TestCase):
    def setUp(self):
        self.rule = {
            "id": "synthetic.reference", "version": 1,
            "provenance": {"uri": "https://example.invalid/synthetic",
                           "anchor": "fixture", "reviewer": None},
            "valid_time": {"from": START, "to": None},
            "transaction_time": {"from": START, "to": None},
            "normative_text": {"quotation": "", "paraphrase": "Synthetic"},
            "scope": {"layer": 0, "conditions": {}},
            "body": {"operation": "multiply", "input": "base",
                     "parameter_ref": "synthetic.rate"},
            "defeated_by": [], "status": "synthetic",
            "golden_tests": [{"input": "100", "expected": "10.00"}],
        }
        self.old = Parameter("synthetic.rate", "1", "0.10", START, None,
                             START, CHANGE, "fixture")
        self.new = replace(self.old, version="2", value="0.12",
                           known_from=CHANGE, known_to=None)
        self.registry = ParameterRegistry([self.old, self.new])

    def run_rule(self, known=START, registry=None):
        return evaluate(self.rule, {"base": "100"}, START, known,
                        registry=registry)

    def test_revision_and_trace(self):
        old = self.run_rule(registry=self.registry)
        new = self.run_rule(CHANGE, self.registry)
        self.assertEqual(old["result"], "10.00")
        self.assertEqual(new["result"], "12.00")
        self.assertEqual(new["parameter_version"], "2")
        self.assertEqual(new["parameter_ref"], "synthetic.rate")
        self.assertEqual(new["parameter_source"], "fixture")

    def test_missing_registry(self):
        with self.assertRaises(ValueError):
            self.run_rule()

    def test_missing_parameter(self):
        with self.assertRaises(ValueError):
            self.run_rule(registry=ParameterRegistry([]))

    def test_ambiguous_parameter(self):
        with self.assertRaises(ValueError):
            self.run_rule(CHANGE, ParameterRegistry(
                [self.new, replace(self.new, version="3")]))

    def test_both_forms_rejected(self):
        self.rule["body"]["parameter"] = "0.10"
        with self.assertRaises(ValueError):
            self.run_rule(registry=self.registry)

    def test_neither_form_rejected(self):
        del self.rule["body"]["parameter_ref"]
        with self.assertRaises(ValueError):
            self.run_rule()

    def test_inline_compatibility(self):
        del self.rule["body"]["parameter_ref"]
        self.rule["body"]["parameter"] = "0.10"
        result = self.run_rule()
        self.assertEqual(result["result"], "10.00")
        self.assertNotIn("parameter_version", result)
