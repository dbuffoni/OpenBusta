import unittest
from copy import deepcopy
from openbusta.staging import inventory, verify, read

class StagingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = read("corpus/staging/formalizations-v1.json")
        self.proposals = read("corpus/staging/proposals-2026-12-28.json")["items"] + read("corpus/staging/proposals-2026-12-31.json")["items"]
        self.sources = read("corpus/sources.json")
        self.agents = read("agents/registry.json")

    def verify(self):
        return verify(self.bundle,self.proposals,self.sources,self.agents)

    def test_inventory(self):
        result = inventory()
        self.assertTrue(result["passed"])
        self.assertEqual(len(result["reports"]),6)
        self.assertEqual(sum(len(x["tests"]) for x in result["reports"]),17)
        self.assertEqual(len(result["unformalized"]),6)
        self.assertEqual(result["approved"],0)
        self.assertTrue(all(x["legal_review"]=="blocked" for x in result["reports"]))

    def test_wrong_expected(self):
        self.bundle["items"][0]["tests"][0]["expected"]="999"
        self.assertFalse(self.verify()["passed"])

    def test_wrong_unit(self):
        self.bundle["items"][0]["output_unit"]="hour"
        with self.assertRaises(ValueError):
            self.verify()

    def test_activation_rejected(self):
        self.bundle["items"][0]["activation"]="2027-01-01"
        with self.assertRaises(ValueError):
            self.verify()

    def test_approval_rejected(self):
        self.bundle["items"][0]["approval"]="agent"
        with self.assertRaises(ValueError):
            self.verify()

    def test_unknown_proposal(self):
        self.bundle["items"][0]["proposal_id"]="unknown"
        with self.assertRaises(ValueError):
            self.verify()

    def test_duplicate(self):
        self.bundle["items"].append(deepcopy(self.bundle["items"][0]))
        with self.assertRaises(ValueError):
            self.verify()

    def test_denied_source(self):
        next(s for s in self.sources["sources"] if s["id"]=="normattiva-tuir-51")["authorization"]="pending"
        with self.assertRaises(ValueError):
            self.verify()

    def test_missing_assignment(self):
        next(a for a in self.agents["agents"] if a["id"]=="tax")["source_ids"]=[]
        with self.assertRaises(ValueError):
            self.verify()
