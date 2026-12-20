"""The open window's project for the common MCP session (app/mcp_session.py): Meridiana's adapter and operations.

«Help > Connect an assistant» (gui/backend/mcp_link.py) gives one client what the operator chose there: reading, or
reading and changes confirmed in the window (Daniel 10/12/2026, decision 1). The reads are Meridio's
(app/assistant/tools), on the project in hand, saved or not. A change is an edit or a fix Meridio could propose,
made on a detached copy, and made again on the project as one undo step when the operator says yes; undo and redo are
the session's own. A reserved project follows Settings > Privacy: «Block always» refuses every call, «Ask» is asked
when the operator connects (the warning in the window's question)."""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field

from jsonschema import Draft202012Validator

from meridiana.app.assistant import tools
from meridiana.app.mcp_catalogue import Catalogue, Operation
from meridiana.app.mcp_contracts import TEXT, AccessError, envelope, object_schema
from meridiana.app.session import project_from
from meridiana.i18n import _

from .contracts import CONTEXT, REGISTRY
from .reading import display_of, units_of

READS = ("project_summary", "read_checks", "read_selection", "read_results", "read_pedigree")
# what Meridio proposes, as the operations of a group: the window applies the group as one step
CHANGES = {"edit": "propose_edit", "fix": "propose_fix"}
DESCRIPTIONS = {
    "project_summary": "Read the open project's site, buildings, sub-fields and plant summary.",
    "read_checks": "Read the current checks. Levels: fail, warn, ok or info. Filter by area or object.",
    "read_selection": "Read the selection and editable fields of the selected object.",
    "read_results": "Read production, strings, consumption or economics results already computed.",
    "read_pedigree": "Read the calculation steps and, with a step filter, their inputs and references.",
    "search_manual": "Search the public Meridiana manual.",
    "edit": "a building, sub-field, exclusion, energy, consumption or economics field allowed to change.",
    "fix": "the direct fix of a check, by the check ID read_checks gives.",
}


class Refused(ValueError):
    """A change Meridio's tools refuse: a field not allowed, a value out of range, an object that is not there."""


@dataclass
class Working:
    """The detached copy a group changes, and the changes made on it, in order, to make again on the project."""
    host: object
    project: object
    changes: list = field(default_factory=list)          # (title, change(project))


class ProjectDocument:
    """The DocumentAdapter of the common session for the project open in the window.

    host: the assistant's host (gui/backend/assistant_part.AssistantHost: session, project, history, cfg)."""

    def __init__(self, host):
        self.host, self.session = host, host.session
        self.path = self.session.path             # the file this link was made for: another one ends it
        self.state = tools.State()

    def policy(self):
        """Settings > Privacy, MCP access to reserved projects: "allow", "ask" or "block"."""
        return getattr(self.host.cfg, "mcp_reserved_policy", "ask")

    def reserved(self):
        return bool(self.session.project.reserved)

    def gate(self):
        if self.session.path != self.path:
            raise AccessError("window_disconnected")
        if self.reserved() and self.policy() == "block":
            raise AccessError("reserved_blocked")

    def name(self):
        """The name in the reviews: the file's, never its folder."""
        path = self.session.path
        return path.name if path is not None else _("Trial in memory")

    @property
    def value(self):
        self.gate()
        return self.session.photo()

    def working_copy(self):
        self.gate()
        return Working(self.host, project_from(self.session.photo()))

    @staticmethod
    def value_of(working):
        return working.project.to_json()

    def commit(self, title, working):
        """The group's changes made again on the project, as one undo step; the same result or nothing."""
        expected = working.project.to_json()

        def again(project):
            for _title, change in working.changes:
                change(project)
            if project.to_json() != expected:
                raise AccessError("stale_context")
        titles = [title for title, _change in working.changes]
        self.session.edit(titles[0] if len(titles) == 1 else _("Assistant: {n} changes").format(n=len(titles)), again)

    def step(self, action):
        """The history step undo or redo would make, as (from, to): what the session compares with its own."""
        undo = self.session.undo
        if action == "undo":
            return (undo.steps[undo.index - 1].after, undo.steps[undo.index - 1].before) if undo.can_undo() else None
        return (undo.steps[undo.index].before, undo.steps[undo.index].after) if undo.can_redo() else None

    def undo(self):
        self.host.history("undo")

    def redo(self):
        self.host.history("redo")

    def can_undo(self):
        return self.session.undo.can_undo()

    def can_redo(self):
        return self.session.undo.can_redo()

    @staticmethod
    def editable():
        return True

    @staticmethod
    def busy():
        return False

    def summary(self):
        self.gate()
        project = self.session.project
        return {"project": project.name, "dirty": self.session.dirty(), "profile": project.regulatory_profile,
                "reserved": bool(project.reserved)}


