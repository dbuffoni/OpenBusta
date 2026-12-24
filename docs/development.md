# Development

Python 3.12. Install dependencies with `python -m pip install -r requirements.txt`. Run `python -m unittest discover -s tests -v` from the repository root. Every evaluation validates the rule against the canonical Draft 2020-12 JSON Schema, including URI and date-time formats. Invalid artifacts raise ValueError before execution. Schema validation is structural, not legal approval; interval ordering and applicability remain engine checks. The validator currently expects a source checkout; packaging and a full transitive dependency lock remain future work. Use feature branches and reviewed pull requests. Never commit secrets, real payroll records or unapproved normative rules. Synthetic fixtures only. Licensing remains to be decided by the owner.

## Parameter registry

The standalone `ParameterRegistry` resolves immutable decimal-string parameter versions by key, effective time and knowledge time, using half-open timezone-aware intervals. Missing or ambiguous matches fail closed. Sources are mandatory. The evaluator accepts either an inline `body.parameter` or a `body.parameter_ref` (exactly one). References require an explicit `registry=` argument and resolve using the same effective and knowledge timestamps as the rule. The trace includes parameter key, version and source. Existing inline rules retain their output shape. Normative sourcing and persistence remain open.

Malformed decimal strings in the parameter registry raise ValueError, consistent with non-finite values. No change to the expression language or accepted numeric values is intended.
