# SPDX-License-Identifier: GPL-3.0-or-later
"""The operations an app declares, and the MCP tools they become for a set of grants.

An app writes its reads, views, edits, files and downloads as Operation rows. The session adds
the generic tools (open, pages, groups, apply, status, undo, redo) and lists only what is granted."""
from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from .mcp_contracts import (
    CONTEXT_NAMES,
    GROUP_LIMIT,
    INDEX,
    PAGE,
    TEXT,
    Level,
    ToolSpec,
    context_schema,
    object_schema,
)

KINDS = {"read": Level.READ, "rows": Level.READ, "view": Level.VIEW, "edit": Level.EDIT,
         "file": Level.WRITE, "network": Level.NETWORK}
FILE_NAME = {"type": "string", "minLength": 1, "maxLength": 128}
OPEN = "open_document"
READ_MORE = "read_more"
GROUP = "propose_group"
APPLY = "apply_change"
STATUS = "change_status"
UNDO = "undo"
REDO = "redo"
INPUTS = "selected_inputs"
GENERIC = (OPEN, READ_MORE, GROUP, APPLY, STATUS, UNDO, REDO, INPUTS)
# the verbs of the window's channel (app/mcp_link.py): never an operation's name
CHANNEL = ("list", "validate")


@dataclass(frozen=True)
class Operation:
    """One thing the assistant may do.

    run, by kind:
    - "read":    run(document, **arguments) -> data, or a whole envelope
    - "rows":    run(document, **arguments) -> rows; the session pages them (offset, limit)
    - "view":    run(document, **arguments) -> data; moves the open window
    - "edit":    run(working, **arguments) changes a detached working copy; it joins propose_group
    - "file":    run(document, path, **arguments) writes the new file the session validated; it runs
                 away from the session and its document has only `value`, as it was when confirmed
    - "network": the name of the module the network child runs (python -m <run>)
    A heavy read runs as a job with a deadline: run(document, **arguments) in a thread, its document with only
    `value`; or, when run names a module, in an offline child (mcp_jobs.serve_child): function(value, arguments),
    both as JSON, the chosen files as paths.

    What a job gets (a heavy read, a new file, a download): prepare(document, arguments) runs first, on the
    session's thread with the live document (the window's state too). Its value is the job's `value`; for a
    download, the app's own arguments, after the client's (its library folder). Without it: the document's value,
    and nothing for a download.

    What a heavy read leaves to the app: keep(document, result) runs after it, on the session's thread with the
    live document, and what it returns is the answer (a price list read in a child stays open for the next calls).

    What the operator reads: `title` and `labels` name the operation and its arguments in the confirmation, in the
    app's language; without them the names of the code in words (entry_id is «Entry id»).
    """
    name: str
    description: str
    arguments: Mapping[str, dict]
    run: Callable | str
    level: Level | None = None
    kind: str = "read"
    optional: tuple[str, ...] = ()
    describe: Callable[[Any, Mapping], dict] | None = None   # before and after, for the review
    schema: dict | None = None        # a ready-made argument schema, without the context
    suffix: str | Mapping[str, str] = ""   # "file": the new file's extension, or {format: extension}: the
                                           # client chooses with the argument "format", and run gets it
    heavy: bool = False               # "read", "rows": runs as a job, away from the session, with a deadline
    inputs: tuple[str, ...] = ()      # the arguments that name a file the operator chose, by number: run gets
                                      # its path; listed only when the operator chose files
    prepare: Callable[[Any, Mapping], Any] | None = None     # what a job gets (above)
    keep: Callable[[Any, Any], Any] | None = None             # a heavy read's result kept by the app (above)
    title: str = ""                                            # the operation's name for the operator (above)
    labels: Mapping[str, str] | None = None                    # the arguments' names for the operator (above)

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"Unknown kind {self.kind!r}")
        if self.name in GENERIC or self.name in CHANNEL:
            raise ValueError(f"{self.name} is a generic tool or a verb of the window's channel")
        if self.level is None:
            object.__setattr__(self, "level", KINDS[self.kind])
        if self.heavy and self.kind not in ("read", "rows"):
            raise ValueError("Only reads are heavy")
        if (self.kind == "network" and not isinstance(self.run, str)) or (
                isinstance(self.run, str) and self.kind != "network" and not self.heavy):
            raise ValueError("A module runs a download or a heavy read, nothing else")
        if self.kind == "file":
            formats = self.suffix if isinstance(self.suffix, Mapping) else {"": self.suffix}
            if not formats or not all(isinstance(suffix, str) and suffix.startswith(".") for suffix in formats.values()):
                raise ValueError("A file operation declares its suffix, or one for each format")
            if isinstance(self.suffix, Mapping) and "format" in self.arguments:
                raise ValueError("The format of a new file is the session's argument")
        if not set(self.inputs) <= set(self.arguments) or (self.inputs and self.kind == "network"):
            raise ValueError("An input is one of the operation's arguments, and never a download's")
        if self.prepare is not None and not (self.heavy or self.kind in ("file", "network")):
            raise ValueError("Only a job is prepared")
        if self.keep is not None and not self.heavy:
            raise ValueError("Only a heavy read's result is kept")

    @property
    def required(self):
        return [key for key in self.arguments if key not in self.optional]

    def extension(self, arguments):
        """The new file's extension: the one declared, or the one of the format chosen."""
        return self.suffix[arguments["format"]] if isinstance(self.suffix, Mapping) else self.suffix

    def argument_schema(self):
        """The schema of the arguments without the context: also one entry of a group."""
        if self.schema is not None:
            return json.loads(json.dumps(self.schema))
        properties, required = dict(self.arguments), self.required
        if self.kind == "rows":
            properties.update(PAGE)
        if self.kind == "file":
            properties["name"] = FILE_NAME
            required = [*required, "name"]
            if isinstance(self.suffix, Mapping):
                properties["format"] = {"enum": list(self.suffix)}
                required.append("format")
        return object_schema(properties, required)

    def tool_schema(self, context):
        schema = self.argument_schema()
        schema["properties"] = {**context, **schema["properties"]}
        schema["required"] = [*context, *(key for key in schema["required"] if key not in context)]
        return schema


