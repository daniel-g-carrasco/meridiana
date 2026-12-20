# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded result pages kept within an authorized context."""
import copy
import secrets
import time
from collections import OrderedDict
from itertools import islice
from threading import RLock

from .mcp_contracts import RESPONSE_LIMIT, AccessError, envelope, response_size

PAGE_TTL = 300
PAGE_LIMIT = 32
CONTEXT_LIMIT = 32


class Pages:
    def __init__(self, *, units_of, display_of):
        self.units_of = units_of
        self.display_of = display_of
        self.answers = OrderedDict()
        self.lock = RLock()
        self.generation = 0

    def first(self, answer):
        self.expire()
        with self.lock:
            generation = self.generation
        if response_size(answer) <= RESPONSE_LIMIT:
            return answer
        data = answer["data"]
        if not isinstance(data, dict):
            raise AccessError("result_too_large")
        lists = {key: value for key, value in data.items() if isinstance(value, list)}
        base = {key: value for key, value in data.items() if key not in lists}
        identifier = secrets.token_hex(16)
        def page():
            out = {**answer, "data": {**base, **{key: [] for key in lists}},
                   "units": {}, "display": {},
                   "pagination": {"answer_id": identifier, "page": 32, "pages": 32}}
            return copy.deepcopy(out)
        def fits(part):
            part["units"] = self.units_of(part["data"])
            part["display"] = self.display_of(part["data"])
            return response_size(part) <= RESPONSE_LIMIT
        current = page()
        if not fits(current):
            raise AccessError("result_too_large")
        pages = []
        for key, rows in lists.items():
            for row in rows:
                current["data"][key].append(row)
                if not fits(current):
                    current["data"][key].pop()
                    fits(current)
                    if not any(current["data"][k] for k in lists):
                        raise AccessError("result_too_large")
                    pages.append(current)
                    current = page()
                    current["data"][key].append(row)
                    if not fits(current):
                        raise AccessError("result_too_large")
        pages.append(current)
        if len(pages) > PAGE_LIMIT:
            raise AccessError("result_too_large")
        for index, part in enumerate(pages, 1):
            part["pagination"].update(page=index, pages=len(pages))
        with self.lock:
            if self.generation != generation:
                raise AccessError("stale_context")
            self.answers[identifier] = (time.monotonic() + PAGE_TTL, copy.deepcopy(answer["context"]), pages)
            while len(self.answers) > CONTEXT_LIMIT:
                self.answers.popitem(last=False)
        return copy.deepcopy(pages[0])

    def read(self, answer_id, page, context):
        self.expire()
        with self.lock:
            entry = self.answers.get(answer_id)
        if entry is None or entry[1] != context or type(page) is not int or not 2 <= page <= len(entry[2]):
            raise AccessError("stale_context")
        return copy.deepcopy(entry[2][page - 1])

    def expire(self):
        now = time.monotonic()
        with self.lock:
            self.answers = OrderedDict((key, entry) for key, entry in self.answers.items() if entry[0] > now)

    def clear(self):
        with self.lock:
            self.generation += 1
            self.answers.clear()

    def drop(self, context):
        with self.lock:
            self.answers = OrderedDict((key, entry) for key, entry in self.answers.items() if entry[1] != context)


def page_rows(rows, args, context, *, default=64, maximum=128):
    """One page of a list of rows with stable IDs: offset, limit and next_offset.

    The page halves until the whole answer fits one response."""
    offset = args.get("offset", 0)
    limit = min(args.get("limit", default), maximum)
    selected = list(islice(rows, offset, offset + limit + 1))
    more = len(selected) > limit
    selected = selected[:limit]
    while True:
        result = {"rows": selected, "next_offset": offset + len(selected) if more else None}
        if response_size(envelope(result, context=context)) <= RESPONSE_LIMIT:
            return result
        if len(selected) < 2:
            raise AccessError("result_too_large")
        selected = selected[:len(selected) // 2]
        more = True
