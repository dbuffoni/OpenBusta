"""Pure decimal functions and their versioned signatures."""
from decimal import Decimal, Context, localcontext, ROUND_HALF_EVEN
from types import MappingProxyType

VERSION = "3"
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

def prorata(amount, part, whole):
    """Synthetic proportional allocation; no contractual convention implied."""
    if whole <= 0 or part < 0 or part > whole:
        raise ValueError("Invalid proportional interval")
    with localcontext(CONTEXT):
        return amount * part / whole

def progressive_two(base, threshold, low_rate, high_rate):
    """Two fictional marginal bands, with explicit inputs and no rounding."""
    if min(base, threshold, low_rate, high_rate) < 0:
        raise ValueError("Negative band inputs")
    with localcontext(CONTEXT):
        return min(base, threshold) * low_rate + max(Decimal(0), base-threshold) * high_rate

FUNCTIONS = MappingProxyType({
    "min": (2, min), "max": (2, max), "abs": (1, abs),
    "clamp": (3, clamp), "round_amount": (2, round_amount),
    "prorata": (3, prorata), "progressive_two": (4, progressive_two),
})
_DESCRIPTIONS = {"min": "Minimum", "max": "Maximum", "abs": "Absolute value",
                 "clamp": "Bounded value", "round_amount": "Explicit half-even rounding",
                 "prorata": "Proportional allocation", "progressive_two": "Two marginal bands"}
FUNCTION_CATALOG = MappingProxyType({
    name: MappingProxyType({"version": "3" if name in ("prorata", "progressive_two") else ("2" if name in ("clamp", "round_amount") else "1"),
                            "arity": arity, "type": "decimal",
                            "argument_types": ("decimal",) * arity,
                            "result_type": "decimal", "description": _DESCRIPTIONS[name]})
    for name, (arity, _) in FUNCTIONS.items()
})
