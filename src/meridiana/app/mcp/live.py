"""The authorization and transaction boundary of an opted-in open window."""
from __future__ import annotations

import json
import secrets
import time
from collections import OrderedDict
from dataclasses import dataclass
from weakref import ref

from jsonschema import Draft202012Validator

from meridiana.app.assistant import tools
from meridiana.app.mcp_contracts import RESPONSE_LIMIT, Permission, require_context, require_permission
from meridiana.app.mcp_pages import Pages
from meridiana.app.platform import log
from meridiana.app.session import project_from

from .contracts import AccessError, envelope, response_size
from .files import FileStore
from .live_contracts import PROPOSALS, registry
from .policy import CONSENT_TIMEOUT, Policy
from .reading import display_of, encoded, units_of

CONTEXT_TTL = 300
CAPACITY = 32


@dataclass
class Context:
    value: dict
    stamp: tuple
    expires: float
    state: tools.State


@dataclass
class Proposal:
    owner: tuple
    context: Context
    action: tools.Proposal
    rows: list
    expires: float
    step: object = None
    outcome: str = "preview"
    reply: dict | None = None


def _diff(before, after, path=()):
    """Exact JSON values and paths, including implicit changes and missing properties."""
    if before == after:
        return
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            if key not in before or key not in after:
                yield {"path": [*path, key], "before": before.get(key), "after": after.get(key),
                       "before_present": key in before, "after_present": key in after}
            else:
                yield from _diff(before[key], after[key], (*path, key))
    elif isinstance(before, list) and isinstance(after, list) and len(before) == len(after):
        for index, (old, new) in enumerate(zip(before, after, strict=True)):
            yield from _diff(old, new, (*path, index))
    else:
        yield {"path": list(path), "before": before, "after": after}


def _retain(mapping, key, value):
    mapping[key] = value
    mapping.move_to_end(key)
    while len(mapping) > CAPACITY:
        mapping.popitem(last=False)


