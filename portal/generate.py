"""Build static portal from reviewed repository content and synthetic tests."""
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from openbusta.engine import evaluate
from openbusta.parameters import Parameter, ParameterRegistry

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

def main():
    out = ROOT / "portal" / "_site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_bytes((ROOT / "portal/index.html").read_bytes())
    status = json.loads((ROOT / "portal/status.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        outcomes = Path(tmp) / "outcomes.json"
        run = subprocess.run([sys.executable, str(ROOT / "portal/run_cases.py"), str(outcomes)], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONPATH": str(ROOT)})
        observed = json.loads(outcomes.read_text()) if outcomes.exists() else {}
    descriptions = json.loads((ROOT / "portal/cases.json").read_text())
    cases = [{"id": key, "status": value, "description": descriptions.get(key)}
             for key, value in sorted(observed.items())]
    missing = sorted(set(observed) - set(descriptions))
    obsolete = sorted(set(descriptions) - set(observed))
    if missing or obsolete:
        print("Test catalog mismatch:", missing, obsolete)
    catalog_ok = not missing and not obsolete and bool(observed)
    artifacts = []
    for name in git("ls-files").splitlines():
        p = Path(name)
        if p.parts[0] not in {"examples", "schemas", "openbusta", "tests", "corpus", "agents"} or p.suffix not in {".py", ".json"}:
            continue
        artifacts.append({"path":name,"content":(ROOT / p).read_text()})
    rule = json.loads((ROOT / "examples/synthetic-rule.json").read_text())
    demos = []
    for case in rule["golden_tests"]:
        facts = {"scenario":"demo","amount":case["input"]}
        try:
            actual = evaluate(rule, facts, "2026-06-01T00:00:00Z", "2026-06-01T00:00:00Z")
            demos.append({"rule":rule["id"],"facts":facts,"expected":case["expected"],"actual":actual,"passed":actual["result"] == case["expected"]})
        except Exception as exc:
            demos.append({"rule":rule["id"],"facts":facts,"expected":case["expected"],"error":str(exc),"passed":False})
    # Real engine executions with fictional rates and a retroactive revision.
    from copy import deepcopy
    reference = deepcopy(rule)
    reference["body"].pop("parameter")
    reference["body"]["parameter_ref"] = "synthetic.rate"
    start, change = "2026-01-01T00:00:00Z", "2026-06-01T00:00:00Z"
    registry = ParameterRegistry([
        Parameter("synthetic.rate", "1", "0.10", start, None, start, change, "synthetic fixture"),
        Parameter("synthetic.rate", "2", "0.12", start, None, change, None, "synthetic fixture"),
    ])
    for known, expected in [("2026-05-01T00:00:00Z", "10.00"), (change, "12.00")]:
        facts = {"scenario": "demo", "amount": "100"}
        actual = evaluate(reference, facts, "2026-03-01T00:00:00Z", known, registry=registry)
        demos.append({"rule": "synthetic.rate", "facts": facts, "expected": expected,
                      "actual": actual, "passed": actual["result"] == expected})
    from openbusta.synthetic_payroll import run_cases, load_corpus
    payroll = run_cases()
    corpus = load_corpus()
    proposals = [item for p in sorted((ROOT / "corpus/staging").glob("proposals-*.json")) for item in json.loads(p.read_text())["items"]]
    approved = json.loads((ROOT / "corpus/approved/manifest.json").read_text())
    from openbusta.staging import inventory
    staging = inventory()
    report = {"staging":staging,"payroll":payroll,"corpus":{"version":corpus["version"],"rules":corpus["rules"],"parameters":corpus["parameters"],"research_links":corpus["research_links"],"proposals":proposals,"approved":approved},"generated":datetime.now(timezone.utc).isoformat(),"commit":git("rev-parse","HEAD"),"history":git("log","-30","--date=short","--pretty=format:%ad %h %s"),"status":status,"artifacts":artifacts,"demos":demos,"tests":{"status":"PASS" if run.returncode == 0 else "FAIL","output":run.stdout,"cases":cases,"catalog_ok":catalog_ok}}
    (out / "report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    return int(run.returncode != 0 or not catalog_ok or not all(x["passed"] for x in demos + payroll) or not staging["passed"])

if __name__ == "__main__":
    raise SystemExit(main())
