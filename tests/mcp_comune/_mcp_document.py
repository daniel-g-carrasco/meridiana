# SPDX-License-Identifier: GPL-3.0-or-later
"""An invented document for the common MCP tests: a title and entries with stable IDs, with undo."""
import copy

import _setup

catalogue = _setup.shared("app.mcp_catalogue")
contracts = _setup.shared("app.mcp_contracts")


class Working:
    def __init__(self, value):
        self.value = value


class Notes:
    def __init__(self, value=None, *, editable=True):
        self.value = value or {"title": "Example", "entries": [{"id": "e1", "text": "First"}]}
        self.done, self.undone = [], []
        self.can_edit = editable
        self.occupied = False
        self.selected = None

    def working_copy(self):
        return Working(copy.deepcopy(self.value))

    def value_of(self, working):
        return copy.deepcopy(working.value)

    def commit(self, _title, working):
        self.done.append((self.value, copy.deepcopy(working.value)))
        self.value = copy.deepcopy(working.value)
        self.undone.clear()

    def undo(self):
        before, after = self.done.pop()
        self.value = copy.deepcopy(before)
        self.undone.append((before, after))

    def redo(self):
        before, after = self.undone.pop()
        self.value = copy.deepcopy(after)
        self.done.append((before, after))

    def can_undo(self):
        return bool(self.done)

    def can_redo(self):
        return bool(self.undone)

    def editable(self):
        return self.can_edit

    def busy(self):
        return self.occupied

    def summary(self):
        return {"title": self.value["title"], "entries": len(self.value["entries"]),
                "can_undo": self.can_undo(), "can_redo": self.can_redo()}

    def totals(self, value):
        return {"entries": len(value["entries"])}

    def step(self, action):
        if action == "undo":
            before, after = self.done[-1]
            return after, before
        before, after = self.undone[-1]
        return before, after

    def by_hand(self, title):
        """A change made in the window, outside the assistant."""
        self.value = {**self.value, "title": title}

    def by_hand_step(self, title):
        """The operator's own change in the window, with its own undo step."""
        after = {**self.value, "title": title}
        self.done.append((self.value, copy.deepcopy(after)))
        self.value = after
        self.undone.clear()


def set_title(working, title):
    working.value["title"] = title


def add_entry(working, text, after_id=""):
    entries = working.value["entries"]
    number = 1 + max((int(entry["id"][1:]) for entry in entries), default=0)
    at = len(entries) if not after_id else 1 + [entry["id"] for entry in entries].index(after_id)
    entries.insert(at, {"id": f"e{number}", "text": text})


def remove_entry(working, entry_id):
    entries = working.value["entries"]
    entries.pop([entry["id"] for entry in entries].index(entry_id))


def select(document, entry_id):
    document.selected = entry_id
    return {"selected": entry_id}


def export(document, path, heading=""):
    lines = [heading] if heading else []
    path.write_text("\n".join([*lines, *(entry["text"] for entry in document.value["entries"])]), encoding="utf-8")


def operations():
    return [
        catalogue.Operation("title_read", "Read the title.", {}, lambda document: {"title": document.value["title"]}),
        catalogue.Operation("everything", "Read every entry at once.", {},
                            lambda document: {"entries": document.value["entries"]}),
        catalogue.Operation("entries", "Read entries with stable IDs.", {},
                            lambda document: iter(document.value["entries"]), kind="rows"),
        catalogue.Operation("entry_select", "Select an entry in the window.", {"entry_id": contracts.TEXT},
                            select, kind="view"),
        catalogue.Operation("title_set", "Change the title.", {"title": contracts.TEXT}, set_title, kind="edit",
                            describe=lambda value, _arguments: {"title": value["title"]}),
        catalogue.Operation("entry_add", "Add an entry after an entry ID, or at the end.",
                            {"text": contracts.TEXT, "after_id": contracts.VALUE}, add_entry, kind="edit",
                            optional=("after_id",)),
        catalogue.Operation("entry_remove", "Remove an entry.", {"entry_id": contracts.TEXT}, remove_entry,
                            kind="edit"),
        catalogue.Operation("export_text", "Write the entries to a new text file.", {"heading": contracts.VALUE},
                            export, kind="file", suffix=".txt", optional=("heading",)),
        catalogue.Operation("fetch", "Count a word in the example source.", {"key": contracts.TEXT}, "_mcp_job",
                            kind="network", describe=lambda _value, arguments: {"key": arguments["key"]}),
    ]


def make_catalogue(extra=()):
    return catalogue.Catalogue([*operations(), *extra])
