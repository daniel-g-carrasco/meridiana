# SPDX-License-Identifier: GPL-3.0-or-later
"""One document, its grants and the assistant's calls: reads, groups, confirmation, undo.

The same Session serves a document opened by the MCP process and the document open in the
window. Only the adapter and the way of confirming change. Every change is one undo step."""
from __future__ import annotations

import asyncio
import json
import os
import time
from collections import OrderedDict, deque
from dataclasses import dataclass, field, replace
from difflib import SequenceMatcher
from pathlib import Path
from secrets import token_hex
from types import SimpleNamespace
from typing import Any, Protocol

from jsonschema import Draft202012Validator

from . import mcp_catalogue as catalogue_tools
from . import mcp_files, mcp_jobs
from .mcp_contracts import (
    RESPONSE_LIMIT,
    AccessError,
    Level,
    Limits,
    envelope,
    finite,
    level_of,
    require_context,
    require_permission,
    response_size,
)
from .mcp_pages import Pages, page_rows
from .mcp_review import TRUST, Decision, Review, decided

TITLE = "MCP"
# The refusals an operation may raise for a change it cannot make, besides the app's own.
REFUSALS = (ArithmeticError, LookupError, ValueError, TypeError)


class DocumentAdapter(Protocol):
    """What the app gives the session. The optional ones are read with getattr."""
    value: Any                                                # the document now, detached from later edits

    def working_copy(self) -> Any: ...                        # a detached copy the edit operations change
    def commit(self, title: str, working: Any) -> None: ...   # the working copy becomes one undo step
    def undo(self) -> None: ...
    def redo(self) -> None: ...
    def can_undo(self) -> bool: ...
    def can_redo(self) -> bool: ...
    def editable(self) -> bool: ...                           # False: reading and viewing only
    def busy(self) -> bool: ...                               # e.g. a cell being edited in the window
    def summary(self) -> dict: ...
    # optional:
    # value_of(working) -> value        default: working.value, or the working copy itself
    # diff(before, after) -> list[dict] default: json_diff, for JSON-like values
    # totals(value) -> dict             shown before and after in the review
    # step("undo" | "redo") -> (before, after) | None   the values of the history step


def json_diff(before, after, path=()):
    """Exact JSON values and paths, including missing properties.

    A list that changes length gives only what changed (review C11): an item added or removed whole, at its place
    in the list after (an added one) or before (a removed one); an item kept, with the same "id" when it has one,
    by its own differences."""
    if before == after:
        return
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys(), key=str):
            if key not in before or key not in after:
                yield {"path": [*path, key], "before": before.get(key), "after": after.get(key),
                       "before_present": key in before, "after_present": key in after}
            else:
                yield from json_diff(before[key], after[key], (*path, key))
    elif isinstance(before, list) and isinstance(after, list) and len(before) == len(after):
        for index, (old, new) in enumerate(zip(before, after, strict=True)):
            yield from json_diff(old, new, (*path, index))
    elif isinstance(before, list) and isinstance(after, list):
        yield from _list_diff(before, after, path)
    else:
        yield {"path": list(path), "before": before, "after": after}


def _item_key(item):
    """What pairs an item of a list before with one after: its "id", else its whole value."""
    if isinstance(item, dict) and isinstance(item.get("id"), (str, int)):
        return ("id", item["id"])
    return ("value", json.dumps(item, sort_keys=True, ensure_ascii=False, default=str))


def _list_diff(before, after, path):
    start, end = 0, 0
    while start < min(len(before), len(after)) and before[start] == after[start]:
        start += 1
    while end < min(len(before), len(after)) - start and before[-1 - end] == after[-1 - end]:
        end += 1
    old, new = before[start:len(before) - end], after[start:len(after) - end]
    matcher = SequenceMatcher(None, [_item_key(item) for item in old], [_item_key(item) for item in new],
                              autojunk=False)
    for tag, first, last, other, other_last in matcher.get_opcodes():
        if tag == "equal":
            for offset in range(last - first):
                yield from json_diff(old[first + offset], new[other + offset], (*path, start + other + offset))
            continue
        for index in range(first, last):
            yield {"path": [*path, start + index], "before": old[index], "after": None,
                   "before_present": True, "after_present": False}
        for index in range(other, other_last):
            yield {"path": [*path, start + index], "before": None, "after": new[index],
                   "before_present": False, "after_present": True}


