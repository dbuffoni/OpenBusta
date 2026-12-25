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
