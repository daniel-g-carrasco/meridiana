"""Show only declarations used by the current country's active checks."""
from meridiana.core.rules import registry
from meridiana.core.rules.profiles.national import Choice, MEASURE_DECIMALS
from meridiana.gui.backend.profiles.generic.profile import GenericGuiProfile
from meridiana.i18n import _


class DeclaredGuiProfile(GenericGuiProfile):
    def append_fields(self, section, schema, project, obj, session):
        super().append_fields(section, schema, project, obj, session)
        if section != "site":
            return
        profile = registry.get(self.id)
        values = project.rules or {}
        schema.section(self.id + "_rules", _(profile.name))
        schema.note(self.id + "_scope", profile.text("scope"))
        for spec in profile.country.visible(values):
            key = "rules." + spec.key
            if isinstance(spec, Choice):
                options = [("", _("not stated")), *((k, _(v)) for k, v in spec.options.items())]
                schema.choice(key, _(spec.label), values.get(spec.key, ""), options, tip=spec.source)
            else:
                schema.num(key, _(spec.label), values.get(spec.key, -1), -1, 1e9, spec.unit,
                           decimals=MEASURE_DECIMALS, special=_("not stated"), tip=spec.source)
