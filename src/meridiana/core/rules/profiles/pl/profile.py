"""Polish building regulation of 20 November 2026, Dz.U. 2026 poz. 1579."""
from dataclasses import dataclass, field
import math

from meridiana.core.rules.profiles.generic.profile import GenericCalendar, GenericProfile
from meridiana.core.rules.types import Facts, Item, StandardRef
from meridiana.i18n import _, N_, number

ACT = "Dz.U. 2026 poz. 1579"
MISSING_DETAIL = N_("Fill in the relevant field in Site properties. The check stays open while the information is missing.")
MEASUREMENT_DETAIL = N_("The check compares the declared measurement with the indicated limit. Confirm the measurement in the project documents.")
EVIDENCE_DETAIL = N_("Record the evidence for the cited provision in the project documents.")
TRANSITION = f"{ACT}, §§ 394–395, p. 136"
REGIMES = {"": N_("not stated"), "current": N_("2026 regulation applies"), "earlier": N_("Earlier regime applies")}
ROOFS = {"": N_("not stated"), "none": N_("No rooftop PV"), "one": N_("One sector"), "multiple": N_("Multiple sectors")}
SCOPE = N_("Poland: building PV installations. Grid connection, incentives and full regulatory conformity require separate assessment.")


@dataclass(frozen=True)
class DeclaredLimit:
    key: str
    label: str
    unit: str
    limit: float
    relation: str
    clause: str
    positive: bool = False

    @property
    def source(self):
        return f"{ACT}, {self.clause}"

    def check(self, values):
        value = values.get(self.key, -1)
        if value == -1:
            return Item("warn", "rules", _("Missing declared data: {data}").format(data=_(self.label)),
                        self.source, ("site",), detail=_(MISSING_DETAIL))
        if self.relation == "<":
            ok, pattern = value < self.limit, _("{label}: {value} {unit} (< {limit} {unit})")
        elif self.relation == "≤":
            ok, pattern = value <= self.limit, _("{label}: {value} {unit} (≤ {limit} {unit})")
        else:
            ok, pattern = value >= self.limit, _("{label}: {value} {unit} (≥ {limit} {unit})")
        return Item("ok" if ok else "fail", "rules",
                    pattern.format(label=_(self.label), value=number(value, 2), unit=self.unit, limit=number(self.limit, 0)),
                    self.source, ("site",), detail=_(MEASUREMENT_DETAIL))


SECTORS = (
    DeclaredLimit("pl_sector_area", N_("Largest declared sector area"), "m²", 1600, "≤", "§ 306 pkt 2, p. 110", True),
    DeclaredLimit("pl_sector_span", N_("Longest declared sector span"), "m", 40, "≤", "§ 306 pkt 2, p. 110", True),
    DeclaredLimit("pl_sector_gap", N_("Smallest declared gap between sectors"), "m", 5, "≥", "§ 306 pkt 3, p. 110"),
)

METHODS = {"": N_("not stated"), "voltage": N_("Sustained DC voltage reduction"), "switch": N_("Compliant switching of indoor DC wiring")}
SHUTDOWN = (
    DeclaredLimit("pl_dc_voltage", N_("Maintained voltage outside the module zone"), "V", 30, "<", "§ 304 ust. 1 pkt 1, p. 109"),
    DeclaredLimit("pl_dc_time", N_("Time to reach maintained voltage"), "s", 30, "≤", "§ 304 ust. 1 pkt 1, p. 109"),
)


def declared_limits(values):
    roof = values.get("pl_roof")
    if roof in ("one", "multiple"):
        yield from SECTORS if roof == "multiple" else SECTORS[:2]
    if values.get("pl_shutdown") == "voltage":
        yield from SHUTDOWN


DOCUMENTARY = (
    ("§§ 303–304, pp. 109–110", N_("DC routing, lightning and bonding. Verify the rescue shutdown method and its controls.")),
    ("§ 304 ust. 1, p. 109", N_("For rescue shutdown, verify either maintained DC voltage below 30 V within 30 s outside the module zone, or compliant switching of indoor DC wiring.")),
    ("§ 305, p. 110", N_("Check inverter and switchboard siting, insulation monitoring, arc protection and smoke detection.")),
    ("§ 306 pkt 1, 4–7, p. 110", N_("Check roof construction, fire walls, openings, smoke vents and module test evidence.")),
    ("§§ 307–309, pp. 110–111", N_("Check facade, integrated and balcony installations where applicable, including height limits and exceptions.")),
    ("§ 310, p. 112", N_("Verify building signage and protection against electric shock and mechanical damage outdoors.")),
)


@dataclass
class PolishFacts(Facts):
    declarations: dict = field(default_factory=dict)


@dataclass(frozen=True)
class PolishProfile(GenericProfile):
    name = N_("Poland")
    checks_before_layout = True
    id: str = "pl"

    def standards(self):
        return (*super().standards(), StandardRef(ACT, "2026", "as_implemented",
                "https://eli.gov.pl/eli/DU/2026/1579/ogl"))

    def calendar(self):
        return GenericCalendar(default_timezone="Europe/Warsaw")

    def text(self, key):
        if key == "scope":
            return _(SCOPE)
        return super().text(key)

    def validate_inputs(self, raw):
        values = raw.get("rules") or {}
        for key, options in (("pl_regime", REGIMES), ("pl_roof", ROOFS), ("pl_shutdown", METHODS)):
            value = values.get(key, "")
            if not isinstance(value, str) or value not in options:
                raise ValueError(f"rules.{key}: {value!r}")
        for spec in (*SECTORS, *SHUTDOWN):
            value = values.get(spec.key, -1)
            if type(value) not in (int, float) or not math.isfinite(value) or (
                    value != -1 and (value < 0 or value == 0 and spec.positive)):
                raise ValueError(f"rules.{spec.key}: {value!r}")

    def facts(self, project, results=None, energy=None, inverter=None):
        common = super().facts(project, results, energy, inverter)
        return PolishFacts(**vars(common), declarations=dict(project.rules or {}))

    def rule_items(self, facts):
        values = facts.declarations
        regime = values.get("pl_regime")
        if regime != "current":
            text = _("Earlier regime selected. Assess its requirements separately.") if regime == "earlier" else _("Confirm the applicable regime. Earlier filings or decisions may retain prior rules unless the investor requests the new regulation.")
            return [Item("info" if regime == "earlier" else "warn", "rules", text, TRANSITION, ("site",),
                         detail=_(EVIDENCE_DETAIL) if regime == "earlier" else _(MISSING_DETAIL))]
        roof = values.get("pl_roof")
        items = []
        if not roof:
            items.append(Item("warn", "rules", _("Declare the roof sectors to check their dimensions."),
                              f"{ACT}, § 306, p. 110", ("site",), detail=_(MISSING_DETAIL)))
        items.extend(spec.check(values) for spec in declared_limits(values))
        if not values.get("pl_shutdown"):
            items.append(Item("warn", "rules", _("Missing declared data: {data}").format(data=_("PV emergency shutdown")),
                              f"{ACT}, § 304, pp. 109–110", ("site",), detail=_(MISSING_DETAIL)))
        elif values["pl_shutdown"] == "switch":
            items.append(Item("info", "rules", _("Verify the switching devices, rescue access, markings and interlock with the fire switch where fitted."), f"{ACT}, § 304, pp. 109–110", detail=_(EVIDENCE_DETAIL)))
        for clause, message in DOCUMENTARY:
            if roof == "none" and clause.startswith("§ 306 "):
                continue
            items.append(Item("info", "rules", _(message), f"{ACT}, {clause}", detail=_(EVIDENCE_DETAIL)))
        return items