@dataclass(frozen=True)
class Grants:
    """What the operator granted. Only the session holds it, never the client's arguments."""
    levels: frozenset = frozenset({Level.READ})
    inputs: Any = None        # mcp_files.Inputs: files chosen by the operator, by number
    outputs: Any = None       # mcp_files.OutputFolder: where new files may go

    def __post_init__(self):
        object.__setattr__(self, "levels", frozenset(level_of(level) for level in self.levels))


class Jobs:
    """Where the session writes a new file, runs a download and a heavy read, away from its own loop.

    Here (the MCP process): the file and a heavy read in a thread, the download and a heavy read of a module in a
    child. The window gives its own, so that none runs on the window's thread; any awaitable will do."""

    async def write(self, target, writer):
        await asyncio.to_thread(mcp_files.publish, target, writer)

    async def network(self, module, arguments):
        return await mcp_jobs.network(module, arguments)

    async def read(self, function, seconds):
        """A heavy read (Operation.heavy) in a thread, with its deadline."""
        return await asyncio.wait_for(asyncio.to_thread(function), seconds)

    async def offline(self, module, operation, payload, seconds):
        """A heavy read of a module in an offline child, killed at its deadline."""
        return await mcp_jobs.offline(module, operation, payload, timeout=seconds)


class Audit(Protocol):
    required: bool

    def note(self, event: dict) -> bool: ...


