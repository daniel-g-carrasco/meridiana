"""Reserved data policy, scoped grants and fail-closed audit before disclosure."""
from __future__ import annotations

import asyncio
import json
import secrets
import time
import threading
from collections import OrderedDict
from pathlib import Path

from meridiana.app.platform import config, log

from .contracts import AccessError, REQUEST
from .files import stable_bytes

CONSENT_TIMEOUT = 120
CONSENT_MESSAGE = (
    "Il progetto è riservato. Il cliente MCP può inviare i dati a servizi esterni, anche nel cloud. "
    "Consentire la lettura di questo progetto per questa sessione?")
CONSENT_REQUIRED = (
    "Questo cliente non supporta la conferma richiesta. In Meridiana apri Impostazioni > Privacy > "
    "Accesso MCP ai progetti riservati. Per consentire la lettura scegli Consenti sempre dopo aver letto "
    "l’avviso, oppure usa un cliente che supporta la conferma.")


class Policy:
    def __init__(self, profile, store):
        self.profile = Path(profile)
        self.store = store
        self.grants = OrderedDict()
        self.pending = 0
        self.grant_lock = threading.RLock()

    def state(self):
        path = self.profile / "quick-profile" / "config" / "config.json"
        try:
            if not path.exists():
                return "ask", ("absent",)
            raw, fingerprint = stable_bytes(path, 1024 * 1024)
            cfg = config.parse_readonly(raw)
            return cfg.mcp_reserved_policy, fingerprint
        except (AccessError, OSError, ValueError, TypeError):
            return "block", ("unreadable",)

    async def authorize(self, snapshot, adapter, *, budget=None):
        def inspect():
            self.store.validate(snapshot)
            return self.state()
        choice, stamp = await budget.call(inspect) if budget else inspect()
        if not snapshot.project.reserved:
            if adapter is not None and hasattr(adapter, "check_replay"):
                adapter.check_replay()
            return stamp
        if choice == "block":
            raise AccessError("reserved_blocked")
        key = (snapshot.handle, snapshot.revision, stamp)
        if choice == "allow" or key in self.grants:
            if adapter is not None and hasattr(adapter, "check_replay"):
                adapter.check_replay()
        if choice == "ask" and key not in self.grants:
            if adapter is None:
                raise AccessError("consent_required", CONSENT_REQUIRED)
            if self.pending >= 8:
                raise AccessError("busy")
            self.pending += 1
            waiting = time.monotonic()
            try:
                accepted = await asyncio.wait_for(adapter.consent(key, CONSENT_MESSAGE), CONSENT_TIMEOUT)
            except TimeoutError as error:
                raise AccessError("consent_timeout") from error
            finally:
                self.pending -= 1
                if budget:
                    budget.extend(time.monotonic() - waiting)
            if budget:
                await budget.call(self.validate, snapshot, stamp)
            else:
                self.validate(snapshot, stamp)
            if accepted is not True:
                raise AccessError("consent_denied")
            with self.grant_lock:
                self.grants[key] = time.monotonic()
                while len(self.grants) > 32:
                    self.grants.popitem(last=False)
        if budget:
            await budget.call(self.validate, snapshot, stamp)
        else:
            self.validate(snapshot, stamp)
        return stamp

    def validate(self, snapshot, stamp):
        self.store.validate(snapshot)
        if self.state()[1] != stamp:
            self.clear()
            raise AccessError("stale_context")

    def before_reply(self, snapshot, stamp, name, size, *, duration_ms=0, status="ready"):
        self.validate(snapshot, stamp)
        adapter = REQUEST.get()
        event = {"request_id": getattr(adapter, "request_id", secrets.token_hex(8)), "client": "stdio",
            "protocol": getattr(adapter, "protocol_version", "not_observed"),
            "handle": snapshot.handle, "revision": snapshot.revision, "tool": name,
            "policy": self.state()[0], "outcome": status, "duration_ms": duration_ms, "bytes": size}
        if not log.note(json.dumps(event, separators=(",", ":")), path=self.profile / "mcp-audit.log", required=True):
            raise AccessError("audit_unavailable")
        self.validate(snapshot, stamp)

    def clear(self):
        with self.grant_lock:
            self.grants.clear()

    def drop_handle(self, handle):
        with self.grant_lock:
            self.grants = OrderedDict((key, value) for key, value in self.grants.items() if key[0] != handle)
