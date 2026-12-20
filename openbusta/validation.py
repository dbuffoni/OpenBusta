"""Validate rule artifacts against the canonical repository schema."""
import json
from functools import lru_cache
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker


@lru_cache(maxsize=1)
def _validator():
    schema = json.loads((Path(__file__).resolve().parents[1] / "schemas" / "rule.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate_rule(rule):
    """Raise ValueError for invalid rule artifacts before evaluation."""
    error = next(_validator().iter_errors(rule), None)
    if error is not None:
        location = "/" + "/".join(str(part) for part in error.absolute_path)
        raise ValueError(f"Invalid rule at {location}: {error.message}") from error
