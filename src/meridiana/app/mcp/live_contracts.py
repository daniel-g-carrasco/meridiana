"""The opened-window tool catalogue, extending the saved-document read tools."""
import json
from types import MappingProxyType

from meridiana.app.assistant import tools
from meridiana.app.mcp_contracts import TEXT, Permission, ToolSpec, object_schema

from .contracts import CONTEXT, REGISTRY

PROPOSALS = ("propose_edit", "propose_fix", "propose_undo")
DESCRIPTIONS = {
    "get_active_project": "Connect by handle to the open authorized project. Returns its current revision.",
    "project_summary": "Read the open project's site, buildings, sub-fields and plant summary.",
    "read_checks": "Read the current checks. Levels: fail, warn, ok or info. Filter by area or object.",
    "read_selection": "Read the selection and editable fields of the selected object.",
    "read_results": "Read production, strings, consumption or economics results already computed.",
    "read_pedigree": "Read the calculation steps and, with a step filter, their inputs and references.",
    "search_manual": "Search the public Meridiana manual by query and regulatory profile.",
    "read_more": "Read another page using the original answer context.",
    "propose_edit": "Preview an allowed building, sub-field, exclusion, energy, consumption or economics edit.",
    "propose_fix": "Preview a direct fix by the check ID returned by read_checks.",
    "propose_undo": "Preview undo or redo of the current MCP history step.",
}


def _specs():
    # The SDK repeats the output schema for every tool in one bounded tools/list response.
    out = {name: ToolSpec(name, DESCRIPTIONS[name], spec.schema_json) for name, spec in REGISTRY.items()}
    by_name = {spec["name"]: spec for spec in tools.specs()}
    for name in PROPOSALS:
        schema = by_name[name]["parameters"]
        schema["properties"].update(CONTEXT)
        schema["required"] += list(CONTEXT)
        if name == "propose_edit":
            schema["properties"]["changes"].update(minProperties=1, maxProperties=16,
                propertyNames={"maxLength": 128}, additionalProperties={
                    "type": ["string", "number", "boolean", "null"], "maxLength": 256})
            schema["properties"]["id"]["maxLength"] = 128
            schema["properties"]["reason"]["maxLength"] = 400
        permission = Permission.UNDO if name == "propose_undo" else Permission.PROPOSE
        out[name] = ToolSpec(name, DESCRIPTIONS[name], json.dumps(schema), permission)
    schema = json.dumps(object_schema({**CONTEXT, "proposal_id": TEXT}, (*CONTEXT, "proposal_id")))
    out["apply_change"] = ToolSpec("apply_change", "Ask the open window to confirm this exact proposal. "
                                  "Poll change_status for the outcome.", schema, Permission.APPLY)
    out["change_status"] = ToolSpec("change_status", "Read the outcome of a proposal from this client.", schema)
    return MappingProxyType(out)


LIVE_REGISTRY = _specs()
LIVE_READ_REGISTRY = MappingProxyType({name: LIVE_REGISTRY[name] for name in REGISTRY})


def registry(editing):
    return LIVE_REGISTRY if editing else LIVE_READ_REGISTRY
