"""Declared regulatory evidence for reports and Meridio."""
from dataclasses import dataclass

from meridiana.app.profiles.generic.profile import GenericAppProfile
from meridiana.core.rules import registry
from meridiana.core.rules.profiles.national import DeclaredItem


@dataclass(frozen=True)
class DeclaredAppProfile(GenericAppProfile):
    def assistant_tool_specs(self):
        specs = super().assistant_tool_specs()
        specs[0]["description"] = "Read the selected national checks, sources and outstanding declarations."
        return specs

    def assistant_system(self, name, lang):
        return (super().assistant_system(name, lang) +
                " Use read_rules for the selected jurisdiction. Distinguish measured limits, recommendations "
                "and documentary checks. Never infer full compliance from a partial check.")

    def report_chapters(self, project):
        chapters = super().report_chapters(project)
        del chapters["checks"]  # Keep the shared chapter for checks with legal sources.
        return chapters

    def read_rules(self, host, state, rule_id):
        from meridiana.app.assistant.tools import Outcome, _json
        policy = registry.get(self.id)
        facts = policy.facts(host.project)
        findings = policy.rule_items(facts)
        rows = []
        for item in findings:
            row = {"level": item.level, "source": item.source, "text": item.text}
            match = not rule_id or rule_id in item.source
            if isinstance(item, DeclaredItem):
                if item.rule_id:
                    row["rule_id"] = item.rule_id
                if item.conditions:
                    row["conditions"] = item.conditions
                match = match or rule_id == item.rule_id or rule_id in item.conditions
            if match:
                rows.append(row)
        scope = policy.text("scope")
        content = {"profile_id": self.id, "scope": scope, "checks": rows}
        if self.id in registry.DECLARED_IDS:
            answers = policy.country.declarations(facts.declarations)
            content["declarations"] = [r for r in answers if not rule_id or rule_id == r["id"] or rule_id in r["source"]]
        missing = bool(rule_id and not rows and not content.get("declarations"))
        return Outcome(_json(content), scope, error=missing)
