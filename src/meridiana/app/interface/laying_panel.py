"""What the Properties panel does to the laying of a sub-field (PIANO_POSA_R00, Daniel's decisions of 28/11/2026), in
one place for gui/backend/properties.py, without Qt (the layers' rule, R3): the changes that take modules out and say how many (D3), the question of another
mounting (D2, D5), the rows by hand seated again for what stands on their places (P2), the slopes of the defaults."""
from meridiana.core.layout import manual
from meridiana.core.model import model
from meridiana.i18n import _, ngettext

SLOPES = {"slope_limit": model.SLOPE_LIMIT, "flat_slope": model.FLAT_SLOPE}     # D5 and the flat roof


def edit_counting(session, notice, label, change) -> None:
    """One undoable change whose function gives how many modules it took out (manual.retune, change_module): the
    number said in the status bar by `notice` (D3: «si toglie ciò che non entra e lo si dice»)."""
    gone = []
    session.edit(label, lambda p: gone.append(change(p)))
    n = sum(g for g in gone if isinstance(g, int))
    if n:
        notice(ngettext("{n} module taken out: it no longer fitted in the room of the sub-field",
                        "{n} modules taken out: they no longer fitted in the room of the sub-field", n).format(n=n))


def mounting_question(project, sf, value, result) -> str:
    """Another mounting chosen for `sf`: refused with the reason where it cannot stand (D5, ValueError); for one by
    hand, the question to ask first with the count (D2: the outline kept, laid again inside it); "" otherwise."""
    why = model.mounting_refused(value, manual.slope_of(project, sf), model.slope_limit(project))
    if why:
        raise ValueError(why)
    if not (sf.manual and sf.rows):
        return ""
    _change, before, after = manual.conversion(project, sf.id, value, result)
    from meridiana.app.interface.fields import mounting_names
    return _("Laid again inside its outline as {mounting}: from {before} to {after} modules, one undo. The strings "
             "stay on the modules that stand where one stood; those of the others say so.").format(
                 mounting=mounting_names().get(value, value).lower(), before=before, after=after)


def retunes(sf, key: str) -> bool:
    """Whether a change of `key` seats the rows by hand of `sf` again (manual.retune, P2)."""
    return key.startswith("params.") and key.split(".")[1] in manual.RETUNE_KEYS and sf.manual and bool(sf.rows)


def retune(project, sf, key: str, value, result):
    """The change of `key` on the rows by hand of `sf`: what stands on the places changes, the rows are seated again
    for it and what no longer fits is taken out and counted (manual.retune, D3)."""
    return manual.retune(project, sf.id, values={key.split(".")[1]: value}, result=result)


def slope_default(defaults: dict, key: str, value) -> None:
    """The slope limit or the flat roof's slope of the defaults: one value each, not written at the program's."""
    if abs(float(value) - SLOPES[key]) < 1e-9:
        defaults.pop(key, None)
    else:
        defaults[key] = float(value)


def slope_label(key: str) -> str:
    """The name of a slope of the defaults in the label of its change, "" for another key."""
    return {"slope_limit": _("slope limit"), "flat_slope": _("flat roof")}.get(key, "")