def _answer(outcome):
    """A tool's outcome as the session's answer: the data with its units and how it is shown."""
    if outcome.error:
        raise AccessError("reading_unavailable")
    data = json.loads(outcome.content)
    return data


def _read(name):
    def run(document, **query):
        document.gate()
        if name == "read_checks":
            # the areas and objects of the project's own regulatory profile
            schema = tools.specs([name], profile_id=document.session.project.regulatory_profile)[0]["parameters"]
            if not Draft202012Validator(schema).is_valid(query):
                raise AccessError("invalid_arguments")
        data = _answer(getattr(tools, name)(document.host, document.state, **query))
        status = "ready"
        if data.get("computed") is False:
            status = "not_computed"
        elif name in ("read_results", "read_pedigree") and document.session.energy and document.session.energy_stale():
            status = "stale"
        return envelope(data, status=status, units=units_of(data), display=display_of(data))
    return run


def _manual(document, query):
    data = _answer(tools.search_manual(document.host, document.state, query))
    return envelope(data, units=units_of(data), display=display_of(data))


def _change(tool):
    def run(working, **arguments):
        outcome = getattr(tools, tool)(working.host, tools.State(), **arguments)
        action = outcome.proposal
        if outcome.error or action is None or action.change is None or action.network:
            # a fix that runs a command, a computation or a download stays in the window
            raise Refused(tool)
        action.change(working.project)
        type(working.project).from_json(working.project.to_json(), check=True)
        working.changes.append((action.title, action.change))
    return run


def _fields(value, arguments):
    """The fields an edit names, as they are in the project `value` (the review's before and after)."""
    project = project_from(value)
    kind, oid = arguments["kind"], arguments.get("id", "")
    try:
        return {path: tools._current(project, kind, oid, path) for path in arguments["changes"]}
    except (AttributeError, KeyError, TypeError, ValueError):
        return {}


def _schema(name):
    """Meridio's arguments of a read, without the saved projects' context (the session adds its own)."""
    schema = copy.deepcopy(REGISTRY[name].schema)
    for key in CONTEXT:
        schema["properties"].pop(key, None)
        schema["required"] = [item for item in schema["required"] if item != key]
    return schema


def _change_schema(tool):
    schema = copy.deepcopy(next(spec for spec in tools.specs() if spec["name"] == tool)["parameters"])
    if tool == "propose_edit":
        schema["properties"]["changes"].update(minProperties=1, maxProperties=16, propertyNames={"maxLength": 128},
                                               additionalProperties={"type": ["string", "number", "boolean", "null"],
                                                                     "maxLength": 256})
        schema["properties"]["id"]["maxLength"] = 128
        schema["properties"]["reason"]["maxLength"] = 400
    return schema


def catalogue(_document=None):
    """What the client may ask of the open window: the reads always, the changes when the operator grants them."""
    operations = [Operation(name, DESCRIPTIONS[name], {}, _read(name), schema=_schema(name)) for name in READS]
    operations.append(Operation("search_manual", DESCRIPTIONS["search_manual"], {},
                                lambda document, query: _manual(document, query),
                                schema=object_schema({"query": {**TEXT, "maxLength": 512}}, ("query",))))
    operations += [Operation(name, DESCRIPTIONS[name], {}, _change(tool), kind="edit", schema=_change_schema(tool),
                             describe=_fields if name == "edit" else None) for name, tool in CHANGES.items()]
    return Catalogue(operations, errors=(Refused,))
