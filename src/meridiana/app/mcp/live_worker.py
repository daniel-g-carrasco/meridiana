"""Keep stdio clients separate from the window's project and Qt event loop."""
import secrets

from meridiana.app.mcp_contracts import Permission, require_permission

from .contracts import REQUEST
from .live_contracts import registry
from .live_wire import exchange
from .operations import Budget, work_lock
from .reading import Reading


class LiveWorker:
    def __init__(self, endpoint, token, store, profile, *, editing=False):
        self.endpoint, self.token = endpoint, token
        self.client = secrets.token_hex(16)
        self.public = Reading(store, profile)
        self.active = 0
        self.work_lock = work_lock()
        self.registry = registry(editing)
        self.permissions = frozenset(Permission) if editing else frozenset({Permission.READ})

    def authorize(self, permission, _arguments):
        require_permission(self.permissions, permission)

    async def __call__(self, name, arguments):
        request = REQUEST.get()
        if request:
            request.check_replay()
        if name == "search_manual" or "manual_context" in arguments:
            return await self.public(name, arguments)
        return await Budget(self).call(self._exchange, name, arguments)

    def _exchange(self, name, arguments):
        return exchange(self.endpoint, {"token": self.token, "client": self.client, "tool": name, "arguments": arguments})

    async def validate_emission(self, answer, *, wire_id=None):
        context = answer.get("context", {})
        if "manual_context" in context:
            await self.public.validate_emission(answer, wire_id=wire_id)
        elif context and "outcome" not in (answer.get("data") or {}):
            await Budget(self).call(self._exchange, "validate", context)

    def close(self):
        self.public.close()
