"""Apply R588 to the frozen reports whose synthetic projects have no sun map."""

from copy import deepcopy
import json

from profili.reference_storage import document
from profili.snapshot import REFERENCE


# The wording and missing-map blocks come from a16ec8cd and its Italian catalogue.
SUN_MAP = {
    "en": ("Sun map", "The sun map is missing or out of date. Update it in the design view to include it."),
    "it": ("Mappa di irraggiamento", "La mappa del sole è assente o da aggiornare. Aggiornala nella vista di progetto per includerla."),
}
# Number of dots from the historical Typst template's usable width, IBM Plex Sans Light advances at 9.5 pt,
# and the 2.2 pt repeat gap. The archived R588 report also gives 87 dots for the English title.
TOC_DOTS = {"en": 87, "it": 73}


def chapter_end(body, chapter):
    start = next(i for i, block in enumerate(body) if block["k"] == "chapter" and block["id"] == chapter)
    return next((i for i in range(start + 1, len(body)) if body[i]["k"] == "chapter"), len(body))


def missing_sun_map_blocks(lang):
    title, warning = SUN_MAP[lang]
    return [{"k": "section", "t": title, "c": "sun"}, {"k": "p", "t": warning, "style": ""}]


def insert_missing_sun_map(body, chapter, lang):
    """Insert the section and warning after the chosen chapter's blocks."""
    end = chapter_end(body, chapter)
    body[end:end] = missing_sun_map_blocks(lang)


def later_report_reference(frozen, bank, lang):
    data = deepcopy(frozen["data"])
    if bank == "pdf":
        # pypdf 7.4.2 inserts a space between the project and site in the header.
        # Only adapt the old fixture's first line. Keep comparing every character.
        for sheets in data.values():
            for i, page in enumerate(sheets):
                header, separator, body = page.partition("\n")
                sheets[i] = header.replace("Synthetic plantRho (MI)", "Synthetic plant Rho (MI)", 1) + separator + body
        title, warning = SUN_MAP[lang]
        pages = data["complete"]
        # The layout is chapter 2, with two existing sections. Its last text is on page 4, before the page break
        # for chapter 3. The contents on page 2 list sections in the same order.
        contents = pages[1].split("\n")
        next_chapter = next(i for i, line in enumerate(contents) if line.startswith("3. "))
        heading = f"2.3 {title}"
        contents.insert(next_chapter, heading + " ." * TOC_DOTS[lang] + " 4")
        pages[1] = "\n".join(contents)
        layout = pages[3].split("\n")
        layout[-3:-3] = [heading, warning]  # before the project name, date and page number in the footer
        pages[3] = "\n".join(layout)
    else:
        for templates in data.values():
            insert_missing_sun_map(templates["complete"]["document"]["body"], "layout", lang)
        # the checks of the laying (PIANO_POSA_R00 P4): the synthetic shed's rows by hand lie on each other
        laying = json.loads((REFERENCE.parent / "posa-successiva.json").read_text(encoding="utf-8"))["reports"]
        for name, said in laying.items():
            if name in data:
                body = data[name]["complete"]["document"]["body"]
                at = next(i for i, b in enumerate(body) if b.get("k") == "badge" and i + 1 < len(body)
                          and any(isinstance(r, dict) and r.get("group") for r in body[i + 1].get("rows", [])))
                body[at] = said[lang]["badge"]
                body[at + 1]["rows"][1:1] = said[lang]["rows"]
    revised = document(data, {}, compact=frozen["compact_lists"])
    return {**frozen, **{key: revised[key] for key in ("data", "sha256", "source_fields")}}
