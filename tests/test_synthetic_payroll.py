import unittest
from unittest.mock import patch
from decimal import Decimal
from openbusta.synthetic_payroll import simulate, run_cases, load_corpus

DATE = "2026-06-01T00:00:00Z"

class SyntheticPayrollTests(unittest.TestCase):
    def test_scenarios(self):
        reports = run_cases()
        self.assertEqual(len(reports), 3)
        for report in reports:
            with self.subTest(case=report["id"]):
                self.assertTrue(report["passed"], report)

    def test_trace(self):
        result = simulate("2000", DATE, "2026-07-01T00:00:00Z")
        trace = result["traces"][0]
        self.assertEqual(trace["output"], "contributions")
        self.assertEqual(trace["symbols"]["rate"]["parameter_version"], "2")
        self.assertEqual(trace["output_unit"], "EUR")
        self.assertEqual(result["dependencies"]["demo.net"], ["demo.contributions","demo.net_tax"])

    def test_threshold(self):
        result = simulate("1000", DATE, DATE)
        self.assertEqual(Decimal(result["results"]["net"]), Decimal("860"))

    def test_zero(self):
        self.assertTrue(all(Decimal(v)==0 for v in simulate("0",DATE,DATE)["results"].values()))

    def test_invalid_gross(self):
        for gross in ("-1","NaN","1000001","1.001",100):
            with self.subTest(gross=gross), self.assertRaises(ValueError):
                simulate(gross,DATE,DATE)

    def test_outside_period(self):
        with self.assertRaises(ValueError):
            simulate("2000","2027-01-01T00:00:00Z",DATE)

    def test_draft_isolation(self):
        data = load_corpus()
        data["rules"][0]["status"] = "draft"
        with patch("openbusta.synthetic_payroll.load_corpus",return_value=data):
            with self.assertRaises(ValueError):
                simulate("2000",DATE,DATE)
