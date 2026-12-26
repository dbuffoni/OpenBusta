"""Synthetic rule dependency graph and deterministic multi-rule execution."""
from .engine import evaluate, active, instant
from .expressions import compile_expression
from .validation import validate_rule
from .units import validate_dimensions

def plan(rules, facts, valid_at, known_at, symbols):
    selected = {}
    producers = {}
    for rule in rules:
        validate_rule(rule)
        if rule["status"] != "synthetic" or rule["defeated_by"]:
            raise ValueError("Unsupported rule or override")
        if not (active(rule["valid_time"], instant(valid_at)) and
                active(rule["transaction_time"], instant(known_at))):
            continue
        if any(facts.get(k) != v for k, v in rule["scope"]["conditions"].items()):
            continue
        key = rule["id"]
        output = rule.get("output")
        if key in selected or not output or output in producers or output in facts:
            raise ValueError("Missing or ambiguous producer")
        definition = symbols.resolve(output)
        if definition.category != "derived" or definition.source != output:
            raise ValueError("Invalid output symbol")
        if rule["body"].get("dsl_version") not in ("2", "3"):
            raise ValueError("Orchestrator requires DSL v2 or v3")
        selected[key] = rule
        producers[output] = key
    if not selected:
        raise ValueError("No applicable rules")
    dependencies = {}
    for key, rule in selected.items():
        body = rule["body"]
        _, refs = compile_expression(body["expression"], body["dsl_version"])
        if body["dsl_version"] == "3":
            validate_dimensions(rule, symbols)
        if refs != set(body["symbols"]):
            raise ValueError("Symbol declarations must match references")
        dependencies[key] = set()
        for name in sorted(refs):
            binding = body["symbols"][name]
            symbols.validate_binding(name, binding)
            if "derived_ref" in binding:
                ref = binding["derived_ref"]
                if ref not in producers:
                    raise ValueError("Missing producer: " + ref)
                dependencies[key].add(producers[ref])
    # A v3 consumer cannot rely on an unchecked v2 producer.
    for key, deps in dependencies.items():
        if selected[key]["body"]["dsl_version"] == "3" and any(
                selected[dep]["body"]["dsl_version"] != "3" for dep in deps):
            raise ValueError("Checked rule depends on unchecked producer")
    order = []
    remaining = set(selected)
    while remaining:
        ready = sorted(k for k in remaining if dependencies[k].issubset(order))
        if not ready:
            raise ValueError("Cyclic rule dependencies")
        order.extend(ready)
        remaining.difference_update(ready)
    return selected, dependencies, order

def impacted(dependencies, changed):
    affected = set(changed)
    if not affected.issubset(dependencies):
        raise ValueError("Unknown rule")
    while True:
        expanded = affected | {key for key, deps in dependencies.items() if deps & affected}
        if expanded == affected:
            return tuple(sorted(affected))
        affected = expanded

def evaluate_rules(rules, facts, valid_at, known_at, *, symbols, registry=None):
    selected, deps, order = plan(rules, facts, valid_at, known_at, symbols)
    values, traces = {}, []
    for key in order:
        rule = selected[key]
        trace = evaluate(rule, facts, valid_at, known_at, registry=registry,
                         symbols=symbols, derived=values)
        values[rule["output"]] = trace["result"]
        traces.append({**trace, "output": rule["output"]})
    return {"results": values, "order": order, "traces": traces,
            "dependencies": {k: sorted(v) for k, v in deps.items()},
            "symbol_catalog_version": symbols.version}
