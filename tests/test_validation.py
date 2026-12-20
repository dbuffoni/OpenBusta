import json
import unittest
from pathlib import Path
from openbusta.engine import evaluate
from openbusta.validation import validate_rule


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.rule = json.loads((Path(__file__).resolve().parents[1] / "examples/synthetic-rule.json").read_text())

    def test_valid_fixture(self):
        validate_rule(self.rule)

    def test_missing_provenance(self):
        del self.rule["provenance"]
        with self.assertRaisesRegex(ValueError, "Invalid rule"):
            evaluate(self.rule, {"scenario": "demo", "amount": "100"}, "2026-06-01T00:00:00Z", "2026-06-01T00:00:00Z")

    def test_invalid_date(self):
        self.rule["valid_time"]["from"] = "2026-02-30T00:00:00Z"
        with self.assertRaises(ValueError):
            validate_rule(self.rule)

    def test_invalid_uri(self):
        self.rule["provenance"]["uri"] = "not a URI"
        with self.assertRaises(ValueError):
            validate_rule(self.rule)

    def test_unknown_top_level_property(self):
        self.rule["unexpected"] = True
        with self.assertRaises(ValueError):
            validate_rule(self.rule)

    def test_invalid_parameter(self):
        self.rule["body"]["parameter"] = "NaN"
        with self.assertRaises(ValueError):
            validate_rule(self.rule)

    def test_invalid_layer(self):
        self.rule["scope"]["layer"] = 6
        with self.assertRaises(ValueError):
            validate_rule(self.rule)
