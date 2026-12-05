"""Request-scoped SDK elicitation, with opaque single-use server-side challenges."""
import secrets
import time

import mcp_types as types

from .contracts import AccessError, request_id
from .policy import CONSENT_REQUIRED, CONSENT_TIMEOUT
from .server import PendingInput

SCHEMA = {"type": "object", "properties": {"consent": {"type": "boolean", "title": "Consent"}},
          "required": ["consent"], "additionalProperties": False}


class ConsentBroker:
    def __init__(self):
        self.pending = {}

    def __call__(self, ctx, params):
        broker = self

        class RequestConsent:
            wait_time = 0
            protocol_version = ctx.protocol_version
            request_id = request_id(ctx.request_id)
            def check_replay(self):
                if params.request_state is not None or params.input_responses is not None:
                    raise AccessError("consent_denied")

            async def consent(self, key, message):
                capabilities = ctx.session.client_capabilities
                elicitation = capabilities.elicitation if capabilities else None
                # The pinned SDK treats a bare declaration as legacy form support; URL-only is insufficient.
                if elicitation is None or (elicitation.form is None and elicitation.url is not None):
                    raise AccessError("consent_required", CONSENT_REQUIRED)
                if ctx.protocol_version == "2025-11-25":
                    waiting = time.monotonic()
                    try:
                        result = await ctx.session.elicit_form(message, SCHEMA, ctx.request_id)
                    finally:
                        self.wait_time += time.monotonic() - waiting
                    return (result.action == "accept" and isinstance(result.content, dict)
                            and set(result.content) == {"consent"} and result.content.get("consent") is True)
                now = time.monotonic()
                broker.pending = {n: entry for n, entry in broker.pending.items() if entry[1] > now}
                if params.request_state is not None:
                    entry = broker.pending.pop(params.request_state, None)
                    if entry is None or entry[0] != key:
                        raise AccessError("consent_denied")
                    answers = params.input_responses or {}
                    if set(answers) != {params.request_state}:
                        raise AccessError("consent_denied")
                    answer = answers.get(params.request_state)
                    return (isinstance(answer, types.ElicitResult) and answer.action == "accept"
                            and isinstance(answer.content, dict) and set(answer.content) == {"consent"}
                            and answer.content.get("consent") is True)
                if params.input_responses:
                    raise AccessError("consent_denied")
                if len(broker.pending) >= 8:
                    raise AccessError("busy")
                nonce = secrets.token_hex(16)
                broker.pending[nonce] = (key, now + CONSENT_TIMEOUT)
                raise PendingInput(types.InputRequiredResult(input_requests={nonce: types.ElicitRequest(
                    params=types.ElicitRequestFormParams(message=message, requested_schema=SCHEMA))}, request_state=nonce))
        return RequestConsent()

    def close(self):
        self.pending.clear()
