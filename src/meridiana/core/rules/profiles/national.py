"""Shared declaration and evidence checks for regional building profiles."""
from dataclasses import dataclass, field
import math
import operator

from meridiana.core.rules.profiles.generic.profile import GenericCalendar, GenericProfile
from meridiana.core.rules.types import Facts, Item, StandardRef
from meridiana.i18n import _, N_, current, number


MISSING_DETAIL = N_("Fill in the relevant field in Site properties. The check stays open while the information is missing.")
MEASUREMENT_DETAIL = N_("The check compares the declared measurement with the indicated limit. Confirm the measurement in the project documents.")
EVIDENCE_DETAIL = N_("Record the evidence for the cited provision in the project documents.")
MEASURE_DECIMALS = 6


def _measure(value):
    return number(value, MEASURE_DECIMALS).rstrip("0").rstrip(current().decimal)


When = tuple[tuple[str, str], ...]
_OPERATORS = {"<": (operator.lt, "<"), "<=": (operator.le, "≤"), ">": (operator.gt, ">"), ">=": (operator.ge, "≥")}


def _applies(when, answers):
    return all(answers.get(key) in codes.split("|") for key, codes in when)


@dataclass
class DeclaredItem(Item):
    """Stable identifiers for measured or missing data and conditional notes."""
    rule_id: str = ""
    conditions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Choice:
    key: str
    label: str
    options: dict[str, str]
    source: str
    when: When = ()

    def valid(self, value):
        return isinstance(value, str) and (not value or value in self.options)


@dataclass(frozen=True)
class Limit:
    key: str
    label: str
    unit: str
    relation: str
    threshold: float
    source: str
    when: When = ()
    advisory: bool = False

    def valid(self, value):
        return (type(value) in (float, int) and (value == -1 or 0 <= value <= 1e9)
                and math.isfinite(value) and value == round(value, MEASURE_DECIMALS))

    def result(self, value):
        compare, sign = _OPERATORS[self.relation]
        met = compare(value, self.threshold)
        level = ("info" if met else "warn") if self.advisory else ("ok" if met else "fail")
        text = _("{label}: {value} {unit} ({relation} {limit} {unit})").format(
            label=_(self.label), value=_measure(value), unit=self.unit,
            relation=sign, limit=_measure(self.threshold))
        return DeclaredItem(level, "rules", text, self.source, ("site",), detail=_(MEASUREMENT_DETAIL), rule_id=self.key)


@dataclass(frozen=True)
class Note:
    text: str
    source: str
    when: When = ()
    level: str = "info"


@dataclass(frozen=True)
class Country:
    id: str
    name: str
    timezone: str
    scope: str
    fields: tuple[Choice | Limit, ...]
    notes: tuple[Note, ...]
    standards: tuple[StandardRef, ...]

    def validate(self, values):
        if not isinstance(values, dict):
            raise ValueError("rules")
        for spec in self.fields:
            if spec.key in values and not spec.valid(values[spec.key]):
                raise ValueError(f"rules.{spec.key}: {values[spec.key]!r}")

    def _active(self, values, answers):
        # A stored answer below a closed branch must never activate another check.
        for spec in self.fields:
            if _applies(spec.when, answers):
                value = values.get(spec.key)
                if isinstance(spec, Choice) and value and spec.valid(value):
                    answers[spec.key] = value
                yield spec

    def visible(self, values):
        return tuple(self._active(values, {}))

    def declarations(self, values):
        rows = []
        for spec in self.visible(values):
            value = values.get(spec.key)
            row = {"id": spec.key, "label": _(spec.label), "source": spec.source,
                   "value": value if spec.valid(value) and value not in ("", -1) else None}
            if isinstance(spec, Choice) and row["value"] is not None:
                row["choice"] = _(spec.options[value])
            elif isinstance(spec, Limit):
                row.update(unit=spec.unit, relation=spec.relation, threshold=spec.threshold, advisory=spec.advisory)
            rows.append(row)
        return rows

    def findings(self, values):
        answers = {}
        items = []
        for spec in self._active(values, answers):
            value = values.get(spec.key)
            if not spec.valid(value) or value in ("", -1):
                items.append(DeclaredItem("warn", "rules", _("Missing declared data: {data}").format(data=_(spec.label)),
                                          spec.source, ("site",), detail=_(MISSING_DETAIL), rule_id=spec.key))
            elif isinstance(spec, Limit):
                items.append(spec.result(value))
        items.extend(DeclaredItem(note.level, "rules", _(note.text), note.source, ("site",), detail=_(EVIDENCE_DETAIL),
                                  conditions=tuple(key for key, _ in note.when))
                     for note in self.notes if _applies(note.when, answers))
        return items


@dataclass
class DeclaredFacts(Facts):
    declarations: dict = field(default_factory=dict)


class DeclaredProfile(GenericProfile):
    checks_before_layout = True

    def facts(self, project, results=None, energy=None, inverter=None):
        common = super().facts(project, results, energy, inverter)
        return DeclaredFacts(**vars(common), declarations=dict(project.rules or {}))


@dataclass(frozen=True, kw_only=True)
class NationalProfile(DeclaredProfile):
    country: Country = field(compare=False)

    @property
    def name(self):
        return self.country.name

    def calendar(self):
        return GenericCalendar(default_timezone=self.country.timezone)

    def standards(self):
        return (*super().standards(), *self.country.standards)

    def text(self, key):
        return _(self.country.scope) if key == "scope" else super().text(key)

    def validate_inputs(self, raw):
        self.country.validate(raw.get("rules", {}))

    def rule_items(self, facts):
        return self.country.findings(facts.declarations)
