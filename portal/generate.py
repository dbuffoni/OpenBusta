"""Build static portal from reviewed repository content and synthetic tests."""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from openbusta.engine import evaluate

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

def main():
    out = ROOT / "portal" / "_site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_bytes((ROOT / "portal/index.html").read_bytes())
    status = json.loads((ROOT / "portal/status.json").read_text())
    run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    artifacts = []
    for name in git("ls-files").splitlines():
        p = Path(name)
        if p.parts[0] not in {"examples", "schemas", "openbusta", "tests"} or p.suffix not in {".py", ".json"}:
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
    report = {"generated":datetime.now(timezone.utc).isoformat(),"commit":git("rev-parse","HEAD"),"history":git("log","-30","--date=short","--pretty=format:%ad %h %s"),"status":status,"artifacts":artifacts,"demos":demos,"tests":{"status":"PASS" if run.returncode == 0 else "FAIL","output":run.stdout}}
    (out / "report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    return int(run.returncode != 0 or not all(x["passed"] for x in demos))

if __name__ == "__main__":
    raise SystemExit(main())
