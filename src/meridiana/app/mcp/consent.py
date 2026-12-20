"""The client's consent to read a reserved saved project (Settings > Privacy, «Ask»): yes or no, nothing more.

The protocols with a handshake (2025-11-25 and before) ask inside the call with the model's form
(app/mcp_review.ElicitationConsent): only yes or no (Daniel 11/12/2026: «Dal client solo Sì o No»). The protocol
2026-07-28 has no request inside a call: the question goes back as an InputRequiredResult with a single-use
challenge, and the answer comes with the call repeated. That part is Meridiana's own, until the model has it."""
import secrets
import time

import mcp_types as types

from meridiana.app.mcp_review import FORM, Decision, ElicitationConsent, Review, review_text

from .contracts import AccessError, request_id
from .policy import CONSENT_REQUIRED, CONSENT_TIMEOUT
from .server import PendingInput

MODERN = "2026-07-28"       # no request inside a call: the challenge comes back with the call repeated


def _review(message):
    return Review("consent", message, "MCP", seconds=CONSENT_TIMEOUT, session=False)


def _form_declared(ctx):
    """The client offers a form: a bare declaration is the older form support; URL-only is not a form."""
    capabilities = ctx.session.client_capabilities
    elicitation = capabilities.elicitation if capabilities else None
    return elicitation is not None and (elicitation.form is not None or elicitation.url is None)


class ConsentBroker:
    def __init__(self):
        self.pending = {}

    def __call__(self, ctx, params):
        broker = self
        form = ElicitationConsent.request_factory(ctx, params)

        class RequestConsent:
            protocol_version = ctx.protocol_version
            request_id = request_id(ctx.request_id)

            def check_replay(self):
                if params.request_state is not None or params.input_responses is not None:
                    raise AccessError("consent_denied")

            async def consent(self, key, message):
                if ctx.protocol_version != MODERN:
                    if not form.available():
                        raise AccessError("consent_required", CONSENT_REQUIRED)
                    return await form.ask(_review(message)) is Decision.YES
                if not _form_declared(ctx):
                    raise AccessError("consent_required", CONSENT_REQUIRED)
                return broker.challenge(params, key, message)
        return RequestConsent()

    def challenge(self, params, key, message):
        """The protocol 2026-07-28: the answer to the challenge this process gave, once, else a new challenge."""
        now = time.monotonic()
        self.pending = {nonce: entry for nonce, entry in self.pending.items() if entry[1] > now}
        if params.request_state is not None:
            entry = self.pending.pop(params.request_state, None)
            if entry is None or entry[0] != key:
                raise AccessError("consent_denied")
            answers = params.input_responses or {}
            if set(answers) != {params.request_state}:
                raise AccessError("consent_denied")
            answer = answers.get(params.request_state)
            return (isinstance(answer, types.ElicitResult) and answer.action == "accept"
                    and isinstance(answer.content, dict) and answer.content == {"decision": "yes"})
        if params.input_responses:
            raise AccessError("consent_denied")
        if len(self.pending) >= 8:
            raise AccessError("busy")
        nonce = secrets.token_hex(16)
        self.pending[nonce] = (key, now + CONSENT_TIMEOUT)
        raise PendingInput(types.InputRequiredResult(input_requests={nonce: types.ElicitRequest(
            params=types.ElicitRequestFormParams(message=review_text(_review(message)), requested_schema=FORM))},
            request_state=nonce))

    def close(self):
        self.pending.clear()
