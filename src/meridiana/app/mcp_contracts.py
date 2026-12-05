# SPDX-License-Identifier: GPL-3.0-or-later
"""Toolkit-free MCP contracts shared by host adapters."""
from __future__ import annotations

import hashlib
import json
from contextvars import ContextVar
from dataclasses import dataclass
from enum import Enum
from typing import Protocol

REQUEST_LIMIT = 32 * 1024
ID_LIMIT = 128
RESPONSE_LIMIT = 16 * 1024



def object_schema(properties, required=()):
    return {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}


TEXT = {"type": "string", "minLength": 1, "maxLength": 512}

OUTPUT = object_schema({"schema_version": {"const": 1}, "context": {"type": "object"},
    "status": {"enum": ["ready", "not_computed", "pending", "stale", "not_available"]},
    "data": {}, "units": {"type": "object"}, "display": {"type": "object"},
    "error": object_schema({"code": {"type": "string"}, "message": {"type": "string"}}, ("code", "message")),
    "pagination": {"type": "object"}}, ("schema_version", "context", "status", "data", "units", "display"))


class Permission(str, Enum):
    READ = "read"
    PROPOSE = "propose"
    APPLY = "apply"
    UNDO = "undo"


def require_permission(allowed, permission):
    if permission not in allowed:
        raise AccessError("permission_denied")


def require_context(expected, provided):
    """Check every part of the host's opaque document/revision context."""
    if any(provided.get(key) != value for key, value in expected.items()):
        raise AccessError("stale_context")


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    schema_json: str
    permission: Permission = Permission.READ

    @property
    def schema(self):
        return json.loads(self.schema_json)


def envelope(data=None, *, context=None, status="ready", units=None, display=None):
    return {"schema_version": 1, "context": context or {}, "status": status, "data": data,
            "units": units or {}, "display": display or {}}


class AccessError(Exception):
    def __init__(self, code, message="The requested data is unavailable."):
        super().__init__(message)
        self.code = code
        self.message = message


def failure(code, message="The requested data is unavailable."):
    return {**envelope(status="not_available"), "error": {"code": code, "message": message}}


def response_size(value):
    """Account for both copies of the payload and JSON escaping, plus the RPC stamp."""
    text = json.dumps(value, ensure_ascii=False, allow_nan=False)
    wire = {"content": [{"type": "text", "text": text}], "structuredContent": value, "isError": False}
    return len(json.dumps(wire, ensure_ascii=False, allow_nan=False).encode("utf-8")) + 1024


def request_id(value):
    return value if type(value) is int else hashlib.sha256(str(value).encode()).hexdigest()[:16]


class RequestAccess(Protocol):
    async def consent(self, key: tuple, message: str) -> bool: ...


REQUEST: ContextVar[RequestAccess | None] = ContextVar("mcp_request", default=None)
