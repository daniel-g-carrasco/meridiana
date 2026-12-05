# SPDX-License-Identifier: GPL-3.0-or-later
"""Local stdio adapter for the official MCP SDK."""
from __future__ import annotations

import asyncio
import json
import math
import sys

import anyio
import mcp_types as types
from jsonschema import Draft202012Validator
from mcp.server import Server
from mcp.server.stdio import stdio_server

from .mcp_contracts import (
    ID_LIMIT,
    OUTPUT,
    REQUEST,
    REQUEST_LIMIT,
    RESPONSE_LIMIT,
    AccessError,
    Permission,
    failure,
    response_size,
)


def _finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        return False
    if isinstance(value, dict):
        return all(_finite(v) for v in value.values())
    if isinstance(value, list):
        return all(_finite(v) for v in value)
    return True


class PendingInput(Exception):
    def __init__(self, result):
        self.result = result


def _bounded_json(value):
    pending = [(value, 0)]
    while pending:
        item, depth = pending.pop()
        if depth > 64:
            return False
        if isinstance(item, dict):
            pending.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            pending.extend((child, depth + 1) for child in item)
    return True


def make_server(dispatch, *, name, registry, authorize=None, request_factory=None):
    """Register host tools. Mutation requires a host authorization callback."""
    registry = dict(registry)
    if authorize is None and any(spec.permission != Permission.READ for spec in registry.values()):
        raise ValueError("Mutation tools require a host authorization callback")

    async def list_tools(ctx, params):
        return types.ListToolsResult(tools=[types.Tool(name=s.name, description=s.description,
            input_schema=s.schema, output_schema=OUTPUT,
            annotations=types.ToolAnnotations(
                read_only_hint=s.permission == Permission.READ,
                destructive_hint=s.permission in (Permission.APPLY, Permission.UNDO),
                idempotent_hint=s.permission == Permission.READ,
                open_world_hint=False))
            for s in registry.values()])

    async def call_tool(ctx, params):
        token = REQUEST.set(None)
        try:
            if params.name not in registry:
                raise AccessError("unknown_tool")
            args = params.arguments or {}
            spec = registry[params.name]
            if not _finite(args) or not Draft202012Validator(spec.schema).is_valid(args):
                raise AccessError("invalid_arguments")
            if authorize is not None:
                authorize(spec.permission, args)
            if request_factory is not None:
                REQUEST.set(request_factory(ctx, params))
            # Human consent has a separate deadline in the injected policy.
            result = await dispatch(params.name, args)
            if not _finite(result):
                raise AccessError("invalid_result")
            Draft202012Validator(OUTPUT).validate(result)
            if response_size(result) > RESPONSE_LIMIT:
                raise AccessError("result_too_large")
        except PendingInput as pending:
            return pending.result
        except AccessError as error:
            result = failure(error.code, error.message)
        except asyncio.CancelledError:
            raise
        except Exception:  # noqa: BLE001 - never send host tracebacks or arguments over the wire
            result = failure("internal_error")
        finally:
            REQUEST.reset(token)
        return types.CallToolResult(content=[types.TextContent(type="text", text=json.dumps(
            result, ensure_ascii=False, allow_nan=False))], structured_content=result, is_error="error" in result)

    return Server(name, version="1", on_list_tools=list_tools, on_call_tool=call_tool)


class BoundedInput:
    """Bound bytes before the SDK parses a frame, including unterminated input."""
    def __init__(self):
        self.stream = sys.stdin.buffer

    def __aiter__(self):
        return self

    async def __anext__(self):
        while True:
            raw = await anyio.to_thread.run_sync(self.stream.readline, REQUEST_LIMIT + 1, abandon_on_cancel=True)
            if not raw or len(raw) > REQUEST_LIMIT:
                raise StopAsyncIteration
            try:
                text = raw.decode("utf-8")
                # The SDK parser accepts nonfinite JSON numbers: reject them here.
                frame = json.loads(text, parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
                if not isinstance(frame, dict) or not _bounded_json(frame):
                    sys.stdout.write('{"jsonrpc":"2.0","id":null,"error":{"code":-32600,"message":"Invalid request"}}\n')
                    sys.stdout.flush()
                    continue
                if isinstance(frame, dict) and "id" in frame:
                    identifier = frame["id"]
                    if type(identifier) not in (str, int) or len(str(identifier).encode("utf-8")) > ID_LIMIT:
                        sys.stdout.write('{"jsonrpc":"2.0","id":null,"error":{"code":-32600,"message":"Invalid request identifier"}}\n')
                        sys.stdout.flush()
                        continue
                return text
            except (ValueError, UnicodeError, RecursionError):
                # The SDK drops parse failures. Emit the protocol's redacted parse error.
                sys.stdout.write('{"jsonrpc":"2.0","id":null,"error":{"code":-32700,"message":"Parse error"}}\n')
                sys.stdout.flush()


class GuardedOutput:
    """Revalidate prepared data at the actual stdio emission boundary."""
    def __init__(self, dispatch):
        self.dispatch = dispatch

    async def write(self, text):
        frame = json.loads(text)
        if len(text.encode("utf-8")) > RESPONSE_LIMIT:
            frame = {"jsonrpc": "2.0", "id": frame.get("id"),
                     "error": {"code": -32000, "message": "Response exceeds the server limit."}}
            text = json.dumps(frame, ensure_ascii=False, allow_nan=False) + "\n"
        structured = frame.get("result", {}).get("structuredContent")
        validate = getattr(self.dispatch, "validate_emission", None)
        if structured and validate:
            try:
                await validate(structured, wire_id=frame.get("id"))
            except AccessError as rejected:
                error = failure(rejected.code)
                metadata = {key: frame["result"][key] for key in ("_meta", "resultType") if key in frame["result"]}
                frame["result"] = {**metadata, "isError": True, "structuredContent": error,
                    "content": [{"type": "text", "text": json.dumps(error)}]}
                text = json.dumps(frame, ensure_ascii=False, allow_nan=False) + "\n"
        sys.stdout.write(text)

    async def flush(self):
        sys.stdout.flush()


async def serve_stdio(dispatch, *, name, registry, authorize=None, request_factory=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="strict", newline="\n")
    server = make_server(dispatch, name=name, registry=registry, authorize=authorize, request_factory=request_factory)
    async with stdio_server(stdin=BoundedInput(), stdout=GuardedOutput(dispatch)) as (incoming, outgoing):
        await server.run(incoming, outgoing, server.create_initialization_options())
