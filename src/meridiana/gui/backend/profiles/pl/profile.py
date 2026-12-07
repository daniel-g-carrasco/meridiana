"""Polish declarations in the site properties."""
from dataclasses import dataclass

from meridiana.core.rules.profiles.pl.profile import METHODS, REGIMES, ROOFS, declared_limits
from meridiana.gui.backend.profiles.generic.profile import GenericGuiProfile
from meridiana.i18n import _


@dataclass(frozen=True)
class PolishGuiProfile(GenericGuiProfile):
    id: str = "pl"

    def append_fields(self, section, schema, project, obj, session):
        super().append_fields(section, schema, project, obj, session)
        if section != "site":
            return
        values = project.rules or {}
        schema.section("pl_fire", _("Poland"))
        def choice(key, label, options):
            schema.choice("rules." + key, label, values.get(key, ""), [(k, _(v)) for k, v in options.items()])
        choice("pl_regime", _("Applicable building regulations"), REGIMES)
        if values.get("pl_regime") != "current":
            return
        choice("pl_roof", _("Roof sectors"), ROOFS)
        choice("pl_shutdown", _("PV emergency shutdown"), METHODS)
        for spec in declared_limits(values):
            schema.num("rules." + spec.key, _(spec.label), values.get(spec.key, -1), -1, 1e9, spec.unit,
                       special=_("not stated"))
