import unittest
from dataclasses import replace
from openbusta.parameters import Parameter, ParameterRegistry

START = "2026-01-01T00:00:00+00:00"
CHANGE = "2026-06-01T00:00:00+00:00"
END = "2027-01-01T00:00:00+00:00"


class ParameterTests(unittest.TestCase):
    def setUp(self):
        self.old = Parameter("synthetic.rate", "1", "0.10", START, END,
                             START, CHANGE, "synthetic fixture")
        self.new = replace(self.old, version="2", value="0.12",
                           known_from=CHANGE, known_to=None)
        self.registry = ParameterRegistry([self.old, self.new])

    def test_as_known_then(self):
        self.assertEqual(self.registry.resolve("synthetic.rate", START, START), self.old)

    def test_retroactive_revision_boundary(self):
        self.assertEqual(self.registry.resolve("synthetic.rate", START, CHANGE), self.new)

    def test_end_exclusive(self):
        with self.assertRaises(ValueError):
            self.registry.resolve("synthetic.rate", END, CHANGE)

    def test_unknown_key(self):
        with self.assertRaises(ValueError):
            self.registry.resolve("absent", START, START)

    def test_ambiguous_revision(self):
        registry = ParameterRegistry([self.new, replace(self.new, version="3")])
        with self.assertRaises(ValueError):
            registry.resolve("synthetic.rate", START, CHANGE)

    def test_duplicate_version(self):
        with self.assertRaises(ValueError):
            ParameterRegistry([self.old, self.old])

    def test_nonfinite_value(self):
        with self.assertRaises(ValueError):
            replace(self.old, value="NaN")

    def test_invalid_interval(self):
        with self.assertRaises(ValueError):
            replace(self.old, valid_to=START)

    def test_naive_timestamp(self):
        with self.assertRaises(ValueError):
            self.registry.resolve("synthetic.rate", "2026-01-01", START)

    def test_malformed_decimal(self):
        with self.assertRaisesRegex(ValueError, "Invalid decimal parameter"):
            replace(self.old, value="not-a-number")
