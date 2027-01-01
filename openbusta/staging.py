"""Technical verification of hypothetical formulas, never statutory approval."""
import json
from pathlib import Path
from decimal import Decimal
from .expressions import evaluate_expression, decimal_value
from .units import infer_dimension, dimension

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"proposal_id","proposal_revision","revision","status","dsl_version",
          "expression","units","output_unit","tests","evidence_status","valid_time",
          "approval","activation"}

def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

def inventory():
    proposals = [p for f in sorted((ROOT / "corpus/staging").glob("proposals-*.json"))
                 for p in json.loads(f.read_text(encoding="utf-8"))["items"]]
    return verify(read("corpus/staging/formalizations-v1.json"), proposals,
                  read("corpus/sources.json"), read("agents/registry.json"))

def verify(bundle, proposals, sources, agents):
    if (bundle.get("kind"),bundle.get("version"),bundle.get("test_data")) != (
            "non_executable_formalization_candidates",1,"fictional_only"):
        raise ValueError("Invalid staging bundle")
    index = {(p["id"],p["revision"]):p for p in proposals}
    if len(index) != len(proposals):
        raise ValueError("Duplicate proposal revision")
    source_index = {s["id"]:s for s in sources["sources"]}
    agent_index = {a["id"]:a for a in agents["agents"]}
    seen, reports = set(), []
    for item in bundle["items"]:
        if set(item) != FIELDS or item["status"] != "draft" or item["dsl_version"] != "3" or (
            item["evidence_status"] != "not_verified" or any(item[k] is not None for k in
            ("valid_time","approval","activation"))):
            raise ValueError("Unsafe or malformed staging candidate")
        key = (item["proposal_id"],item["proposal_revision"])
        if key in seen or key not in index or type(item["revision"]) is not int or item["revision"] < 1:
            raise ValueError("Duplicate or unknown candidate")
        seen.add(key)
        p = index[key]
        source = source_index.get(p["source_id"],{})
        agent = agent_index.get(p["agent_id"],{})
        if (p["status"] != "draft" or p["review"] != "pending" or p["activation"] is not None
            or source.get("authorization") != "approved" or source.get("kind") != "document"
            or not agent.get("enabled") or p["source_id"] not in agent.get("source_ids",[])
            or not p["anchor"] or not p["uncertainties"]):
            raise ValueError("Untraceable staging candidate")
        if infer_dimension(item["expression"],item["units"]) != dimension(item["output_unit"]):
            raise ValueError("Output dimension mismatch")
        if not item["tests"]:
            raise ValueError("Fictional tests required")
        results, test_ids = [], set()
        for case in item["tests"]:
            if set(case) != {"id","values","expected"} or not case["id"] or case["id"] in test_ids:
                raise ValueError("Invalid test identity")
            test_ids.add(case["id"])
            actual = evaluate_expression(item["expression"],case["values"],"3")
            expected = decimal_value(case["expected"])
            results.append({**case,"actual":str(actual),"passed":actual == expected})
        reports.append({"proposal_id":key[0],"proposal_revision":key[1],
                        "source_id":p["source_id"],"expression":item["expression"],
                        "units":item["units"],"output_unit":item["output_unit"],
                        "tests":results,"passed":all(t["passed"] for t in results),
                        "legal_review":"blocked","blockers":["Acquisire e verificare versione integrale della fonte",
                        "Definire decorrenza, condizioni e parametri","Revisione indipendente e approvazione umana",
                        *p["uncertainties"]]})
    return {"reports":reports,"unformalized":[p["id"] for k,p in index.items() if k not in seen],
            "passed":bool(reports) and all(r["passed"] for r in reports),
            "approved":0}

if __name__ == "__main__":
    report = inventory()
    print(json.dumps(report,ensure_ascii=False,indent=2))
    raise SystemExit(not report["passed"])
