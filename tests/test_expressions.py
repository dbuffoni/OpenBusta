import json
import unittest
from pathlib import Path
from decimal import Decimal, localcontext
from openbusta.expressions import evaluate_expression, compile_expression, FUNCTION_CATALOG
from openbusta.engine import evaluate
from openbusta.parameters import Parameter, ParameterRegistry

START = "2026-06-01T00:00:00Z"
CHANGE = "2026-07-01T00:00:00Z"

class ExpressionTests(unittest.TestCase):
    def test_exact_decimal(self):
        self.assertEqual(evaluate_expression("0.1 + 0.2", {}), Decimal("0.3"))

    def test_precedence_and_functions(self):
        self.assertEqual(evaluate_expression("max(0, base - 20) * rate + abs(-2)",
                         {"base": "100", "rate": "0.10"}), Decimal("10"))

    def test_references(self):
        self.assertEqual(compile_expression("min(x, y) + x")[1], {"x", "y"})
        self.assertEqual(FUNCTION_CATALOG["min"]["arity"], 2)

    def test_reject_constructs(self):
        for source in ("x.real", "__import__('os')", "2**100", "True", "1e2",
                       "min(1)", "max(1, b=2)", "[1]", "1_000", "0x10"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                compile_expression(source)

    def test_bounds(self):
        for source in ("1+" * 600 + "1", "-" * 30 + "1"):
            with self.assertRaises(ValueError):
                compile_expression(source)

    def test_invalid_bindings(self):
        for bindings in ({}, {"x": "NaN"}, {"x": 1}, {"x": "1", "y": "2"}):
            with self.assertRaises(ValueError):
                evaluate_expression("x", bindings)

    def test_division_and_context(self):
        with self.assertRaises(ValueError):
            evaluate_expression("1/0", {})
        with localcontext() as ctx:
            ctx.prec = 2
            self.assertEqual(evaluate_expression("1/8", {}), Decimal("0.125"))

class SymbolicRuleTests(unittest.TestCase):
    def setUp(self):
        self.rule = json.loads((Path(__file__).resolve().parents[1] /
                               "examples/synthetic-rule.json").read_text())
        self.rule["body"] = {"operation": "expression", "dsl_version": "1",
                             "expression": "max(0, base - 20) * rate",
                             "symbols": {"base": {"input": "amount"},
                                         "rate": {"parameter_ref": "demo.rate"}}}
        self.registry = ParameterRegistry([
            Parameter("demo.rate", "1", "0.10", START, None, START, CHANGE, "fixture"),
            Parameter("demo.rate", "2", "0.12", START, None, CHANGE, None, "fixture")])

    def run_rule(self, known=START, facts=None, registry=True):
        return evaluate(self.rule, {"scenario": "demo", "amount": "100"} if facts is None else facts,
                        START, known, registry=self.registry if registry else None)

    def test_revision_and_trace(self):
        self.assertEqual(self.run_rule()["result"], "8.00")
        new = self.run_rule(CHANGE)
        self.assertEqual(new["result"], "9.60")
        self.assertEqual(new["symbols"]["rate"]["parameter_version"], "2")
        self.assertEqual(new["symbols"]["rate"]["parameter_source"], "fixture")
        self.assertEqual(new["dsl_version"], "1")

    def test_missing_input_or_registry(self):
        with self.assertRaises(ValueError):
            self.run_rule(facts={"scenario": "demo"})
        with self.assertRaises(ValueError):
            self.run_rule(registry=False)

    def test_unknown_symbol(self):
        self.rule["body"]["expression"] += " + unknown"
        with self.assertRaises(ValueError):
            self.run_rule()

    def test_invalid_schema(self):
        self.rule["body"]["symbols"]["base"]["parameter_ref"] = "demo.rate"
        with self.assertRaises(ValueError):
            self.run_rule()

    def test_draft_rejected(self):
        self.rule["status"] = "draft"
        with self.assertRaises(ValueError):
            self.run_rule()
