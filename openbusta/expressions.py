"""Bounded decimal expression DSL v1; never executes Python code."""
import ast
import re
from decimal import Decimal, DecimalException, Context, localcontext, ROUND_HALF_EVEN
from .functions import FUNCTIONS, FUNCTION_CATALOG, CONTEXT

VERSION = "1"
_NUMBER = re.compile(r"-?[0-9]+(?:\.[0-9]+)?\Z")
_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
_CONTEXT = CONTEXT

def decimal_value(raw):
    if not isinstance(raw, str) or len(raw) > 100 or not _NUMBER.fullmatch(raw):
        raise ValueError("Bounded decimal string required")
    return Decimal(raw)

def compile_expression(source, version="1"):
    if version not in ("1", "2", "3"):
        raise ValueError("Unknown DSL version")
    if not isinstance(source, str) or not source or len(source) > 1024:
        raise ValueError("Invalid expression length")
    try:
        tree = ast.parse(source, mode="eval").body
    except (SyntaxError, RecursionError, ValueError) as exc:
        raise ValueError("Invalid expression syntax") from exc
    names = set()
    count = 0

    def compile_node(node, depth=0):
        nonlocal count
        count += 1
        if depth > 24 or count > 128:
            raise ValueError("Expression complexity limit")
        if isinstance(node, ast.Constant):
            literal = ast.get_source_segment(source, node)
            if type(node.value) not in (int, float):
                raise ValueError("Unsupported literal")
            return ("number", decimal_value(literal))
        if isinstance(node, ast.Name) and _NAME.fullmatch(node.id):
            names.add(node.id)
            return ("name", node.id)
        if isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            return ("unary", type(node.op), compile_node(node.operand, depth+1))
        if isinstance(node, ast.BinOp) and type(node.op) in (ast.Add, ast.Sub, ast.Mult, ast.Div):
            return ("binary", type(node.op), compile_node(node.left, depth+1),
                    compile_node(node.right, depth+1))
        if version in ("2", "3") and isinstance(node, ast.IfExp):
            condition = compile_node(node.test, depth+1)
            yes, no = compile_node(node.body, depth+1), compile_node(node.orelse, depth+1)
            if condition[0] != "compare" or yes[0] == "compare" or no[0] == "compare":
                raise ValueError("Condition requires comparison and decimal branches")
            return ("if", condition, yes, no)
        if version in ("2", "3") and isinstance(node, ast.Compare) and len(node.ops) == 1:
            if type(node.ops[0]) not in (ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq):
                raise ValueError("Unsupported comparison")
            return ("compare", type(node.ops[0]), compile_node(node.left, depth+1),
                    compile_node(node.comparators[0], depth+1))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if (version == "1" and name not in ("min", "max", "abs")) or (version != "3" and name in ("prorata", "progressive_two")) or name not in FUNCTIONS or node.keywords or len(node.args) != FUNCTIONS[name][0]:
                raise ValueError("Unknown function or invalid signature")
            return ("call", name, tuple(compile_node(arg, depth+1) for arg in node.args))
        raise ValueError("Unsupported expression construct")

    compiled = compile_node(tree)
    def check(node, expected="decimal"):
        kind = node[0]
        if (kind == "compare") != (expected == "boolean"):
            raise ValueError("Expression type mismatch")
        if kind in ("binary", "compare"):
            check(node[2])
            check(node[3])
        elif kind == "unary":
            check(node[2])
        elif kind == "call":
            for arg in node[2]:
                check(arg)
        elif kind == "if":
            check(node[1], "boolean")
            check(node[2])
            check(node[3])
    check(compiled)
    return compiled, frozenset(names)

def evaluate_expression(source, bindings, version="1"):
    tree, names = compile_expression(source, version)
    if set(bindings) != names:
        raise ValueError("Expression bindings must match references exactly")
    values = {name: decimal_value(raw) for name, raw in bindings.items()}

    def run(node):
        kind = node[0]
        if kind == "number":
            return node[1]
        if kind == "name":
            return values[node[1]]
        if kind == "unary":
            value = run(node[2])
            return +value if node[1] is ast.UAdd else -value
        if kind == "if":
            return run(node[2] if run(node[1]) else node[3])
        if kind == "compare":
            from operator import lt, le, gt, ge, eq, ne
            ops = {ast.Lt: lt, ast.LtE: le, ast.Gt: gt, ast.GtE: ge,
                   ast.Eq: eq, ast.NotEq: ne}
            return ops[node[1]](run(node[2]), run(node[3]))
        if kind == "call":
            return FUNCTIONS[node[1]][1](*(run(arg) for arg in node[2]))
        left, right = run(node[2]), run(node[3])
        op = node[1]
        if op is ast.Add:
            return left + right
        if op is ast.Sub:
            return left - right
        if op is ast.Mult:
            return left * right
        return left / right

    try:
        with localcontext(_CONTEXT):
            result = +run(tree)
            if not result.is_finite():
                raise ValueError("Non-finite result")
            return result
    except DecimalException as exc:
        raise ValueError("Invalid decimal operation") from exc
