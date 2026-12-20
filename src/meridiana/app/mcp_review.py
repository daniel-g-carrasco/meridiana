# SPDX-License-Identifier: GPL-3.0-or-later
"""What the operator is asked to confirm, the three answers, and the ways of asking.

The window asks in its own dialog (the Casa kit). Without a window a separate process asks
(ReviewProcess), or the client's own form when it offers one (ElicitationConsent). Either way
the session decides what may be asked: never a write outside the granted folder, never over an
existing file. The client never authorizes itself."""
from __future__ import annotations

import asyncio
import json
from dataclasses import asdict, dataclass, field, replace
from enum import StrEnum
from typing import Literal, Protocol
from unicodedata import category

from .mcp_contracts import REQUEST, AccessError

KINDS = ("group", "undo", "redo", "file", "network", "consent")
ROWS_SHOWN = 200          # rows written out in a review; the rest are counted
REVIEW_LIMIT = 64 * 1024  # bytes of a review sent to the separate process


class Decision(StrEnum):
    NO = "no"
    YES = "yes"
    SESSION = "session"     # yes, and the same kind of request asks no more in this session


# What "allow for this session" trusts, by the kind of the request that was allowed.
# Changes, undo, redo and new files in the granted folder go together; the network goes alone.
EDITING = frozenset({"group", "undo", "redo", "file"})
TRUST = {"group": EDITING, "undo": EDITING, "redo": EDITING, "file": EDITING, "network": frozenset({"network"})}


def decided(answer):
    """A Decision from a Decision, a bool or nothing (no answer is no)."""
    if isinstance(answer, Decision):
        return answer
    if answer is True:
        return Decision.YES
    try:
        return Decision(answer)
    except ValueError:
        return Decision.NO


@dataclass(frozen=True)
class Review:
    kind: Literal["group", "undo", "redo", "file", "network", "consent"]
    document: str                         # the name shown, never a path
    title: str
    rows: tuple = ()                      # operations with before and after, or diff rows
    totals: dict = field(default_factory=dict)
    destination: str | None = None        # a new file's name, or the source of a download
    seconds: int = 60                     # the operator's time: no answer by then is no
    session: bool = True                  # whether "allow for this session" is offered
    names: dict = field(default_factory=dict)   # the app's names: {"operations": {name: title}, "arguments": {...}}

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(self.kind)

    def payload(self):
        """The review as JSON data, for the separate process."""
        return {**asdict(self), "rows": list(self.rows)}

    @classmethod
    def from_payload(cls, value):
        if not isinstance(value, dict) or set(value) != set(cls.__dataclass_fields__):
            raise ValueError("review")
        if not isinstance(value["rows"], list) or not isinstance(value["totals"], dict):
            raise ValueError("review")
        seconds = value["seconds"]
        if type(seconds) is not int or not 1 <= seconds <= 600:
            raise ValueError("review")
        names = value["names"]
        if not isinstance(names, dict) or not set(names) <= {"operations", "arguments"} or not all(
                isinstance(table, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in table.items())
                for table in names.values()):
            raise ValueError("review")
        return cls(**{**value, "rows": tuple(value["rows"]), "session": value["session"] is True})


class Confirm(Protocol):
    async def __call__(self, review: Review) -> Decision | bool: ...


# --- the text the operator reads

LABELS = {"before": "Before", "after": "After", "totals": "Totals", "destination": "Destination",
          "path": "Where", "more": "{n} more rows", "kinds": {
              "group": "Apply these changes?", "undo": "Undo the last change?", "redo": "Redo the change?",
              "file": "Create this new file?", "network": "Download from the source?",
              "consent": "Allow the assistant to read this document?"}}


def visible(value):
    """A document's text as data: JSON-quoted, control and format characters shown as escapes."""
    text = json.dumps(value, ensure_ascii=False)
    return "".join(ascii(char)[1:-1] if category(char) in {"Cc", "Cf", "Zl", "Zp"} else char for char in text)


def readable(name):
    """A name of the code in words: entry_id is «Entry id». Control characters shown, as in visible()."""
    text = visible(name)[1:-1].replace("_", " ").strip()
    return text[:1].upper() + text[1:]


