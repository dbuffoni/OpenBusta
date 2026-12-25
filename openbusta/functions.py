"""Pure decimal functions and their versioned signatures."""
from decimal import Decimal, Context, localcontext, ROUND_HALF_EVEN
from types import MappingProxyType

VERSION = "2"
CONTEXT = Context(prec=50, rounding=ROUND_HALF_EVEN, Emin=-999, Emax=999)

def round_amount(value, places):
    if places != places.to_integral_value() or not 0 <= places <= 12:
        raise ValueError("Rounding places must be an integer from 0 to 12")
    with localcontext(CONTEXT):
        return value.quantize(Decimal(1).scaleb(-int(places)))

def clamp(value, lower, upper):
    if lower > upper:
        raise ValueError("Invalid clamp interval")
    return min(max(value, lower), upper)

FUNCTIONS = MappingProxyType({
    "min": (2, min), "max": (2, max), "abs": (1, abs),
    "clamp": (3, clamp), "round_amount": (2, round_amount),
})
_DESCRIPTIONS = {"min": "Minimum", "max": "Maximum", "abs": "Absolute value",
                 "clamp": "Bounded value", "round_amount": "Explicit half-even rounding"}
FUNCTION_CATALOG = MappingProxyType({
    name: MappingProxyType({"version": VERSION if name in ("clamp", "round_amount") else "1",
                            "arity": arity, "type": "decimal",
                            "argument_types": ("decimal",) * arity,
                            "result_type": "decimal", "description": _DESCRIPTIONS[name]})
    for name, (arity, _) in FUNCTIONS.items()
})
