"""Polish regulatory evidence for reports and Meridio."""
from dataclasses import dataclass

from meridiana.app.profiles.generic.profile import GenericAppProfile
from meridiana.core.rules import registry


@dataclass(frozen=True)
class PolishAppProfile(GenericAppProfile):
    id: str = "pl"

    def report_chapters(self, project):
        chapters = super().report_chapters(project)
        del chapters["checks"]  # Keep the shared chapter for checks with legal sources.
        return chapters

    def assistant_tool_specs(self):
        specs = super().assistant_tool_specs()
        specs[0]["description"] = "Read the Polish building checks with their provisions and documentary checks."
        return specs

    def assistant_system(self, name, lang):
        return (super().assistant_system(name, lang) +
                " For Polish building regulation use read_rules for the selected regime and declared dimensions.")

    def read_rules(self, host, state, rule_id):
        from meridiana.app.assistant.tools import Outcome, _json
        policy = registry.get(self.id)
        findings = policy.rule_items(policy.facts(host.project))
        rows = [{"level": item.level, "source": item.source, "text": item.text} for item in findings
                if not rule_id or rule_id in item.source]
        scope = policy.text("scope")
        return Outcome(_json({"scope": scope, "checks": rows}), scope, error=bool(rule_id and not rows))
