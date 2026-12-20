# SPDX-License-Identifier: GPL-3.0-or-later
"""Toolkit-free MCP contracts shared by host adapters."""
from __future__ import annotations

import hashlib
import json
import math
from contextvars import ContextVar
from dataclasses import dataclass, field
from enum import Enum, StrEnum
from typing import Protocol

REQUEST_LIMIT = 32 * 1024
ID_LIMIT = 128
RESPONSE_LIMIT = 16 * 1024
DEPTH_LIMIT = 64
GROUP_LIMIT = 500


def object_schema(properties, required=()):
    return {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}


TEXT = {"type": "string", "minLength": 1, "maxLength": 512}
VALUE = {"type": "string", "maxLength": 4096}
IDS = {"type": "array", "items": TEXT, "minItems": 1, "uniqueItems": True}
INDEX = {"type": "integer", "minimum": 0, "maximum": 2**31 - 1}
PAGE = {"offset": INDEX, "limit": {"type": "integer", "minimum": 1, "maximum": 128}}
CONTEXT_NAMES = ("document_handle", "revision")


def fields(keys):
    """A non-empty object of named string values, for "change these fields" arguments."""
    return {**object_schema(dict.fromkeys(keys, VALUE)), "minProperties": 1}


def context_schema(names=CONTEXT_NAMES):
    return dict.fromkeys(names, TEXT)


def finite(value):
    """No NaN or infinity anywhere in a JSON value."""
    if isinstance(value, float) and not math.isfinite(value):
        return False
    if isinstance(value, dict):
        return all(finite(v) for v in value.values())
    if isinstance(value, list):
        return all(finite(v) for v in value)
    return True


def bounded_json(value, depth=DEPTH_LIMIT):
    pending = [(value, 0)]
    while pending:
        item, level = pending.pop()
        if level > depth:
            return False
        if isinstance(item, dict):
            pending.extend((child, level + 1) for child in item.values())
        elif isinstance(item, list):
            pending.extend((child, level + 1) for child in item)
    return True

OUTPUT = object_schema({"schema_version": {"const": 1}, "context": {"type": "object"},
    "status": {"enum": ["ready", "not_computed", "pending", "stale", "not_available"]},
    "data": {}, "units": {"type": "object"}, "display": {"type": "object"},
    "error": object_schema({"code": {"type": "string"}, "message": {"type": "string"}}, ("code", "message")),
    "pagination": {"type": "object"}}, ("schema_version", "context", "status", "data", "units", "display"))


class Level(StrEnum):
    """What the operator grants. Each level is granted on its own."""
    READ = "read"          # read the document
    VIEW = "view"          # move the open window: selection, page, zoom
    EDIT = "edit"          # proposals, apply, undo and redo in memory
    WRITE = "write"        # new files in a granted destination
    NETWORK = "network"    # one network child process per call


class Permission(str, Enum):
    """The older names, kept for the copies already in the apps: see level_of()."""
    READ = "read"
    PROPOSE = "propose"
    APPLY = "apply"
    UNDO = "undo"


LEVEL_OF = {Permission.READ: Level.READ, Permission.PROPOSE: Level.EDIT,
            Permission.APPLY: Level.EDIT, Permission.UNDO: Level.EDIT}


def level_of(value):
    """The level of a Level, a Permission or their string value."""
    if isinstance(value, Permission):
        return LEVEL_OF[value]
    if isinstance(value, Level):
        return value
    try:
        return Level(value)
    except ValueError:
        return LEVEL_OF[Permission(value)]


def require_permission(allowed, permission):
    if permission not in allowed:
        raise AccessError("permission_denied")


@dataclass(frozen=True)
class Limits:
    group: int = GROUP_LIMIT       # operations in one proposal
    per_minute: int = 1000         # operations proposed in 60 seconds
    contexts: int = 32             # retained proposals, pages and answers
    context_ttl: int = 300         # seconds a proposal or an answer page lives
    confirm_seconds: int = 60      # the operator's time to decide
    concurrent: int = 8            # jobs running at once
    trusted_per_minute: int = 30   # requests a trusted session lets through in 60 s; past them it asks again
    trusted_per_session: int = 500 # and in the whole session
    read_seconds: float = 60       # a heavy read's time (Operation.heavy)
    trust_idle: float = 300        # seconds without a call that end the trust (review M6): as long as a proposal or
                                   # a page lives (context_ttl), what the assistant leaves unused for 5 minutes ends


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
    level: Level | None = field(default=None, kw_only=True)

    @property
    def schema(self):
        return json.loads(self.schema_json)

    @property
    def access(self):
        """The level: declared, or derived from the older permission."""
        return self.level if self.level is not None else LEVEL_OF[self.permission]

    @property
    def grant(self):
        """What the host's authorize callback receives: the older permission for older specs."""
        return self.permission if self.level is None else self.level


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
