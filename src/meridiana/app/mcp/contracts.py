"""Meridiana's eight headless, read-only tools and their domain schemas."""
from __future__ import annotations

import copy
import json
from types import MappingProxyType

from meridiana.app.assistant import tools
from meridiana.core.rules import registry as profiles
from meridiana.app.mcp_contracts import (
    OUTPUT as OUTPUT,
    REQUEST as REQUEST,
    TEXT,
    AccessError as AccessError,
    ToolSpec,
    envelope as envelope,
    object_schema,
    request_id as request_id,
    response_size as response_size,
)

NAMES = ("get_active_project", "project_summary", "read_checks", "read_selection", "read_results",
         "read_pedigree", "search_manual", "read_more")

CONTEXT = {"project_handle": TEXT, "revision": TEXT}


def _specs():
    base = {s["name"]: s for s in tools.specs()}
    out = {}
    for name in NAMES:
        if name == "get_active_project":
            schema = object_schema({"project_handle": TEXT}, ("project_handle",))
            description = "Open an explicitly authorized saved project in headless read-only mode."
        else:
            schema = copy.deepcopy(base[name]["parameters"])
            description = base[name]["description"]
            if name == "search_manual":
                schema = object_schema({"query": {**TEXT, "maxLength": 512},
                    "profile_id": {"enum": list(profiles.ids())}}, ("query", "profile_id"))
            elif name == "read_more":
                schema = {"type": "object", "oneOf": [object_schema({**CONTEXT, "answer_id": TEXT,
                    "page": {"type": "integer", "minimum": 2}}, (*CONTEXT, "answer_id", "page")),
                    object_schema({"manual_context": TEXT, "answer_id": TEXT,
                    "page": {"type": "integer", "minimum": 2}}, ("manual_context", "answer_id", "page"))]}
            else:
                schema["properties"].update(CONTEXT)
                schema["required"] += list(CONTEXT)
                if name == "read_checks":
                    schema["properties"]["area"] = {"type": "string", "maxLength": 128}
        out[name] = ToolSpec(name, description, json.dumps(schema))
    return MappingProxyType(out)


REGISTRY = _specs()
