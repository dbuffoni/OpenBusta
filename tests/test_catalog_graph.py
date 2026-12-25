import json
import unittest
from pathlib import Path
from decimal import Decimal
from openbusta.functions import round_amount, clamp, FUNCTION_CATALOG
from openbusta.expressions import evaluate_expression
from openbusta.symbols import Symbol, SymbolRegistry
from openbusta.graph import evaluate_rules, plan, impacted

DATE = "2026-06-01T00:00:00Z"

class CatalogGraphTests(unittest.TestCase):
    def setUp(self):
        self.symbols = SymbolRegistry([
            Symbol("base", "input", "amount", "EUR", "Synthetic input"),
            Symbol("subtotal", "derived", "subtotal", "EUR", "Intermediate"),
            Symbol("total", "derived", "total", "EUR", "Final")])
        self.facts = {"scenario": "demo", "amount": "100"}
        self.a = self.rule("a", "subtotal", "base * 0.1", {"base": {"input": "amount"}})
        self.b = self.rule("b", "total", "round_amount(subtotal + 0.125, 2)",
                           {"subtotal": {"derived_ref": "subtotal"}})

    def rule(self, name, output, expression, bindings):
        rule = json.loads((Path(__file__).resolve().parents[1] /
                           "examples/synthetic-rule.json").read_text())
        rule.update(id=name, output=output, body={"operation": "expression",
                    "dsl_version": "2", "expression": expression, "symbols": bindings})
        return rule

    def run_graph(self, rules):
        return evaluate_rules(rules, self.facts, DATE, DATE, symbols=self.symbols)

    def test_function_catalog(self):
        self.assertEqual(round_amount(Decimal("2.345"), Decimal("2")), Decimal("2.34"))
        self.assertEqual(clamp(Decimal("8"), Decimal("0"), Decimal("5")), Decimal("5"))
        self.assertEqual(FUNCTION_CATALOG["clamp"]["arity"], 3)
        with self.assertRaises(ValueError):
            clamp(Decimal("1"), Decimal("3"), Decimal("2"))

    def test_condition_lazy(self):
        self.assertEqual(evaluate_expression("5 if 1 < 2 else 1/0", {}, "2"), Decimal("5"))
        with self.assertRaises(ValueError):
            evaluate_expression("1 < 2", {}, "2")

    def test_version_isolation(self):
        with self.assertRaises(ValueError):
            evaluate_expression("round_amount(1, 2)", {}, "1")
        with self.assertRaises(ValueError):
            evaluate_expression("1 if 1 < 2 else 0", {}, "1")

    def test_type_and_rounding_rejected(self):
        for source in ("1 + (1 < 2)", "round_amount(1, 1.5)", "1 if 2 else 3"):
            with self.assertRaises(ValueError):
                evaluate_expression(source, {}, "2")

    def test_symbol_catalog_rejection(self):
        with self.assertRaises(ValueError):
            SymbolRegistry([self.symbols.resolve("base")] * 2)
        with self.assertRaises(ValueError):
            self.symbols.validate_binding("base", {"input": "wrong"})

    def test_graph_order_and_trace(self):
        result = self.run_graph([self.b, self.a])
        self.assertEqual(result["order"], ["a", "b"])
        self.assertEqual(result["results"], {"subtotal": "10.0", "total": "10.12"})
        self.assertEqual(result["traces"][1]["symbols"]["subtotal"]["unit"], "EUR")
        self.assertEqual(result, self.run_graph([self.a, self.b]))

    def test_impact(self):
        _, deps, _ = plan([self.b, self.a], self.facts, DATE, DATE, self.symbols)
        self.assertEqual(impacted(deps, ["a"]), ("a", "b"))

    def test_missing_producer(self):
        with self.assertRaisesRegex(ValueError, "Missing producer"):
            self.run_graph([self.b])

    def test_duplicate_producer(self):
        duplicate = self.rule("c", "subtotal", "1", {})
        with self.assertRaisesRegex(ValueError, "ambiguous producer"):
            self.run_graph([self.a, duplicate])

    def test_cycle(self):
        self.a["body"].update(expression="total", symbols={"total": {"derived_ref": "total"}})
        with self.assertRaisesRegex(ValueError, "Cyclic"):
            self.run_graph([self.a, self.b])

    def test_temporal_selection(self):
        self.a["valid_time"]["to"] = DATE
        with self.assertRaisesRegex(ValueError, "Missing producer"):
            self.run_graph([self.a, self.b])