def review_text(review: Review, labels=None):
    """The review in plain text for any toolkit. labels: LABELS, translated by the caller.

    Every value of the document stays quoted: a text that looks like an instruction reads as a value. An operation
    and its arguments read with the app's names (Review.names, from Operation.title and labels), else in words; the
    keys inside a value stay as they are, unless the app named them."""
    labels = labels or LABELS
    names = review.names or {}
    operations, arguments = names.get("operations", {}), names.get("arguments", {})

    def label(key, top=False):
        found = labels.get(key) if isinstance(key, str) and key not in ("kinds", "more") else None
        found = found or arguments.get(key)
        return found or (readable(key) if top else visible(key)[1:-1])

    def line(key, value, top=False):
        if isinstance(value, dict):
            return f"{label(key, top)}: " + ", ".join(line(k, v) for k, v in value.items())
        if key == "path" and isinstance(value, list):
            return f"{label(key, top)}: " + " / ".join(visible(part)[1:-1] if isinstance(part, str) else str(part)
                                                        for part in value)
        return f"{label(key, top)}: {visible(value)}"

    lines = [labels["kinds"].get(review.kind, review.title), visible(review.document)[1:-1]]
    if review.destination:
        lines.append(line("destination", review.destination))
    for index, row in enumerate(review.rows[:ROWS_SHOWN], start=1):
        lines.append("")
        if isinstance(row, dict) and "operation" in row:
            operation = row["operation"]
            lines.append(f"{index}. {operations.get(operation) or readable(operation)}")
            lines += [line(key, value, top=True) for key, value in row.items()
                      if key != "operation" and not key.endswith("_present") and value != {}]
        elif isinstance(row, dict):
            lines += [line(key, value, top=True) for key, value in row.items() if not key.endswith("_present")]
        else:
            lines.append(visible(row))
    if len(review.rows) > ROWS_SHOWN:
        lines += ["", labels["more"].format(n=len(review.rows) - ROWS_SHOWN)]
    if review.totals:
        lines += ["", line("totals", review.totals)]
    return "\n".join(lines)


# --- without a window: a window of its own, or the client's form

class ReviewProcess:
    """The confirmation in a window of its own: python -m <module>, the review on stdin, the
    answer (no, yes, session) on stdout. The child closes its window when the time is up; no
    answer, a failure or a late answer is no. Asynchronous: the MCP process keeps serving."""
    MARGIN = 15     # seconds for the child to start and show its window, besides the operator's time

    def __init__(self, module, *, language="en", app=""):
        self.module, self.language, self.app = module, language, app

    def _payload(self, review):
        return json.dumps({"review": review.payload(), "language": self.language, "app": self.app},
                          ensure_ascii=False).encode("utf-8")

    async def __call__(self, review: Review):
        from . import mcp_jobs

        payload = self._payload(review)
        if len(payload) > REVIEW_LIMIT:
            payload = self._payload(replace(review, rows=review.rows[:ROWS_SHOWN]))
        try:
            output = await mcp_jobs.child([self.module], payload, review.seconds + self.MARGIN, "confirmation_failed", 64)
        except AccessError:
            return Decision.NO
        return decided(output.decode("ascii", "replace").strip())


# Only yes or no from the client: trust for the session is given in a window of the app (Daniel 11/12/2026, B2)
FORM = {"type": "object", "required": ["decision"],
        "properties": {"decision": {"type": "string", "title": "Decision", "enum": ["no", "yes"]}}}


class ElicitationConsent:
    """The confirmation in the client's own form (MCP elicitation), when no window of the app is open
    (Daniel 10/12/2026, decision 3). It may allow changes, undo, redo, new files and reading a document;
    the session has already refused a write outside the granted folder or over an existing file. Only yes or
    no: «allow for this session» is given only in a window of the app (Daniel 11/12/2026).
    A download asks the fallback. Without a client form (or with a protocol that has none inside a
    call) the fallback asks, else the answer is no.

    Give `request_factory` to serve_stdio, and the instance as the session's confirm."""
    KINDS = frozenset({"group", "undo", "redo", "file", "consent"})

    def __init__(self, fallback: Confirm | None = None):
        self.fallback = fallback

    @staticmethod
    def request_factory(ctx, _params):
        return _ClientForm(ctx)

    async def __call__(self, review: Review):
        form = REQUEST.get()
        if review.kind in self.KINDS and isinstance(form, _ClientForm) and form.available():
            return await form.ask(review)
        if self.fallback is not None:
            return await self.fallback(review)
        return Decision.NO


class _ClientForm:
    def __init__(self, ctx):
        self.ctx = ctx

    def available(self):
        session = getattr(self.ctx, "session", None)
        capabilities = getattr(session, "client_capabilities", None)
        elicitation = getattr(capabilities, "elicitation", None)
        # A bare declaration is the older form support; URL-only is not a form.
        if elicitation is None or (getattr(elicitation, "form", None) is None and getattr(elicitation, "url", None)):
            return False
        # Inside a call the form is a request on the same connection: the handshake protocols have it.
        try:
            from mcp_types.version import HANDSHAKE_PROTOCOL_VERSIONS
        except ImportError:
            return False
        return getattr(self.ctx, "protocol_version", None) in HANDSHAKE_PROTOCOL_VERSIONS

    async def ask(self, review: Review):
        try:
            result = await asyncio.wait_for(
                self.ctx.session.elicit_form(review_text(review), FORM, self.ctx.request_id), review.seconds)
        except (TimeoutError, OSError):
            return Decision.NO
        content = result.content if result.action == "accept" else None
        if not isinstance(content, dict) or set(content) != {"decision"}:
            return Decision.NO
        return Decision.YES if content["decision"] == "yes" else Decision.NO
