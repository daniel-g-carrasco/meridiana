"""Offline place suggestions: ISTAT municipalities and sites read from recent Meridiana projects."""

from __future__ import annotations

import gzip
import json
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

from meridiana.app.platform import log, paths


@dataclass(frozen=True)
class PlaceSuggestion:
    name: str
    province: str
    region: str
    lat: float
    lon: float
    code: str = ""
    source: str = "ISTAT"
    terms: str = ""

    @property
    def display(self) -> str:
        return ", ".join(part for part in (self.name, self.province) if part)


@lru_cache(maxsize=1)
def municipalities() -> tuple[PlaceSuggestion, ...]:
    source = paths.shipped("istat", "comuni-2026-02-21.json.gz")
    if source is None:
        return ()
    with gzip.open(source, "rt", encoding="utf-8") as stream:
        rows = json.load(stream)
    return tuple(PlaceSuggestion(**row) for row in rows)


def recent(files: list[str], cancelled=lambda: False) -> list[PlaceSuggestion]:
    from meridiana.core.model import model
    found = []
    for name in files:
        if cancelled():
            break
        path = Path(name)
        if not path.is_file():
            continue
        try:
            project, _notice = model.Project.load(path)
        except (OSError, ValueError) as error:
            log.complain(f"recent project place: {path.name}", error)
            continue
        found.append(PlaceSuggestion(project.site.address or project.name, "", "", project.site.lat, project.site.lon,
                                     source="project", terms=project.name))
    return found


def _fold(text: str) -> str:
    return unicodedata.normalize("NFKD", text).casefold().encode("ascii", "ignore").decode()


def from_index(rows) -> list[PlaceSuggestion]:
    return [
        PlaceSuggestion(row.get("address") or row.get("title") or row["name"],
                        row.get("job_code", ""), "", row["lat"], row["lon"], source="project",
                        terms=" ".join(row.get(key, "") for key in ("title", "client_name", "job_name")))
        for row in rows if not row.get("error") and "lat" in row and "lon" in row
    ]


def search(text: str, choices, limit: int = 8, cancelled=lambda: False) -> list[PlaceSuggestion]:
    words = _fold(text.replace(",", " ").strip()).split()
    text = " ".join(words)
    if len(text) < 2:
        return []

    exact, unmatched = [], []
    for choice in choices:
        if cancelled():
            return []
        name = _fold(choice.name)
        where = f"{name} {_fold(choice.province)} {_fold(choice.region)} {_fold(choice.terms)}"
        score = (choice.source != "project", not name.startswith(text),
                 name.find(text) if text in name else 999, name)
        if all(word in where for word in words):
            exact.append((score, choice))
        elif len(text) >= 4:
            unmatched.append((score, choice, where))

    found = {}

    def add_ranked(ranked):
        for _score, choice in sorted(ranked, key=lambda pair: pair[0]):
            found.setdefault((choice.name, choice.lat, choice.lon), choice)
            if len(found) == limit:
                return True
        return False

    # Exact results always rank first. Only look for typos if distinct exact results leave room.
    if add_ranked(exact):
        return list(found.values())

    @lru_cache(maxsize=None)
    def near(word, part):
        # Many municipalities share a province or region.
        return abs(len(word) - len(part)) <= 2 and SequenceMatcher(None, word, part).ratio() >= 0.74

    fuzzy = []
    for score, choice, where in unmatched:
        if cancelled():
            return []
        parts = where.split()
        if all(word in where or len(word) >= 4 and any(near(word, part) for part in parts) for word in words):
            fuzzy.append((score, choice))
    add_ranked(fuzzy)
    return list(found.values())
