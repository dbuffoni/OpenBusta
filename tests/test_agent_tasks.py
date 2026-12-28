import unittest
from openbusta.agent_tasks import prepare, validate_result, run, chatgpt_packet, OpenAIResponses

class AgentTaskTests(unittest.TestCase):
    def setUp(self):
        self.registry={"agents":[{"id":"tax","enabled":True,"source_ids":["s"],"mission":"tax",
            "prompt_version":1,"model":"test-model","max_output_tokens":100}]}
        self.sources={"sources":[{"id":"s","authorization":"approved"}]}
        self.evidence=[{"id":"e","source_id":"s","anchor":"art. synthetic","text":"fixture"}]
    def packet(self):
        return prepare("tax","t","question",self.evidence,self.registry,self.sources)
    def test_denied_source(self):
        self.sources["sources"][0]["authorization"]="pending"
        with self.assertRaises(ValueError): self.packet()
    def test_disabled_agent(self):
        self.registry["agents"][0]["enabled"]=False
        with self.assertRaises(ValueError): self.packet()
    def test_unknown_evidence(self):
        with self.assertRaises(ValueError):
            validate_result(self.packet(),{"findings":["x"],"gaps":[],"evidence_ids":["fake"]})
    def test_no_approval(self):
        with self.assertRaises(ValueError):
            validate_result(self.packet(),{"findings":[],"gaps":[],"evidence_ids":[],"status":"approved"})
    def test_portable(self):
        class Fake:
            def generate(self,envelope):
                return {"findings":["synthetic"],"gaps":[],"evidence_ids":["e"]}
        packet=self.packet()
        self.assertIn("fixture",chatgpt_packet(packet))
        self.assertEqual(run(packet,Fake())["status"],"draft")
    def test_openai_adapter(self):
        class Responses:
            def create(self, **kwargs):
                assert kwargs["store"] is False
                assert kwargs["text"]["format"]["strict"]
                return type("Response",(),{"status":"completed","output_text":'{"findings":[],"gaps":["missing"],"evidence_ids":[]}'})()
        client=type("Client",(),{"responses":Responses()})()
        self.assertEqual(run(self.packet(),OpenAIResponses(client))["status"],"draft")
