"""Which of Meridio's languages a text is in (R649, Daniel 15/11/2026: with the program in English the local model
answered in Italian, and the English voice read it «di merda»). A plain count of the short words each language
cannot do without (Language.words in i18n.LANGUAGES): no model, no network, nothing to install. No Qt."""

from __future__ import annotations

import re

from meridiana.i18n import LANGUAGES

_WORD = re.compile(r"(?:[^\W\d_]|')+")


def detect(text: str, least: int = 2) -> str:
    """The code of the language whose words outnumber every other's, with at least `least` of them; "" when the
    text does not say (too short, a name, a number, a tie)."""
    counts = {lang: 0 for lang in LANGUAGES}
    for word in _WORD.findall(text.lower()):
        word = word.strip("'")
        for lang, entry in LANGUAGES.items():
            if word in entry.words:
                counts[lang] += 1
    best = max(counts, key=counts.get)
    others = [n for lang, n in counts.items() if lang != best]
    return best if counts[best] >= least and counts[best] > max(others, default=0) else ""
