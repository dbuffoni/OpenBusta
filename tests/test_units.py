import json
import unittest
from pathlib import Path
from decimal import Decimal
from openbusta.units import infer_dimension, dimension
from openbusta.functions import prorata, progressive_two
from openbusta.expressions import evaluate_expression
from openbusta.symbols import Symbol, SymbolRegistry
from openbusta.engine import evaluate
from openbusta.graph import evaluate_rules

DATE = "2026-06-01T00:00:00Z"

class UnitTests(unittest.TestCase):
    def test_rate_times_hours(self):
        self.assertEqual(infer_dimension("rate * hours", {"rate": "EUR/hour", "hours": "hour"}), dimension("EUR"))

    def test_incompatible_add(self):
        with self.assertRaises(ValueError):
            infer_dimension("money + hours", {"money": "EUR", "hours": "hour"})

    def test_incompatible_comparison(self):
        with self.assertRaises(ValueError):
            infer_dimension("money if hours > money else money", {"money": "EUR", "hours": "hour"})

    def test_incompatible_branch(self):
        with self.assertRaises(ValueError):
            infer_dimension("money if 1 < 2 else hours", {"money": "EUR", "hours": "hour"})

    def test_no_implicit_conversion(self):
        with self.assertRaises(ValueError):
            infer_dimension("h + d", {"h": "hour", "d": "day"})

    def test_literal_is_scalar(self):
        with self.assertRaises(ValueError):
            infer_dimension("money + 1", {"money": "EUR"})

    def test_unknown_unit(self):
        with self.assertRaises(ValueError):
            infer_dimension("x", {"x": "unknown"})

    def test_function_units(self):
        self.assertEqual(infer_dimension("round_amount(prorata(m, h, t), 2)",
            {"m": "EUR", "h": "hour", "t": "hour"}), dimension("EUR"))
        with self.assertRaises(ValueError):
            infer_dimension("prorata(m, h, t)", {"m": "EUR", "h": "hour", "t": "day"})
        with self.assertRaises(ValueError):
            infer_dimension("round_amount(m, h)", {"m": "EUR", "h": "hour"})

    def test_progressive_units(self):
        self.assertEqual(infer_dimension("progressive_two(m, t, a, b)",
            {"m": "EUR", "t": "EUR", "a": "1", "b": "1"}), dimension("EUR"))

    def test_accounting_functions(self):
        self.assertEqual(prorata(Decimal("120"), Decimal("3"), Decimal("8")), Decimal("45"))
        self.assertEqual(progressive_two(Decimal("150"), Decimal("100"), Decimal(".1"), Decimal(".2")), Decimal("20"))
        self.assertEqual(progressive_two(Decimal("100"), Decimal("100"), Decimal(".1"), Decimal(".2")), Decimal("10"))

    def test_invalid_accounting_arguments(self):
        with self.assertRaises(ValueError):
            prorata(Decimal("120"), Decimal("3"), Decimal("0"))
        with self.assertRaises(ValueError):
            progressive_two(Decimal("-1"), Decimal("100"), Decimal(".1"), Decimal(".2"))

    def test_version_isolation(self):
        with self.assertRaises(ValueError):
            evaluate_expression("prorata(120, 3, 8)", {}, "2")

class CheckedRuleTests(unittest.TestCase):
    def setUp(self):
        self.symbols = SymbolRegistry([
            Symbol("rate", "input", "rate", "EUR/hour", "Synthetic rate"),
            Symbol("hours", "input", "hours", "hour", "Synthetic hours"),
            Symbol("gross", "derived", "gross", "EUR", "Synthetic result"),
            Symbol("total", "derived", "total", "EUR", "Synthetic total")])
        self.facts = {"scenario": "demo", "rate": "12.5", "hours": "8"}
        self.rule = json.loads((Path(__file__).resolve().parents[1] /
                                "examples/synthetic-rule.json").read_text())
        self.rule.update(id="gross", output="gross", body={"operation": "expression",
            "dsl_version": "3", "expression": "rate * hours",
            "symbols": {"rate": {"input": "rate"}, "hours": {"input": "hours"}}})

    def test_checked_execution(self):
        trace = evaluate(self.rule, self.facts, DATE, DATE, symbols=self.symbols)
        self.assertEqual(trace["result"], "100.0")
        self.assertEqual(trace["output_unit"], "EUR")

    def test_output_mismatch(self):
        self.rule["body"].update(expression="hours", symbols={"hours": {"input": "hours"}})
        with self.assertRaisesRegex(ValueError, "Output dimension"):
            evaluate(self.rule, self.facts, DATE, DATE, symbols=self.symbols)

    def test_graph_checked_dependency(self):
        import copy
        second = copy.deepcopy(self.rule)
        second.update(id="total", output="total", body={"operation": "expression",
            "dsl_version": "3", "expression": "round_amount(gross, 2)",
            "symbols": {"gross": {"derived_ref": "gross"}}})
        result = evaluate_rules([second, self.rule], self.facts, DATE, DATE, symbols=self.symbols)
        self.assertEqual(result["results"]["total"], "100.00")
        self.rule["body"]["dsl_version"] = "2"
        with self.assertRaisesRegex(ValueError, "unchecked producer"):
            evaluate_rules([second, self.rule], self.facts, DATE, DATE, symbols=self.symbols)
