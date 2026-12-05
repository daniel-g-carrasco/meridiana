"""Connect the read-only Meridiana registry to the shared stdio server."""
from meridiana.app.mcp_stdio import PendingInput as PendingInput
from meridiana.app.mcp_stdio import serve_stdio as serve_shared

from .contracts import REGISTRY


async def serve_stdio(dispatch, *, request_factory=None):
    await serve_shared(dispatch, name="Meridiana", registry=REGISTRY, request_factory=request_factory)
