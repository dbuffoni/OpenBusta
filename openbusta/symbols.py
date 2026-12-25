"""Immutable decimal symbol catalog for a synthetic calculation snapshot."""
from dataclasses import dataclass
from types import MappingProxyType
from .expressions import decimal_value

@dataclass(frozen=True)
class Symbol:
    name: str
    category: str
    source: str
    unit: str
    description: str
    version: str = "1"
    type: str = "decimal"

    def __post_init__(self):
        if not all(isinstance(v, str) and v.strip() for v in
                   (self.name, self.source, self.unit, self.description, self.version)):
            raise ValueError("Incomplete symbol definition")
        if self.category not in ("input", "parameter", "derived") or self.type != "decimal":
            raise ValueError("Unsupported symbol category or type")

class SymbolRegistry:
    def __init__(self, symbols, version="1"):
        items = tuple(symbols)
        if not isinstance(version, str) or not version.strip():
            raise ValueError("Catalog version required")
        if any(not isinstance(s, Symbol) for s in items):
            raise ValueError("Symbol definitions required")
        if len({s.name for s in items}) != len(items):
            raise ValueError("Duplicate symbol")
        self._symbols = MappingProxyType({s.name: s for s in items})
        self.version = version

    def resolve(self, name):
        if name not in self._symbols:
            raise ValueError("Unknown symbol: " + name)
        return self._symbols[name]

    def validate_binding(self, name, binding):
        s = self.resolve(name)
        key = {"input": "input", "parameter": "parameter_ref",
               "derived": "derived_ref"}[s.category]
        if binding != {key: s.source}:
            raise ValueError("Symbol binding conflicts with catalog: " + name)
        return s

    def validate_value(self, name, value):
        self.resolve(name)
        return decimal_value(value)
