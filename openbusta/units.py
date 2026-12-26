"""Static dimensional algebra for the explicitly versioned synthetic DSL v3."""
import ast
from .expressions import compile_expression

# Hours and days intentionally distinct: no implicit working-day conversion.
_BASE = {"1": (0, 0, 0), "EUR": (1, 0, 0), "hour": (0, 1, 0),
         "day": (0, 0, 1), "EUR/hour": (1, -1, 0), "EUR/day": (1, 0, -1)}
_SCALAR = _BASE["1"]

def dimension(unit):
    if unit not in _BASE:
        raise ValueError("Unsupported unit: " + unit)
    return _BASE[unit]

def infer_dimension(source, units):
    tree, names = compile_expression(source, "3")
    if set(units) != names:
        raise ValueError("Unit declarations must match references")
    resolved = {name: dimension(unit) for name, unit in units.items()}

    def same(a, b):
        if a != b:
            raise ValueError("Incompatible dimensions")
        return a

    def walk(node):
        kind = node[0]
        if kind == "number":
            return _SCALAR
        if kind == "name":
            return resolved[node[1]]
        if kind == "unary":
            return walk(node[2])
        if kind == "compare":
            same(walk(node[2]), walk(node[3]))
            return None
        if kind == "if":
            walk(node[1])
            return same(walk(node[2]), walk(node[3]))
        if kind == "binary":
            a, b = walk(node[2]), walk(node[3])
            if node[1] in (ast.Add, ast.Sub):
                return same(a, b)
            sign = 1 if node[1] is ast.Mult else -1
            return tuple(x + sign*y for x, y in zip(a, b))
        name, args = node[1], [walk(arg) for arg in node[2]]
        if name == "abs":
            return args[0]
        if name == "round_amount":
            same(args[1], _SCALAR)
            return args[0]
        if name == "prorata":
            same(args[1], args[2])
            return args[0]
        if name == "progressive_two":
            same(args[0], args[1])
            same(args[2], _SCALAR)
            same(args[3], _SCALAR)
            return args[0]
        if name not in ("min", "max", "clamp"):
            raise ValueError("Missing dimensional signature")
        for arg in args[1:]:
            same(args[0], arg)
        return args[0]
    return walk(tree)

def validate_dimensions(rule, symbols):
    body = rule["body"]
    _, names = compile_expression(body["expression"], "3")
    if names != set(body["symbols"]):
        raise ValueError("Symbol declarations must match references")
    units = {name: symbols.validate_binding(name, binding).unit
             for name, binding in body["symbols"].items()}
    output = symbols.resolve(rule.get("output", ""))
    if output.category != "derived" or output.source != output.name:
        raise ValueError("Invalid output symbol")
    if infer_dimension(body["expression"], units) != dimension(output.unit):
        raise ValueError("Output dimension mismatch")
    return output.unit
