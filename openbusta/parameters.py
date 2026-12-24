"""Bitemporal synthetic parameter registry; no statutory values."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from .engine import instant, active


@dataclass(frozen=True)
class Parameter:
    key: str
    version: str
    value: str
    valid_from: str
    valid_to: str | None
    known_from: str
    known_to: str | None
    source: str

    def __post_init__(self):
        if not all(isinstance(x, str) and x.strip()
                   for x in (self.key, self.version, self.value, self.source)):
            raise ValueError("Nonempty strings required")
        try:
            number = Decimal(self.value)
        except InvalidOperation as exc:
            raise ValueError("Invalid decimal parameter") from exc
        if not number.is_finite():
            raise ValueError("Finite decimal required")
        for start, end in ((self.valid_from, self.valid_to),
                           (self.known_from, self.known_to)):
            if end is not None and instant(end) <= instant(start):
                raise ValueError("Invalid interval")
            instant(start)

    def applies(self, valid_at, known_at):
        return (active({"from": self.valid_from, "to": self.valid_to}, valid_at)
                and active({"from": self.known_from, "to": self.known_to}, known_at))


class ParameterRegistry:
    def __init__(self, parameters):
        self._parameters = tuple(parameters)
        if not all(isinstance(p, Parameter) for p in self._parameters):
            raise TypeError("Parameter instances required")
        identities = [(p.key, p.version) for p in self._parameters]
        if len(set(identities)) != len(identities):
            raise ValueError("Duplicate parameter version")

    def resolve(self, key, valid_at, known_at):
        valid, known = instant(valid_at), instant(known_at)
        matches = [p for p in self._parameters
                   if p.key == key and p.applies(valid, known)]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one parameter for {key}; found {len(matches)}")
        return matches[0]