class FileAudit:
    """One JSON line per event: tool, level, outcome, sizes, handle and revision. Never text,
    paths or values of the document."""

    def __init__(self, path, *, required=True):
        self.path = Path(path)
        self.required = required

    def note(self, event):
        line = (json.dumps(event, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")
        try:
            descriptor = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o600)
            try:
                return os.write(descriptor, line) == len(line)
            finally:
                os.close(descriptor)
        except OSError:
            return False


@dataclass
class Proposal:
    identifier: str
    working: Any
    rows: list
    details: list
    totals: dict
    revision: str
    expires: float
    outcome: str = "preview"


@dataclass
class _Validators:
    cache: dict = field(default_factory=dict)

    def valid(self, key, schema, value):
        if key not in self.cache:
            self.cache[key] = Draft202012Validator(schema)
        return finite(value) and self.cache[key].is_valid(value)


class Session:
    def __init__(self, document: DocumentAdapter, catalogue, grants: Grants, *, confirm,
                 audit: Audit | None = None, audit_reads=False, limits: Limits | None = None, name="Document",
                 jobs=None):
        """confirm: an async callable that shows a Review and returns a Decision (or a bool).
        name: the document's name in the reviews, never a path. jobs: see Jobs."""
        self.document = document
        self.catalogue = catalogue
        self.confirm = confirm
        self.audit = audit
        self.audit_reads = audit_reads
        self.limits = limits or Limits()
        self.name = name
        self.jobs = jobs or Jobs()
        levels = set(grants.levels)
        if not document.editable():
            levels &= {Level.READ, Level.VIEW}
        if grants.outputs is None:
            levels.discard(Level.WRITE)
        self.grants = replace(grants, levels=frozenset(levels))
        self.registry = catalogue.registry(self.grants)
        self.handle = token_hex(16)
        self.revision = token_hex(16)
        self.pages = Pages(units_of=lambda _data: {}, display_of=lambda _data: {})
        self.proposal: Proposal | None = None
        self.outcomes = OrderedDict()
        self.recent = deque()
        self.trusted: frozenset = frozenset()
        self.last_call = time.monotonic()  # the assistant's last call: trust ends after limits.trust_idle (M6)
        self.trusted_times = deque()       # when trust let a request through: limited (review C10)
        self.trusted_count = 0
        self.own = deque(maxlen=self.limits.contexts)   # (before, after) of the steps this session made (B1)
        self.asking = False
        self.running = 0
        self.revoked = False
        self.validators = _Validators()

    # --- context and grants

    def context(self):
        handle, revision = self.catalogue.context
        return {handle: self.handle, revision: self.revision}

    def authorize(self, level, arguments):
        if self.revoked:
            raise AccessError("session_revoked")
        require_permission(self.grants.levels, level_of(level))
        # The revision is checked by the call: change_status answers after the revision changed.
        if arguments.get(self.catalogue.context[0], self.handle) != self.handle:
            raise AccessError("stale_context")

    async def validate_emission(self, structured, *, wire_id):
        if self.revoked:
            raise AccessError("session_revoked")
        if structured.get("context"):
            require_context(self.context(), structured["context"])

    def document_changed(self):
        """The window calls it after every change, also one made by hand: a new revision."""
        self.revision = token_hex(16)
        self.pages.clear()
        if self.proposal is not None:
            self._outcome(self.proposal.identifier, "stale_context")
            self.proposal = None

    def trust(self, kinds):
        """Ask no more for these kinds of request until the end of the session."""
        self.trusted = self.trusted | frozenset(kinds)
        self._quiet_note("trust", "trust_granted")

    def end_trust(self):
        if self.trusted:
            self._quiet_note("trust", "trust_ended")
        self.trusted = frozenset()

    def trust_left(self):
        """Seconds before the trust ends for want of calls (review M6), or None when the session is not trusted."""
        if not self.trusted:
            return None
        return max(0.0, self.last_call + self.limits.trust_idle - time.monotonic())

    def expire_trust(self):
        """End the trust after limits.trust_idle seconds without a call. True when it ended now."""
        if not self.trusted or time.monotonic() - self.last_call <= self.limits.trust_idle:
            return False
        self.trusted = frozenset()
        self._quiet_note("trust", "trust_expired")
        return True

    def revoke(self):
        """Disconnect: pages, proposals and trust go; every later call is refused."""
        self.end_trust()
        if not self.revoked:
            self._quiet_note("session", "revoked")
        self.revoked = True
        self.document_changed()

    # --- dispatch

    async def __call__(self, name, arguments):
        self.expire_trust()
        self.last_call = time.monotonic()
        spec = self.registry.get(name)
        if spec is None:
            raise AccessError("unknown_tool")
        if not self.validators.valid(name, spec.schema, arguments):
            raise AccessError("invalid_arguments")
        self.authorize(spec.grant, arguments)
        if spec.access == Level.EDIT and not self.document.editable():
            raise AccessError("read_only")         # the window left its edit mode since the link (review C13)
        handle = self.catalogue.context[0]
        if name == catalogue_tools.OPEN:
            answer = envelope({**self.document.summary(), "levels": sorted(self.grants.levels),
                               "trusted": sorted(self.trusted)}, context=self.context())
        elif name == catalogue_tools.STATUS:
            if arguments[handle] != self.handle:
                raise AccessError("stale_context")
            answer = self._status(arguments["proposal_id"])
        else:
            require_context(self.context(), arguments)
            answer = await self._dispatch(name, spec, arguments)
        if spec.access in (Level.READ, Level.VIEW):
            if self.audit_reads:                   # a read is delivered only when noted
                self._note(name, spec.access, answer["status"], response_size(answer))
        elif name in (catalogue_tools.APPLY, catalogue_tools.UNDO, catalogue_tools.REDO) or spec.access in (
                Level.WRITE, Level.NETWORK):
            # the change, the file or the download is done: a failed last note does not hide it (review C9)
            self._quiet_note(name, answer["status"], spec.access, response_size(answer))
        else:
            self._note(name, spec.access, answer["status"], response_size(answer))
        return answer

    async def _dispatch(self, name, spec, arguments):
        parameters = self._parameters(arguments)
        if name == catalogue_tools.READ_MORE:
            answer = self.pages.read(arguments["answer_id"], arguments["page"], self.context())
            return {**answer, "context": self.context()}
        if name == catalogue_tools.GROUP:
            return self._propose(arguments["operations"], group=True)
        if name == catalogue_tools.APPLY:
            return await self._apply(arguments["proposal_id"])
        if name in (catalogue_tools.UNDO, catalogue_tools.REDO):
            return await self._history(name)
        if name == catalogue_tools.INPUTS:
            rows = ({"input": number, "name": path.name} for number, path in enumerate(self.grants.inputs.paths))
            return envelope(page_rows(rows, parameters, self.context()), context=self.context())
        op = self.catalogue[name]
        if op.kind == "edit":
            return self._propose([{"operation": name, **parameters}], group=False)
        return await self._operate(op, parameters)

    async def _operate(self, op, parameters):
        """Reads, rows and views; new files and downloads after a confirmation."""
        if op.kind in ("file", "network"):
            return await self._outside(op, parameters)
        context = self.context()
        if op.kind == "rows":
            query = {key: value for key, value in parameters.items() if key not in ("offset", "limit")}
            rows = await self._read(op, query, rows=True)
            return envelope(page_rows(rows, parameters, context), context=context)
        data = await self._read(op, parameters)
        if op.kind == "view":
            return envelope(data, context=context)
        answer = ({**data, "context": context} if isinstance(data, dict) and "schema_version" in data
                  else envelope(data, context=context))
        return self.pages.first(answer)

    async def _read(self, op, parameters, *, rows=False):
        """A read here, or a heavy one as a job with its deadline (review C3): in a thread, or in an offline child
        when run names a module (Q4). The job reads what prepare gives, by default the document's value now."""
        arguments = self._arguments(op, parameters)
        if not op.heavy:
            return op.run(self.document, **arguments)
        prepared = self._prepared(op, arguments)
        try:
            if isinstance(op.run, str):
                result = await self.jobs.offline(op.run, op.name, [prepared, arguments], self.limits.read_seconds)
            else:
                frozen = SimpleNamespace(value=prepared)
                result = await self.jobs.read(lambda: list(op.run(frozen, **arguments)) if rows
                                              else op.run(frozen, **arguments), self.limits.read_seconds)
        except TimeoutError as error:
            raise AccessError("operation_timeout") from error
        # back on the session's thread: the app keeps what it read, for the next calls (Operation.keep)
        return op.keep(self.document, result) if op.keep else result

    def _arguments(self, op, parameters):
        """What run gets: the client's arguments, each chosen file's number turned into its path (Q3)."""
        if not op.inputs:
            return parameters
        return {**parameters, **{key: self.grants.inputs.path(parameters[key]) for key in op.inputs
                                 if key in parameters}}

    def _prepared(self, op, arguments):
        """What a job gets, read here on the session's thread from the live document (Operation.prepare)."""
        return op.prepare(self.document, arguments) if op.prepare else self.document.value

    async def _outside(self, op, parameters):
        """One new file in the granted folder, or one network child: each confirmed on its own."""
        revision = self.revision
        if op.kind == "file":
            target = self.grants.outputs.target(parameters["name"], op.extension(parameters))
            rest = self._arguments(op, {key: value for key, value in parameters.items() if key != "name"})
            shown = Review("file", self.name, op.description, destination=target.name,
                           names=self.catalogue.names([op.name]))
        else:
            shown = Review("network", self.name, op.description, names=self.catalogue.names([op.name]),
                           rows=(op.describe(self.document.value, parameters),) if op.describe else ())
        answer = await self.ask(shown)
        if not answer:
            self._quiet_note(op.name, "denied", op.level)
            raise AccessError("confirmation_denied", "The local operator did not approve the action.")
        if self.revision != revision:
            raise AccessError("stale_context")
        if self.running >= self.limits.concurrent:
            raise AccessError("busy")
        self._note(op.name, op.level, answer)
        self.running += 1
        try:
            if op.kind == "network":
                # the client's arguments, then the app's own (Q6): never an address from the client
                own = [json.dumps(op.prepare(self.document, parameters), ensure_ascii=False, default=str)
                       ] if op.prepare else []
                data = {"result": await self.jobs.network(op.run, [json.dumps(parameters, ensure_ascii=False), *own])}
            else:
                try:
                    # The writer runs away from the session: it sees the document as it was when confirmed.
                    frozen = SimpleNamespace(value=self._prepared(op, rest))
                    await self.jobs.write(target, lambda path: op.run(frozen, path, **rest))
                except FileExistsError as error:
                    raise AccessError("destination_exists") from error
                except (OSError, *REFUSALS, *self.catalogue.errors) as error:
                    raise AccessError("file_failed", "The app could not create the new file.") from error
                data = {"name": target.name, "saved": True}
        finally:
            self.running -= 1
        return envelope(data, context=self.context())

    def _parameters(self, arguments):
        return {key: value for key, value in arguments.items() if key not in self.catalogue.context}

    # --- proposals

    def _value_of(self, working):
        value_of = getattr(self.document, "value_of", None)
        return value_of(working) if value_of else getattr(working, "value", working)

    def _diff(self, before, after):
        diff = getattr(self.document, "diff", None)
        return list(diff(before, after) if diff else json_diff(before, after))

    def _totals(self, before, after):
        totals = getattr(self.document, "totals", None)
        return {"before": totals(before), "after": totals(after)} if totals else {}

    def _limit_rate(self, count):
        now = time.monotonic()
        while self.recent and self.recent[0] <= now - 60:
            self.recent.popleft()
        if not 1 <= count <= self.limits.group:
            raise AccessError("invalid_arguments")
        if count + len(self.recent) > self.limits.per_minute:
            raise AccessError("rate_limited")
        self.recent.extend([now] * count)

    def _propose(self, requests, *, group):
        self._limit_rate(len(requests))
        before = self.document.value
        working = self.document.working_copy()
        details = []
        # only the granted changes (review C1, Q3)
        edits = {name: op for name, op in self.catalogue.granted(self.grants).items() if op.kind == "edit"}
        try:
            for record in requests:
                op = edits.get(record.get("operation"))
                parameters = {key: value for key, value in record.items() if key != "operation"}
                if op is None or (group and not self.validators.valid(
                        ("entry", op.name), op.argument_schema(), parameters)):
                    raise AccessError("invalid_arguments")
                detail = {"operation": op.name, **parameters}     # a chosen file by its number, never its path
                if op.describe:
                    detail["before"] = op.describe(self._value_of(working), parameters)
                op.run(working, **self._arguments(op, parameters))
                if op.describe:
                    detail["after"] = op.describe(self._value_of(working), parameters)
                details.append(detail)
            after = self._value_of(working)
            rows = self._diff(before, after)
            totals = self._totals(before, after)
        except AccessError:
            raise
        except (*REFUSALS, *self.catalogue.errors) as error:
            raise AccessError("invalid_change", "The app refused the requested change.") from error
        if not rows:
            raise AccessError("no_change")
        identifier = token_hex(16)
        preview = {"proposal_id": identifier, "count": len(details), "operations": details, "changes": rows}
        if totals:
            preview["totals"] = totals
        answer = envelope(preview, context=self.context(), status="pending")
        if response_size(answer) > RESPONSE_LIMIT:
            raise AccessError("result_too_large", "Split the group into smaller proposals.")
        if self.proposal is not None:
            self._outcome(self.proposal.identifier, "replaced")
        self.proposal = Proposal(identifier, working, rows, details, totals, self.revision,
                                 time.monotonic() + self.limits.context_ttl)
        self._outcome(identifier, "preview")
        return answer

    def _outcome(self, identifier, outcome):
        self.outcomes[identifier] = outcome
        self.outcomes.move_to_end(identifier)
        while len(self.outcomes) > self.limits.contexts:
            self.outcomes.popitem(last=False)

    def _status(self, identifier):
        outcome = self.outcomes.get(identifier)
        if outcome is None:
            raise AccessError("invalid_proposal")
        return envelope({"proposal_id": identifier, "outcome": outcome}, context=self.context(),
                        status="pending" if outcome in ("preview", "pending") else "ready")

    async def ask(self, review: Review, *, trustable=True) -> str:
        """The operator's decision: "trusted", "confirmed", or "" for no. Trust lets a request through only if it
        may (an undo of the session's own step, B1) and within its limits (C10); past them the question comes back."""
        if trustable and review.kind in self.trusted and self._within_trust():
            return "trusted"
        if self.asking:
            raise AccessError("busy")
        self.asking = True
        try:
            decision = decided(await self.confirm(replace(review, seconds=self.limits.confirm_seconds)))
        finally:
            self.asking = False
        if self.revoked:
            raise AccessError("session_revoked")
        if decision is Decision.SESSION and review.session:
            self.trust(TRUST.get(review.kind, ()))
        return "" if decision is Decision.NO else "confirmed"

    def _within_trust(self):
        now = time.monotonic()
        while self.trusted_times and self.trusted_times[0] <= now - 60:
            self.trusted_times.popleft()
        if (len(self.trusted_times) >= self.limits.trusted_per_minute
                or self.trusted_count >= self.limits.trusted_per_session):
            return False
        self.trusted_times.append(now)
        self.trusted_count += 1
        return True

    async def _apply(self, identifier):
        proposal = self.proposal
        if proposal is None or proposal.identifier != identifier or proposal.expires <= time.monotonic():
            raise AccessError("invalid_proposal")
        if self.asking:
            raise AccessError("busy")              # the proposal stays for a later apply
        self.proposal = None                       # one proposal, one use
        self._outcome(identifier, "pending")
        try:
            if self.document.busy():
                raise AccessError("busy")
            review = Review("group", self.name, TITLE, rows=tuple(proposal.details), totals=proposal.totals,
                            names=self.catalogue.names(detail["operation"] for detail in proposal.details))
            answer = await self.ask(review)
            if not answer:
                self._quiet_note(catalogue_tools.APPLY, "denied")
                raise AccessError("confirmation_denied", "The local operator did not approve the action.")
            if not self.document.editable():
                raise AccessError("read_only")
            # The operator saw this difference: apply it only if it is still the same.
            if (self.revision != proposal.revision or self.document.busy()
                    or self._diff(self.document.value, self._value_of(proposal.working)) != proposal.rows):
                raise AccessError("stale_context")
            self._note(catalogue_tools.APPLY, Level.EDIT, answer)
            before = self.document.value
            self.document.commit(TITLE, proposal.working)
            self.own.append((before, self.document.value))
        except AccessError as error:
            self._outcome(identifier, error.code)
            raise
        except BaseException as error:
            # the app's own failure: change_status says so, never «pending» for ever (review C12)
            self._outcome(identifier, "change_failed")
            if isinstance(error, Exception):
                raise AccessError("change_failed", "The app could not apply the change.") from error
            raise
        self.document_changed()
        self._outcome(identifier, "applied")
        return envelope({"proposal_id": identifier, "outcome": "applied", **self.document.summary()},
                        context=self.context())

    async def _history(self, action):
        available = self.document.can_undo if action == catalogue_tools.UNDO else self.document.can_redo
        if not available():
            raise AccessError(f"nothing_to_{action}")
        step = getattr(self.document, "step", None)
        pair = step(action) if step else None
        rows = tuple(self._diff(*pair)) if pair else ()
        # trust undoes and redoes only the session's own steps; an operator's step always asks (review B1)
        own = pair is not None and (tuple(reversed(pair)) if action == catalogue_tools.UNDO else tuple(pair)) in self.own
        revision = self.revision
        answer = await self.ask(Review(action, self.name, TITLE, rows=rows), trustable=own)
        if not answer:
            self._quiet_note(action, "denied")
            raise AccessError("confirmation_denied", "The local operator did not approve the action.")
        if not self.document.editable():
            raise AccessError("read_only")
        if self.revision != revision or self.document.busy() or not available():
            raise AccessError("stale_context")
        self._note(action, Level.EDIT, answer)
        (self.document.undo if action == catalogue_tools.UNDO else self.document.redo)()
        self.document_changed()
        return envelope(self.document.summary(), context=self.context())

    # --- audit

    def _quiet_note(self, tool, outcome, level=Level.EDIT, size=0):
        """A note after the fact or about the session itself: written if it can be, never refusing anything."""
        try:
            self._note(tool, level, outcome, size)
        except AccessError:
            pass

    def _note(self, tool, level, outcome, size=0):
        if self.audit is None:
            return
        event = {"request_id": token_hex(8), "time": int(time.time()), "tool": tool, "level": str(level),
                 "outcome": outcome, "bytes": size, "handle": self.handle, "revision": self.revision}
        if not self.audit.note(event) and self.audit.required:
            raise AccessError("audit_unavailable")
