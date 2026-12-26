# Development

Python 3.12. Install dependencies with `python -m pip install -r requirements.txt`. Run `python -m unittest discover -s tests -v` from the repository root. Every evaluation validates the rule against the canonical Draft 2020-12 JSON Schema, including URI and date-time formats. Invalid artifacts raise ValueError before execution. Schema validation is structural, not legal approval; interval ordering and applicability remain engine checks. The validator currently expects a source checkout; packaging and a full transitive dependency lock remain future work. Use feature branches and reviewed pull requests. Never commit secrets, real payroll records or unapproved normative rules. Synthetic fixtures only. Licensing remains to be decided by the owner.

## Parameter registry

The standalone `ParameterRegistry` resolves immutable decimal-string parameter versions by key, effective time and knowledge time, using half-open timezone-aware intervals. Missing or ambiguous matches fail closed. Sources are mandatory. The evaluator accepts either an inline `body.parameter` or a `body.parameter_ref` (exactly one). References require an explicit `registry=` argument and resolve using the same effective and knowledge timestamps as the rule. The trace includes parameter key, version and source. Existing inline rules retain their output shape. Normative sourcing and persistence remain open.

Malformed decimal strings in the parameter registry raise ValueError, consistent with non-finite values. No change to the expression language or accepted numeric values is intended.

## Symbolic expressions — provisional DSL v1

An expression body has operation "expression", dsl_version "1", expression text,
and a symbols object mapping each referenced name to exactly one input or
parameter_ref. Example: max(0, base - 20) * rate. Only synthetic rules execute.
The initial parser uses Python's standard-library AST as a provisional syntax
frontend, then compiles a strictly allowlisted representation; no eval or exec.
No new dependency. This is not the final Rule Engine/Lark benchmark decision.
Supported operators: +, -, *, /, unary +/-; min/max (two arguments), abs (one).
Numeric literals are read from source as Decimal strings, never from binary floats.
Bounded input length, depth, node count, decimal length and exponent context;
50 significant digits, ROUND_HALF_EVEN, no automatic monetary quantization.
Missing/extra symbols, unknown functions, unsupported syntax and arithmetic
errors fail closed. Trace includes parameter provenance, values and DSL version.
The per-rule symbol declarations and function metadata are a first contract,
not yet a global versioned catalog with units or a full type system.
Conditions, comparisons, explicit rounding, dependency orchestration,
expression golden-test schema and parser comparison remain follow-up work.

## DSL v2 and synthetic rule graph

The new DSL version is explicit; v1 retains its previous allowed syntax.
V2 adds a single decimal comparison in a conditional expression
(e.g. 10 if base > 0 else 0), lazy branches, clamp and round_amount
with half-even rounding and integer scale 0–12. Comparisons are boolean,
not decimal operands. Function metadata is separate from the interpreter.
The SymbolRegistry supplies immutable definitions of decimal symbols,
categories, source, unit, description and version; v2 bindings must match.
Units are traced metadata, not dimensional arithmetic checks yet.
Derived outputs use output on the rule and derived_ref in bindings.
The orchestrator selects applicable synthetic v2 rules, derives edges
from validated references (including conditional branches), rejects
missing/duplicate producers and cycles, and executes in deterministic
topological order. Transitive impact is available from the dependency map.
All required producers must be present in the supplied scenario; no
automatic normative precedence, no partial-result success. Catalog
persistence, snapshot hashes, richer types, unit algebra, complete
function coverage and parser benchmarking remain open.
PR #11 is integrated in main; this replacement for closed PR #12 targets main directly.

## DSL v3: checked dimensions and synthetic accounting functions

V1/v2 semantics are unchanged. V3 requires a declared derived output and a
symbol catalog. Static checks use EUR, hour, day, EUR/hour, EUR/day and
dimensionless 1. Hours and days are distinct; no implicit conversions.
Literals are dimensionless (including zero); monetary constants must be
declared as symbols. Addition, comparisons, branch results and compatible
function arguments require identical dimensions. Multiplication and division
combine dimensions; the output must match its declared unit. Both branches
are checked even though evaluation is lazy. A v3 graph consumer may not depend
on a v2 producer. Prorata(amount, part, whole) and progressive_two(base,
threshold, low_rate, high_rate) use explicit decimal inputs and no statutory
defaults. Rounding is explicit, half-even. No full unit conversion,
currency conversion, legal rounding policy or parameter-source unit metadata
is implied. See docs/daily-roadmap.md for daily acceptance criteria.
