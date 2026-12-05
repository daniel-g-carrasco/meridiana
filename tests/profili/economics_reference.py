"""Oracles for the worked economic examples added by eaff19e4."""

from datetime import datetime, timedelta, timezone
from math import isclose, sqrt


BALANCE = (r"E_{auto,h} = \min(P_h, C_h) + D_h,\quad "
           r"E_{imm,h} = P_h - \min(P_h, C_h) - B_h - E_{tagliata,h},\quad E_{rete,h} = C_h - E_{auto,h}")
COMMUNITY = (r"E_{cond} = E_{imm}\,q,\quad "
             r"TIP = \left(\min(T_0 + \max(0, 180 - P_z), T_{max}) + \Delta_{zona}\right)(1-f),\quad "
             r"I_1 = E_{cond}\,(TIP/1000 + CU_{Af,a})")
TEXT = {
    "en": (
        "B and D are the energy into and out of storage. The yearly totals sum the hourly results.",
        "The model estimates shared energy from the selected share of annual exports.",
        "With the totals of the typical year.",
        "given by the designer",
        "January February March April May June July August September October November December",
        "Example: {day} {month}, {time} standard time (UTC+1); the calculation is repeated for each of the {hours} hours of the typical year.",
    ),
    "it": (
        "B e D sono le energie in carica e in scarica dall'accumulo. I totali annui sommano i risultati orari.",
        "Il modello stima l'energia condivisa dalla quota di immissione annua impostata.",
        "Con i totali dell'anno tipo.",
        "dato del progettista",
        "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre",
        "Esempio: {day} {month}, ore {time} ora solare (UTC+1); il calcolo vero è ripetuto per ciascuna delle {hours} ore dell'anno tipo.",
    ),
}
BALANCE_TEXT, COMMUNITY_TEXT, ANNUAL_TEXT, INPUT_LABEL, MONTHS, EXAMPLE_TEXT = range(6)
HOUR = (
    ("self", r"E_{auto,h} = \min({p}, {c}) + {d}", "min(p, c) + d"),
    ("export", r"E_{imm,h} = {p} - \min({p}, {c}) - {b} - {t}", "p - min(p, c) - b - t"),
    ("import", r"E_{rete,h} = {c} - {a}", "c - a"),
)


def digits(value, places, lang):
    text = format(value, f",.{places}f")
    return text.translate(str.maketrans(",.", ".,")) if lang == "it" else text


def hour_example(iso, hour, lang):
    # Both banks use the solar time of Rome, even when the stored stamp is in daylight saving time.
    local = datetime.fromisoformat(iso[hour]).astimezone(timezone(timedelta(hours=1)))
    return TEXT[lang][EXAMPLE_TEXT].format(day=local.day, month=TEXT[lang][MONTHS].split()[local.month - 1],
                                time=local.strftime("%H:%M"), hours=digits(len(iso), 0, lang))


def worked_example(rows, example, lang, hour=None):
    def display(value, decimals, unit):
        suffix = r"\,\%" if unit == "%" else r"\,\mathrm{" + unit + "}"
        return digits(round(float(value), decimals) or 0, decimals, lang).replace(",", "{,}"), suffix

    worked, proof = [], []
    for name, tex, expr, raw, places, unit, inputs in rows:
        operands, env = {}, {}
        for key, (value, decimals, units) in inputs.items():
            shown, suffix = display(value, decimals, units)
            operand = shown + suffix
            operands[key] = f"({operand})" if value < 0 and round(value, decimals) != 0 else operand
            env[key] = (round(float(value), decimals) or 0.0) / (100 if units == "%" else 1)
        shown, suffix = display(raw, places, unit)
        # LaTeX uses braces for grouping as well as the operand placeholders.
        body = tex
        for key, operand in operands.items():
            body = body.replace("{" + key + "}", operand)
        proof.append(dict(line=len(worked), shown=round(float(raw), places) or 0.0, decimals=places,
                          percent=False, expr=expr, env=env, of=["economics", name], hour=hour))
        worked.append(body + r" = \mathbf{" + shown + "}" + suffix)
    return dict(worked=worked, proof=proof, example=example)


