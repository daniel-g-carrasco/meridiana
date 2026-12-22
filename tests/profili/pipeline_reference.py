"""Restore the frozen pipeline shape after checking the approved report and weather changes."""

from profili.report_reference import chapter_end, missing_sun_map_blocks


# SHA-256 of the fixture's canonical clear-sky TMY JSON, with no far horizon file (c8d04146).
WEATHER = ["d4f1611d5335f13029c5b00dfc513a672bb1675298bfa36ec64bbb4e57853ac2", ""]
# Meridiana 0.2.5 labels the cached clear-sky fixture as synthetic and describes the generic weather offset.
WEATHER_TEXT = {
    "en": ("Weather", "synthetic typical weather year", "data",
           "Every hour of the typical year, at the instant its irradiance represents "
           "(the hour plus the weather data's time offset), with refraction."),
    "it": ("Meteo", "anno meteo tipo sintetico", "dato",
           "Per ogni ora dell’anno tipo, all’istante a cui si riferisce l’irradianza "
           "(ora più scarto temporale dei dati meteo), con rifrazione."),
}
# Raw report positions before the summary notes and missing sun map are removed.
# The additional shadow sections and the wired plant account for the differences between cases.
WEATHER_BLOCKS = {
    "False_False": (81, 119, 22),
    "False_True": (83, 122, 22),
    "True_False": (95, 141, 24),
    "True_True": (97, 144, 24),
}
# Meridiana 0.2.5 removes PVGIS-only claims and simplifies two model-limit statements.
MODEL_LIMITS = {
    "en": (
        'Spectral correction is not modelled.',
        "Degradation over the years and P50/P90: the production is the first year's (LID included); the yearly "
        'degradation acts in the economics only. The model does not calculate the probability of exceedance.',
        'Spectral correction: none (PVGIS counts about +1% for crystalline silicon in the Po valley).',
        "Degradation over the years and P50/P90: the production is the first year's (LID included); the yearly "
        'degradation acts in the economics only; no probability of exceedance (PVGIS gives the year-to-year '
        'spread of the irradiation).',
        'Weather: the PVGIS typical year only; no Meteonorm, no measured years, no weather file of PVsyst.',
    ),
    "it": (
        'Il modello non applica la correzione spettrale.',
        'La producibilità riguarda il primo anno e include il LID. Il degrado annuo incide solo sul bilancio '
        'economico. Il modello non calcola la probabilità di superamento P50/P90.',
        'Correzione spettrale: nessuna (PVGIS conta circa +1% per il silicio cristallino in pianura padana).',
        'Degrado negli anni e P50/P90: la produzione è quella del primo anno (LID compreso); il degrado annuo '
        "agisce solo nell'economia; nessuna probabilità di superamento (PVGIS dà la dispersione "
        "dell'irraggiamento da un anno all'altro).",
        "Meteo: solo l'anno tipo PVGIS; niente Meteonorm, niente anni misurati, niente file meteo di PVsyst.",
    ),
}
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


def restore_model_limits(limits, lang):
    """Check the new wording before restoring the historical weather assumptions in a test copy."""
    spectral, degradation, old_spectral, old_degradation, old_weather_only = MODEL_LIMITS[lang]
    if limits[1:3] == [spectral, degradation] and old_weather_only not in limits:
        limits[1:3] = [old_spectral, old_degradation]
        limits.insert(8, old_weather_only)
        return True
    return False


def normalize_weather(case, item, frozen, lang):
    """Check only the fixture's provenance and the sun step's revised explanation."""
    problems = []
    _, synthetic, kind, explanation = WEATHER_TEXT[lang]
    old = frozen["sim"]
    source = old["parts"]["meteo"]["source"]
    historic_text = frozen["meteo_text"]
    weather_text = f"{synthetic}. {historic_text.split('. ', 1)[1]}"
    complete = ("report", "complete", "document", "body")
    compact = ("report", "compact", "document", "body")
    steps = ("result", "sim", "record", "steps")
    sun, register, parameters = WEATHER_BLOCKS[case]

    def restore(path, expected, historical):
        pointer = f"/{case}/" + "/".join(map(str, path))
        try:
            parent = item
            for key in path[:-1]:
                parent = parent[key]
            value = parent[path[-1]]
        except (IndexError, KeyError, TypeError):
            problems.append(f"{pointer}: missing weather field")
            return
        if value == expected:
            parent[path[-1]] = historical
        else:
            problems.append(f"{pointer}: expected {expected!r}, got {value!r}")

    restore(("result", "meteo_text"), weather_text, historic_text)
    restore(("result", "meteo_brief", 0), synthetic, frozen["meteo_brief"][0])
    restore((*steps, 1, "inputs", 3, "value"), synthetic, source["label"])
    restore((*complete, sun + 1, "inputs", 3, "value"), synthetic, source["label"])
    for path in ((*steps, 0), (*complete, sun)):
        restore((*path, "explanation"), explanation, old["record"]["steps"][0]["explanation"])
    for path in ((*complete, 11, "rows", 3, 1), (*complete, register, "rows", 3, 2),
                 (*compact, parameters, "rows", 3, 1)):
        restore(path, weather_text, historic_text)

    record_source = {"kind": "data", "label": synthetic, "ref": ""}
    report_source = [{"b": kind}, f": {synthetic}"]
    historic_runs = [{"b": kind}, f": {source['label']}", {"m": f" ({source['ref']})"}]
    restore(("result", "sim", "parts", "meteo", "source"), record_source, source)
    for step, index in ((0, 0), (0, 1), (0, 2), (0, 3), (1, 3)):
        restore((*steps, step, "inputs", index, "source"), record_source, source)
        restore((*complete, sun + step, "inputs", index, "source"), report_source, historic_runs)
    return problems


def normalize_pipeline(case, item, prior, lang, balance, frozen):
    problems = normalize_weather(case, item, frozen, lang)
    result = item["result"]
    if result.get("weather_key") == WEATHER:
        del result["weather_key"]
    else:
        problems.append(f"/{case}/result/weather_key: expected {WEATHER!r}, got {result.get('weather_key')!r}")

    modules, load, finance, window, inputs, unavailable = REPORT_TEXT[lang]
    assumptions = [{"k": "p", "t": text, "style": ""}
                   for text in ([{"mark": "warn"}, " ", {"b": modules}], load, finance)]
    weather, synthetic, _, _ = WEATHER_TEXT[lang]
    assumptions.insert(0, {"k": "p", "t": f"{weather}: {synthetic}", "style": "source"})
    for template in ("compact", "complete"):
        body = item["report"][template]["document"]["body"]
        path = f"/{case}/report/{template}/document/body"
        # The original introductory paragraph and chart grid frame the new notes in both templates.
        if body[3:7] == assumptions:
            del body[3:7]
        else:
            problems.append(f"{path}/3: expected the weather note and three ordered report assumptions")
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
    # The limits list is followed by the three blocks for defaults, before the annex.
    limit_index = annex - 4
    limits = body[limit_index].get("items", []) if limit_index >= 0 else []
    if not restore_model_limits(limits, lang):
        problems.append(f"{path}/{limit_index}: expected revised limitations of the energy model")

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
