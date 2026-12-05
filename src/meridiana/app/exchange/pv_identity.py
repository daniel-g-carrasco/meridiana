"""Local continuity of exchange IDs, keyed by the native project UUID."""
from collections import defaultdict
from contextlib import contextmanager
import json
import sqlite3
from uuid import uuid4


def token(source):
    return json.dumps(source, ensure_ascii=False, separators=(",", ":"))


class Identities:
    """Keep the latest observed source associations. Fresh UUIDs never recycle a retired ID."""

    def __init__(self, scopes):
        self.scopes = scopes

    def assign(self, scope, sources):
        """Resolve exact source anchors first, then a unique surviving association in both directions."""
        previous = self.scopes.get(scope, {})
        current = {token(key): sorted(set(hints)) for key, hints in sources.items()}
        assigned = {key: previous[key][0] for key in current.keys() & previous.keys()}
        by_hint = defaultdict(set)
        for key in previous.keys() - assigned.keys():
            for hint in previous[key][1]:
                by_hint[hint].add(key)
        matches, claims = {}, defaultdict(set)
        for key in current.keys() - assigned.keys():
            matches[key] = {past for hint in current[key] for past in by_hint[hint]}
            for past in matches[key]:
                claims[past].add(key)
        for key, candidates in matches.items():
            if len(candidates) == 1:
                past = next(iter(candidates))
                if len(claims[past]) == 1:
                    assigned[key] = previous[past][0]
        for key in current.keys() - assigned.keys():
            assigned[key] = scope.rsplit("/", 1)[-1] + "-" + uuid4().hex
        self.scopes[scope] = {key: [assigned[key], hints] for key, hints in current.items()}
        return {source: assigned[token(source)] for source in sources}

    def variants(self, variants):
        before = self.scopes.get("variant", {}).copy()
        active = self.assign("variant", {vid: () for vid in variants})
        retired = {value[0] for key, value in before.items() if key not in self.scopes["variant"]}
        if retired:
            self.scopes = {key: value for key, value in self.scopes.items() if key.split("/")[0] not in retired}
        return active


@contextmanager
def ledger(directory, project_id):
    """Serialise exports of the same project across processes on this profile."""
    directory.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(directory / (project_id + ".sqlite3"))
    try:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("CREATE TABLE IF NOT EXISTS identity (id INTEGER PRIMARY KEY, scopes TEXT NOT NULL)")
            row = connection.execute("SELECT scopes FROM identity WHERE id=1").fetchone()
            identities = Identities(json.loads(row[0]) if row else {})
            yield identities, connection
    finally:
        connection.close()


def read(directory, project_id):
    """Inspect the last exported associations without creating or changing a ledger."""
    path = directory / (project_id + ".sqlite3")
    if not path.is_file():
        return Identities({})
    connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        row = connection.execute("SELECT scopes FROM identity WHERE id=1").fetchone()
        return Identities(json.loads(row[0]) if row else {})
    finally:
        connection.close()


def remember(identities, connection):
    connection.execute("INSERT OR REPLACE INTO identity (id, scopes) VALUES (1, ?)",
                       (json.dumps(identities.scopes, ensure_ascii=False, separators=(",", ":")),))
    connection.commit()
