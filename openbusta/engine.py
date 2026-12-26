"""Synthetic-only deterministic prototype, not a payroll calculator."""
from datetime import datetime
from .validation import validate_rule
from .expressions import compile_expression, evaluate_expression, VERSION
from .units import validate_dimensions
from decimal import Decimal, localcontext, ROUND_HALF_EVEN


def instant(value):
    result = datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError("Timezone required")
    return result


def active(interval, at):
    start = instant(interval["from"])
    end = instant(interval["to"]) if interval["to"] else None
    if end is not None and end <= start:
        raise ValueError("Invalid interval")
    return start <= at and (end is None or at < end)


def evaluate(rule, facts, valid_at, known_at, *, registry=None, symbols=None, derived=None):
    validate_rule(rule)
    if rule["status"] != "synthetic" or rule["defeated_by"]:
        raise ValueError("Unsupported rule or override")
    if not active(rule["valid_time"], instant(valid_at)) or not active(rule["transaction_time"], instant(known_at)):
        raise ValueError("Rule outside temporal scope")
    for key, value in rule["scope"]["conditions"].items():
        if facts.get(key) != value:
            raise ValueError("Scope mismatch or missing fact")
    body = rule["body"]
    if body["operation"] == "expression":
        return _evaluate_symbolic(rule, facts, valid_at, known_at, registry, symbols, derived)
    if body["operation"] != "multiply":
        raise ValueError("Unsupported operation")
    raw = facts[body["input"]]
    if not isinstance(raw, str):
        raise ValueError("Decimal strings required")
    parameter_trace = {}
    if "parameter_ref" in body:
        if registry is None:
            raise ValueError("Parameter registry required")
        parameter = registry.resolve(body["parameter_ref"], valid_at, known_at)
        rate_value = parameter.value
        parameter_trace = {"parameter_ref": parameter.key,
                           "parameter_version": parameter.version,
                           "parameter_source": parameter.source}
    else:
        rate_value = body["parameter"]
    amount, rate = Decimal(raw), Decimal(rate_value)
    if not amount.is_finite() or not rate.is_finite():
        raise ValueError("Finite decimals required")
    with localcontext() as ctx:
        ctx.prec = max(28, len(amount.as_tuple().digits) + len(rate.as_tuple().digits))
        ctx.rounding = ROUND_HALF_EVEN
        result = amount * rate
    return {"rule_id": rule["id"], "version": rule["version"], "valid_at": valid_at, "known_at": known_at, "input": raw, "parameter": rate_value, "result": str(result), **parameter_trace}

def _evaluate_symbolic(rule, facts, valid_at, known_at, registry, symbols, derived):
    body = rule["body"]
    version = body["dsl_version"]
    _, names = compile_expression(body["expression"], version)
    if version in ("2", "3") and symbols is None:
        raise ValueError("Symbol registry required")
    output_unit = validate_dimensions(rule, symbols) if version == "3" else None
    if set(body["symbols"]) != names:
        raise ValueError("Symbol declarations must match expression references")
    values, trace = {}, {}
    for name in sorted(names):
        symbol = body["symbols"][name]
        definition = symbols.validate_binding(name, symbol) if symbols is not None else None
        if "derived_ref" in symbol:
            key = symbol["derived_ref"]
            if derived is None or key not in derived:
                raise ValueError("Missing derived symbol: " + name)
            values[name] = derived[key]
            trace[name] = {"derived_ref": key, "value": values[name]}
        elif "input" in symbol:
            key = symbol["input"]
            if key not in facts:
                raise ValueError("Missing input symbol: " + name)
            values[name] = facts[key]
            trace[name] = {"input": key, "value": values[name]}
        else:
            if registry is None:
                raise ValueError("Parameter registry required")
            parameter = registry.resolve(symbol["parameter_ref"], valid_at, known_at)
            values[name] = parameter.value
            trace[name] = {"parameter_ref": parameter.key,
                           "parameter_version": parameter.version,
                           "parameter_source": parameter.source,
                           "value": parameter.value}
        if definition is not None:
            symbols.validate_value(name, values[name])
            trace[name].update({"symbol_version": definition.version, "unit": definition.unit})
    result = evaluate_expression(body["expression"], values, version)
    return {"rule_id": rule["id"], "version": rule["version"],
            "valid_at": valid_at, "known_at": known_at,
            "expression": body["expression"], "dsl_version": version,
            "symbols": trace, "result": str(result),
            **({"symbol_catalog_version": symbols.version} if symbols is not None else {}),
            **({"output_unit": output_unit} if output_unit is not None else {})}