class LiveSession:
    """All calls, including the human decision, run serially on the window thread."""

    def __init__(self, host, profile, allowlist, *, editing=False):
        self.host = host
        self.session = host.session
        self.store = FileStore(allowlist)
        self.store.validate_audit_directory(profile)
        self.policy = Policy(profile, self.store)
        self.registry = registry(editing)
        self.permissions = frozenset(Permission) if editing else frozenset({Permission.READ})
        self.contexts = OrderedDict()
        self.denials = OrderedDict()
        self.proposals = OrderedDict()
        self.steps = OrderedDict()
        self.pages = Pages(units_of=units_of, display_of=display_of)
        self.review = None

    def authorize(self, permission, _arguments):
        require_permission(self.permissions, permission)

    def _stamp(self, owner):
        path, authorization = self.store.authorized_path(owner[1])
        if self.session.path is None or self.session.path.resolve() != path:
            raise AccessError("no_active_project")
        choice, policy_version = self.policy.state()
        # A change made in settings before its write finishes must restrict access too.
        configured = self.host.cfg.mcp_reserved_policy
        if self.session.project.reserved:
            if "block" in (choice, configured):
                raise AccessError("reserved_blocked")
            choice = "allow" if choice == configured == "allow" else "ask"
        return (path, authorization, self.session.revision, self.session.project.reserved, choice, policy_version)

    def _context(self, owner, stamp):
        ctx = Context({"project_handle": owner[1], "revision": secrets.token_hex(16)}, stamp,
                      time.monotonic() + CONTEXT_TTL, tools.State())
        _retain(self.contexts, owner, ctx)
        return ctx

    def _current(self, owner, arguments):
        ctx = self.contexts.get(owner)
        if ctx is None or ctx.expires <= time.monotonic():
            raise AccessError("stale_context")
        try:
            stamp = self._stamp(owner)
        except AccessError as error:
            raise AccessError("stale_context") from error
        if ctx.stamp != stamp:
            raise AccessError("stale_context")
        require_context(ctx.value, arguments)
        return ctx

    def _audit(self, owner, context, name, outcome, size=0):
        event = {"request_id": secrets.token_hex(8), "client": "local_window", "handle": owner[1],
                 "revision": context.get("revision", ""), "tool": name, "outcome": outcome, "bytes": size}
        if not log.note(json.dumps(event, separators=(",", ":")), path=self.policy.profile / "mcp-audit.log",
                        required=True):
            raise AccessError("audit_unavailable")

    def _open(self, owner):
        stamp = self._stamp(owner)
        ctx = self.contexts.get(owner)
        if ctx is None or ctx.stamp != stamp or ctx.expires <= time.monotonic():
            if stamp[3] and stamp[4] == "ask":
                denied = self.denials.get(owner)
                if denied and denied[0] == stamp and denied[1] > time.monotonic():
                    raise AccessError(denied[2])
                if self.review is None:
                    self.review = (owner, stamp, None, time.monotonic() + CONSENT_TIMEOUT)
                elif self.review[:3] != (owner, stamp, None):
                    raise AccessError("busy")
                return envelope({"reason": "window_consent"}, status="pending")
            ctx = self._context(owner, stamp)
        data = {"mode": "live_window", "dirty": self.session.dirty(),
                "profile": self.session.project.regulatory_profile, "editable": Permission.APPLY in self.permissions}
        return envelope(data, context=ctx.value)

    def _expire(self):
        if self.review is not None and self.review[3] <= time.monotonic():
            self.confirm(False, denial="consent_timeout")

    def dispatch(self, client, name, arguments):
        self._expire()
        spec = self.registry.get(name)
        if spec is None:
            raise AccessError("unknown_tool")
        if not Draft202012Validator(spec.schema).is_valid(arguments):
            raise AccessError("invalid_arguments")
        try:
            encoded(arguments)
        except (ValueError, TypeError) as error:
            raise AccessError("invalid_arguments") from error
        self.authorize(spec.permission, arguments)
        owner = (client, arguments["project_handle"])
        if name == "get_active_project":
            answer = self._open(owner)
        elif name == "change_status":
            return self._receipt(owner, arguments)
        else:
            ctx = self._current(owner, arguments)
            if name in PROPOSALS:
                if self.review is not None:
                    raise AccessError("busy")
                answer = self._propose(owner, ctx, name, arguments)
            elif name == "apply_change":
                answer = self._offer(owner, ctx, arguments["proposal_id"])
            elif name == "read_more":
                answer = self.pages.read(arguments["answer_id"], arguments["page"], self._page_context(owner, ctx))
                answer = {**answer, "context": ctx.value}
            else:
                answer = self._read(owner, ctx, name, arguments)
        if answer["context"]:
            self._audit(owner, answer["context"], name, answer["status"], response_size(answer))
            self._current(owner, answer["context"])
        return answer

    def validate_emission(self, client, context):
        self._current((client, context["project_handle"]), context)

    @staticmethod
    def _parameters(arguments):
        return {name: value for name, value in arguments.items() if name not in ("project_handle", "revision")}

    @staticmethod
    def _page_context(owner, ctx):
        return {**ctx.value, "client": owner[0]}

    def _read(self, owner, ctx, name, arguments):
        query = self._parameters(arguments)
        if name == "read_checks":
            copy = tools.specs([name], profile_id=self.session.project.regulatory_profile)[0]
            if not Draft202012Validator(copy["parameters"]).is_valid(query):
                raise AccessError("invalid_arguments")
        result = getattr(tools, name)(self.host, ctx.state, **query)
        if result.error:
            raise AccessError("reading_unavailable")
        data = json.loads(result.content)
        status = "ready"
        if data.get("computed") is False:
            status = "not_computed"
        elif name in ("read_results", "read_pedigree") and self.session.energy and self.session.energy_stale():
            status = "stale"
        answer = self.pages.first(envelope(data, context=self._page_context(owner, ctx), status=status,
                                          units=units_of(data), display=display_of(data)))
        return {**answer, "context": ctx.value}

    def _history_step(self, action):
        undo = self.session.undo
        if action == "undo":
            return undo.steps[undo.index - 1] if undo.can_undo() else None
        return undo.steps[undo.index] if undo.can_redo() else None

    def _history_preview(self, step, action, photo):
        known = self.steps.get(id(step))
        if known is None or known != (ref(step), id(step.before), id(step.after)):
            raise AccessError("history_not_available")
        source, target = (step.after, step.before) if action == "undo" else (step.before, step.after)
        if photo != source:
            raise AccessError("stale_context")
        return list(_diff(source, target))

    def _propose(self, owner, ctx, name, arguments):
        state = ctx.state
        result = getattr(tools, name)(self.host, state, **self._parameters(arguments))
        action = result.proposal
        if result.error or action is None:
            raise AccessError("invalid_change")
        state.proposals.pop(action.id, None)
        photo = self.session.photo()
        step = None
        if name == "propose_undo":
            step = self._history_step(action.oid)
            rows = self._history_preview(step, action.oid, photo)
        else:
            if action.change is None or action.network:
                raise AccessError("unsupported_fix")
            try:
                trial = project_from(photo)
                action.change(trial)
                after = trial.to_json()
                type(trial).from_json(after, check=True)
            except (ValueError, TypeError, KeyError, OverflowError) as error:
                raise AccessError("invalid_change") from error
            rows = list(_diff(photo, after))
        if not rows:
            raise AccessError("no_change")
        identifier = secrets.token_hex(16)
        data = {"proposal_id": identifier, "title": action.title, "changes": rows}
        answer = envelope(data, context=ctx.value)
        if response_size(answer) > RESPONSE_LIMIT:
            raise AccessError("result_too_large")
        stored_step = ref(step) if step is not None else None
        _retain(self.proposals, identifier, Proposal(owner, ctx, action, rows, time.monotonic() + CONTEXT_TTL, stored_step))
        return answer

    def _find(self, owner, identifier):
        proposal = self.proposals.get(identifier)
        if proposal is None or proposal.owner != owner or proposal.expires <= time.monotonic():
            raise AccessError("invalid_proposal")
        return proposal

    def _offer(self, owner, ctx, identifier):
        proposal = self._find(owner, identifier)
        if proposal.context is not ctx or proposal.outcome not in ("preview", "pending"):
            raise AccessError("invalid_proposal")
        if proposal.outcome == "preview":
            if self.review is not None:
                raise AccessError("busy")
            self._audit(owner, ctx.value, "apply_change", "confirmation_requested")
            proposal.outcome = "pending"
            deadline = min(ctx.expires, time.monotonic() + CONSENT_TIMEOUT)
            proposal.expires = deadline + CONTEXT_TTL
            self.review = (owner, ctx.stamp, identifier, deadline)
        return envelope({"proposal_id": identifier}, status="pending")

    def _receipt(self, owner, arguments):
        proposal = self._find(owner, arguments["proposal_id"])
        require_context(proposal.context.value, arguments)
        current = self._stamp(owner)
        if current[:2] != proposal.context.stamp[:2] or current[3:] != proposal.context.stamp[3:]:
            raise AccessError("stale_context")
        reply = proposal.reply
        ctx = self.contexts.get(owner)
        context = ctx.value if reply and ctx and ctx.value == reply["context"] and current == ctx.stamp else {}
        return envelope({"proposal_id": arguments["proposal_id"], "outcome": proposal.outcome},
                        context=context, status="pending" if proposal.outcome == "pending" else "ready")

    def review_details(self):
        self._expire()
        if self.review is None:
            return None
        owner, stamp, identifier, _deadline = self.review
        if self.session.revision != stamp[2]:
            self.confirm(False, denial="stale_context")
            return None
        if identifier is None:
            return {"type": "reserved"}
        proposal = self._find(owner, identifier)
        return {"type": "change", "title": proposal.action.title, "rows": proposal.rows}

    def confirm(self, accepted, *, denial="consent_denied"):
        if self.review is None:
            return
        owner, stamp, identifier, deadline = self.review
        self.review = None
        if time.monotonic() >= deadline:
            accepted, denial = False, "consent_timeout"
        proposal = self.proposals.get(identifier)
        if not accepted:
            if identifier is None:
                _retain(self.denials, owner, (stamp, time.monotonic() + CONTEXT_TTL, denial))
            elif proposal is not None:
                proposal.outcome = denial
            return
        revision = self.session.revision
        try:
            if self._stamp(owner) != stamp:
                raise AccessError("stale_context")
            if identifier is None:
                self._audit(owner, {}, "get_active_project", "window_consent")
                self._context(owner, stamp)
                return
            proposal = self._find(owner, identifier)
            ctx = self._current(owner, proposal.context.value)
            self._audit(owner, ctx.value, "apply_change", "window_confirmed")
            self._current(owner, ctx.value)
            self._apply(proposal)
        except AccessError as error:
            if proposal is not None:
                proposal.outcome = error.code
            elif identifier is None:
                _retain(self.denials, owner, (stamp, time.monotonic() + CONTEXT_TTL, error.code))
            return
        except Exception as error:  # The session rolls back a failed command. Observers may fail after commit.
            log.complain("MCP window command", error)
            if self.session.revision == revision:
                if proposal is not None:
                    proposal.outcome = "change_failed"
                return
        proposal.outcome = "applied"
        self.contexts.pop(owner, None)
        if not stamp[3] or stamp[4] == "allow":
            # Authorization is checked again when the receipt is requested.
            ctx = self._context(owner, (*stamp[:2], self.session.revision, *stamp[3:]))
            proposal.reply = {"context": ctx.value}

    def _apply(self, proposal):
        action = proposal.action
        if tools.changed_since(action, self.host):
            raise AccessError("stale_context")
        photo = self.session.photo()
        if proposal.step is not None:
            step = proposal.step()
            if step is None or self._history_step(action.oid) is not step:
                raise AccessError("stale_context")
            if self._history_preview(step, action.oid, photo) != proposal.rows:
                raise AccessError("stale_context")
            self.host.history(action.oid)
            return
        def apply_exact_change(project):
            action.change(project)
            if list(_diff(photo, project.to_json())) != proposal.rows:
                raise AccessError("stale_context")
        previous = self._history_step("undo")
        try:
            self.session.edit(action.title, apply_exact_change)
        finally:
            step = self._history_step("undo")
            if step is not None and step is not previous:
                _retain(self.steps, id(step), (ref(step), id(step.before), id(step.after)))
        if step is None or step is previous:
            raise AccessError("no_change")
