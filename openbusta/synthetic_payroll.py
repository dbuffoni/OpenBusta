"""Explicitly fictional payroll scenarios; never load normative staging."""
import json
from pathlib import Path
from decimal import Decimal
from .expressions import decimal_value
from .graph import evaluate_rules
from .parameters import Parameter, ParameterRegistry
from .symbols import Symbol, SymbolRegistry

ROOT = Path(__file__).resolve().parents[1]

def load_corpus():
    return json.loads((ROOT / "corpus/synthetic/payroll-v1.json").read_text())

def simulate(gross, valid_at, known_at):
    amount = decimal_value(gross)
    if amount < 0 or amount > Decimal("1000000") or amount.as_tuple().exponent < -2:
        raise ValueError("Synthetic gross must be nonnegative, at most 1000000, cents only")
    corpus = load_corpus()
    if corpus["status"] != "synthetic_only" or any(
        r["status"] != "synthetic" or r["provenance"]["uri"] != "urn:openbusta:synthetic"
        for r in corpus["rules"]
    ) or any(p["source"] != "urn:openbusta:synthetic" for p in corpus["parameters"]):
        raise ValueError("Only synthetic corpus permitted")
    result = evaluate_rules(corpus["rules"], {"scenario":"synthetic_payroll","gross":gross},
                            valid_at, known_at,
                            symbols=SymbolRegistry([Symbol(**s) for s in corpus["symbols"]], corpus["version"]),
                            registry=ParameterRegistry([Parameter(**p) for p in corpus["parameters"]]))
    if set(result["results"]) != {"contributions","taxable","gross_tax","net_tax","net"}:
        raise ValueError("Incomplete payroll scenario")
    return {"status":"synthetic_only","corpus_version":corpus["version"],"gross":gross,**result}

def run_cases():
    reports = []
    for case in load_corpus()["cases"]:
        actual = simulate(case["gross"], case["valid_at"], case["known_at"])
        passed = {k:Decimal(v) for k,v in actual["results"].items()} == {
            k:Decimal(v) for k,v in case["expected"].items()}
        reports.append({**case,"actual":actual,"passed":passed})
    return reports

if __name__ == "__main__":
    reports = run_cases()
    print(json.dumps(reports, indent=2))
    raise SystemExit(not all(r["passed"] for r in reports))