class Catalogue:
    def __init__(self, operations: Iterable[Operation] = (), *, context=CONTEXT_NAMES, errors=()):
        """context: the names of the handle and the revision; errors: the app's refusals of a change."""
        self.context = tuple(context)
        self.errors = tuple(errors)
        self.operations: dict[str, Operation] = {}
        self.extend(operations)

    def extend(self, operations: Iterable[Operation]) -> None:
        for operation in operations:
            if operation.name in self.operations:
                raise ValueError(f"{operation.name} is declared twice")
            self.operations[operation.name] = operation

    def __getitem__(self, name):
        return self.operations[name]

    def of_kind(self, *kinds):
        return {name: op for name, op in self.operations.items() if op.kind in kinds}

    def granted(self, grants) -> dict[str, Operation]:
        """The operations these grants allow: their level is granted (review C1) and, when they read a chosen
        file, the operator chose files (Q3). grants: an object with levels, outputs and inputs (Grants)."""
        levels = set(grants.levels)
        if getattr(grants, "outputs", None) is None:
            levels.discard(Level.WRITE)
        chosen = bool(getattr(grants, "inputs", None))
        return {name: op for name, op in self.operations.items() if op.level in levels and (chosen or not op.inputs)}

    def names(self, operations) -> dict:
        """The names the operator reads for these operations and their arguments (Review.names)."""
        titles, labels = {}, {}
        for name in operations:
            op = self.operations.get(name)
            if op is None:
                continue
            if op.title:
                titles[name] = op.title
            labels.update(op.labels or {})
        return {key: value for key, value in (("operations", titles), ("arguments", labels)) if value}

    def modules(self) -> tuple[str, ...]:
        """The children the operations run (downloads, heavy reads in a child): the MCP process starts only these."""
        return tuple(dict.fromkeys(op.run for op in self.operations.values() if isinstance(op.run, str)))

    def registry(self, grants) -> dict[str, ToolSpec]:
        """The tools for these grants. Nothing else is listed."""
        levels = set(grants.levels)
        granted = self.granted(grants)
        context = context_schema(self.context)

        def spec(name, description, arguments, level, required=None):
            schema = object_schema(arguments, list(arguments) if required is None else required)
            return ToolSpec(name, description, json.dumps(schema), level=level)

        tools = [spec(OPEN, "Read the handle, revision and summary of the open document.", {}, Level.READ)]
        if self.of_kind("read"):
            tools.append(spec(READ_MORE, "Read another page of a large answer.",
                              {**context, "answer_id": TEXT, "page": {**INDEX, "minimum": 2}}, Level.READ))
        if getattr(grants, "inputs", None) and Level.READ in levels:
            tools.append(spec(INPUTS, "List the files the operator chose: their numbers and names.",
                              {**context, **PAGE}, Level.READ, required=list(context)))
        # a group holds only the granted changes (review C1)
        edits = {name: op for name, op in granted.items() if op.kind == "edit"}
        if edits and Level.EDIT in levels:
            entry = {"type": "object", "required": ["operation"],
                     "properties": {"operation": {"enum": list(edits)}}}
            tools.append(spec(GROUP, "Preview an ordered group of changes. Each entry names its operation and "
                              "its arguments. Nothing changes until apply_change.",
                              {**context, "operations": {"type": "array", "minItems": 1, "maxItems": GROUP_LIMIT,
                                                         "items": entry}}, Level.EDIT))
            proposal = {**context, "proposal_id": TEXT}
            tools += [
                spec(APPLY, "Ask the operator to confirm one prepared proposal, then apply it as one undo step.",
                     proposal, Level.EDIT),
                spec(STATUS, "Read the outcome of a proposal.", proposal, Level.READ),
                spec(UNDO, "Ask the operator to confirm, then undo one step.", context, Level.EDIT),
                spec(REDO, "Ask the operator to confirm, then redo one step.", context, Level.EDIT),
            ]
        for op in granted.values():
            description = ("Preview: " + op.description) if op.kind == "edit" else op.description
            tools.append(ToolSpec(op.name, description, json.dumps(op.tool_schema(context)), level=op.level))
        return {tool.name: tool for tool in tools}