def operating_examples(econ, vectors, lang, settings):
    frame = econ["hourly"]
    columns = {key: vectors[ref["array"]] for key, ref in zip(frame["columns"], frame["data"], strict=True)
               if key != "band"}
    iso = frame["index"]["local_iso"]
    hour = int(columns["production"].argmax())
    row = {key: float(v[hour]) for key, v in columns.items()}
    p, c = row["production"], row["consumption"]
    self_used = min(p, c) + row["given"]
    expected = (self_used, p - min(p, c) - row["stored"] - row["curtailed"], c - self_used)
    terms = (dict(p=p, c=c, d=row["given"]), dict(p=p, c=c, b=row["stored"], t=row["curtailed"]),
             dict(c=c, a=self_used))
    rows = [(key, tex, expr, value, 3, "kWh", {k: (v, 3, "kWh") for k, v in operands.items()})
            for (key, tex, expr), value, operands in zip(HOUR, expected, terms, strict=True)]
    examples = {"balance": worked_example(rows, hour_example(iso, hour, lang), lang, hour)}
    battery = settings.get("battery")
    if battery:
        hour = int((columns["stored"] + columns["given"]).argmax())
        previous = float(columns["soc"][hour - 1]) if hour else 0.0
        charge, given = float(columns["stored"][hour]), float(columns["given"][hour])
        efficiency = float(battery["round_trip_efficiency_pct"])
        eta = sqrt(efficiency / 100)
        row = ("soc", r"S_h = {s} + \sqrt{{eta}}\,{c} - \frac{{d}}{\sqrt{{eta}}}",
               "s + eta ** 0.5 * c - d / eta ** 0.5", previous + eta * charge - given / eta, 3, "kWh",
               dict(s=(previous, 3, "kWh"), eta=(efficiency, 3, "%"), c=(charge, 3, "kWh"), d=(given, 3, "kWh")))
        examples["battery"] = worked_example([row], hour_example(iso, hour, lang), lang, hour)
    if settings.get("community"):
        # The calendar fixture has an explicit zone, a 20 kWp system and a 20% capital grant.
        exports = econ["kpi"]["export"]
        share, pz, trase = (settings[k] for k in ("shared_pct", "pz", "trase"))
        zone = {"north": 10, "centre": 4, "other": 0}[settings["zone"]]
        reduction = settings["grant_pct"] / 80
        shared = exports * share / 100
        tip = (min(80 + max(0, 180 - pz), 120) + zone) * (1 - reduction)
        incentive = shared * (tip / 1000 + trase)
        assert isclose(incentive, econ["kpi"]["incentive_1"], abs_tol=1e-9, rel_tol=0)
        rows = [
            ("shared", r"E_{cond} = {e} \cdot {q}", "e * q", shared, 0, "kWh",
             dict(e=(exports, 2, "kWh"), q=(share, 2, "%"))),
            ("tip", r"TIP = \left(\min({base} + \max(0, {ref} - {pz}), {cap}) + {zone}\right)(1 - {f})",
             "(min(base + max(0, ref - pz), cap) + zone) * (1 - f)", tip, 1, "€/MWh",
             dict(base=(80, 0, "€/MWh"), ref=(180, 0, "€/MWh"), pz=(pz, 2, "€/MWh"), cap=(120, 0, "€/MWh"),
                  zone=(zone, 0, "€/MWh"), f=(100 * reduction, 2, "%"))),
            ("incentive_1", r"I_1 = {e} \cdot ({tip} + {trase})", "e * (tip + trase)", incentive, 2, "€",
             dict(e=(shared, 2, "kWh"), tip=(tip / 1000, 5, "€/kWh"), trase=(trase, 4, "€/kWh"))),
        ]
        examples["community"] = worked_example(rows, TEXT[lang][ANNUAL_TEXT], lang)
    return examples


def later_economic_fields(econ, prior, vectors, lang, settings):
    """Yield precise checked replacements while leaving annual amounts and units to frozen parity."""
    old = {s["key"]: s for s in prior["record"]["steps"]}
    for key, fields in operating_examples(econ, vectors, lang, settings).items():
        if key == "balance":
            fields.update(formula=BALANCE, explanation=old[key]["explanation"] + " " + TEXT[lang][BALANCE_TEXT])
        if key == "community":
            fields.update(formula=COMMUNITY, explanation=old[key]["explanation"] + " " + TEXT[lang][COMMUNITY_TEXT])
        yield key, fields, old[key]
