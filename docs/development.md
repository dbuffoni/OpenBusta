# Development

Python 3.12. Install dependencies with `python -m pip install -r requirements.txt`. Run `python -m unittest discover -s tests -v` from the repository root. Every evaluation validates the rule against the canonical Draft 2020-12 JSON Schema, including URI and date-time formats. Invalid artifacts raise ValueError before execution. Schema validation is structural, not legal approval; interval ordering and applicability remain engine checks. The validator currently expects a source checkout; packaging and a full transitive dependency lock remain future work. Use feature branches and reviewed pull requests. Never commit secrets, real payroll records or unapproved normative rules. Synthetic fixtures only. Licensing remains to be decided by the owner.

## Parameter registry

The standalone `ParameterRegistry` resolves immutable decimal-string parameter versions by key, effective time and knowledge time, using half-open timezone-aware intervals. Missing or ambiguous matches fail closed. Sources are mandatory. The registry does not yet replace the evaluator's inline synthetic parameter; schema integration and normative sourcing remain open.
