"""Restore the frozen pipeline shape after checking the approved report and weather changes."""

from profili.report_reference import chapter_end, missing_sun_map_blocks


# SHA-256 of the fixture's canonical clear-sky TMY JSON, with no far horizon file (c8d04146).
WEATHER = ["d4f1611d5335f13029c5b00dfc513a672bb1675298bfa36ec64bbb4e57853ac2", ""]
REPORT_TEXT = {
    "en": (
        "Generic modules use typical electrical data. Select the actual modules for the final design.",
        "Consumption data: annual consumption and hourly profile estimated from the project.",
        "Economic results use indicative defaults for some inputs.",
        "MPPT window", "MPPT inputs", "not available",
    ),
    "it": (
        "I moduli generici usano dati elettrici tipici. Scegliere i moduli effettivi per il progetto definitivo.",
        "Consumo: consumo annuo e profilo orario stimati a partire dal progetto.",
        "I calcoli economici usano alcuni valori predefiniti indicativi.",
        "Finestra MPPT", "Ingressi MPPT", "non disponibile",
    ),
}


def normalize_pipeline(case, item, prior, lang, balance):
    problems = []
    result = item["result"]
    if result.get("weather_key") == WEATHER:
        del result["weather_key"]
    else:
        problems.append(f"/{case}/result/weather_key: expected {WEATHER!r}, got {result.get('weather_key')!r}")

    modules, load, finance, window, inputs, unavailable = REPORT_TEXT[lang]
    assumptions = [{"k": "p", "t": text, "style": ""}
                   for text in ([{"mark": "warn"}, " ", {"b": modules}], load, finance)]
    for template in ("compact", "complete"):
        body = item["report"][template]["document"]["body"]
        path = f"/{case}/report/{template}/document/body"
        # The original introductory paragraph and chart grid frame the new notes in both templates.
        if body[3:6] == assumptions:
            del body[3:6]
        else:
            problems.append(f"{path}/3: expected the three ordered report assumptions")
    path = f"/{case}/report/complete/document/body"
    try:
        end = chapter_end(body, "production")
    except StopIteration:
        problems.append(f"{path}: missing production chapter")
    else:
        if body[end - 2:end] == missing_sun_map_blocks(lang):
            del body[end - 2:end]
        else:
            problems.append(f"{path}/{end - 2}: expected R588 at the end of production")

    annex = next((i for i, block in enumerate(body) if block.get("id") == "annexes" and block["k"] == "chapter"), -1)
    column = next((block.get("right", []) for block in body[annex + 1:annex + 2] if block["k"] == "two"), [])
    rows = next((block["rows"] for block in column if block["k"] == "facts"), [])
    # The two cases with an inverter have a real MPPT voltage range. All four lack a declared input count.
    labels = (inputs,) if case.startswith("True_") else (window, inputs)
    for label in labels:
        idx = next((i for i, row in enumerate(rows) if row[0] == label), None)
        if idx is not None and rows[idx] == [label, unavailable]:
            rows[idx][1] = "–"
        else:
            problems.append(f"{path}/{annex + 1}/right/1/rows: expected {label!r} marked {unavailable!r}")

    code = "R-040.01" if case.startswith("True_") else "R-030.01"
    step = next((entry for entry in body if entry.get("code") == code and entry["k"] == "step"), {})
    if step.get("title") == prior["title"]:
        for field in ("tex", "example", "explanation", "worked"):
            key = "formula" if field == "tex" else field
            if field in step and step[field] == balance[key]:
                step[field] = prior[key]
            else:
                problems.append(f"{path}/{code}/{field}: expected the checked hourly balance field")
    else:
        problems.append(f"{path}/{code}: expected hourly balance")
    return problems
