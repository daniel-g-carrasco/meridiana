"""The key of the energy year: everything the year is computed from, as one string, and its short mark (R437).

The one place it is made (revision r30, finding 3). The session, the window's bridges, the computation's process
that keeps the year (data/year_store) and the charts all ask here: equal keys, the same year; a change that leaves it
alone (a name, a rule) computes nothing again (study 18, A 9.2). tests/nucleo/test_chiave_anno.py fails when the key
is built anywhere else.

The bricks that are not only the year's stay with the model: the key of a sub-field's layout (Project.layout_key)
and what casts the shadows (Project.shadow_casters), which the layout's key and the checks use too."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

from meridiana.core.model import model
from meridiana.core.rules import registry
from meridiana.data import year_store


def layout_keys(project: model.Project) -> dict:
    """The key each filled sub-field's layout has (or will have, once laid out): id -> Project.layout_key."""
    return {sf.id: project.layout_key(sf) for sf in project.subfields if sf.filled}


def _wiring(project: model.Project, *, only_empty: bool = False) -> dict:
    """Electrical targets of laid or assigned areas; old caches also kept the complementary empty outlines."""
    wired = {}
    for sf in project.subfields:
        targets = [sf.params.get(k) for k in model.ELECTRICAL]
        empty = not sf.filled and not any(targets)
        if empty == only_empty:
            wired[sf.id] = targets
    return wired


def inputs(project: model.Project, layouts: dict) -> dict:
    """What the year is computed from, by part: the layouts (by their keys, `layouts`), the energy, consumption and
    economics settings, the modules, the site, the regulatory profile; the inverter and the input of each sub-field
    (not in the layout's key: model.ELECTRICAL); what shades the modules."""
    p = project
    data = {"layouts": sorted(layouts.items()), "energy": p.energy, "regulatory": registry.identity(p),
            "consumption": p.consumption, "economics": p.economics, "modules": p.modules,
            "site": dataclasses.asdict(p.site), "wired": _wiring(p),
            # what shades the modules in the year (energy/system.obstacles_of): every building and obstacle with
            # its height; the layout's key holds them only for a sub-field kept out of the shadows, so a chimney
            # made taller left the year computed as good (found 31/10/2026)
            "shade": p.shadow_casters()}
    if layouts:
        data["shade"]["finite_panels"] = 1
    if measured := p.consumption.get("measured"):
        from meridiana.core.energy.consumption import measured_fold_version
        if fold_version := measured_fold_version(measured, data["regulatory"][2]):
            # Only the cache key changes; old results could have used the second reading twice.
            data["consumption"] = {**p.consumption, "_measured_folds": fold_version}
    # R303: the walls of a roof drawn by hand stop at its lowest corner; only then, the keys of before stay
    walls = {b.id: top for b in p.buildings if (top := b.wall_top()) != b.height}
    if walls:
        data["shade"]["walls"] = walls
    from meridiana.app.exchange import ifc_shade
    true = ifc_shade.key(p)
    if true:                            # r22-ifc: the IFC model's shapes cast shadows; only then, as above
        data["shade"]["ifc"] = true
    shading = [x.as_dict() for x in p.props if x.casts_shadow()]
    if shading:                         # R269: a tree placed shades the year; only then, the keys of before stay
        data["props"] = shading
    return data


def key(project: model.Project, layouts: dict, weather: tuple[str, str] | None = None) -> str:
    """The year's key on the layouts of `layouts` (id -> layout key): those in hand, or layout_keys(project)."""
    return _dump(inputs(project, layouts), weather)


def _dump(data, weather):
    if weather is not None:
        data["weather"] = weather
    return json.dumps(data, sort_keys=True, default=str)


def expected(project: model.Project, weather: tuple[str, str] | None = None) -> str:
    """The year's key for the project as it is now, the layouts on their way included (layout_keys)."""
    return key(project, layout_keys(project), weather)


def with_weather(key: str, weather: tuple[str, str] | None) -> str:
    """Qualify the year's structural snapshot by the climate actually read by its worker."""
    if not key or weather is None:
        return key
    return _dump(json.loads(key), weather)


def fingerprint(text: str) -> str:
    """The short mark of a key: the name of the year kept (data/year_store) and of a report's numbers."""
    return year_store.fingerprint_of(text)


def compatible_keys(project: model.Project, current: str):
    """The same physical inputs, as recorded now and in older years and exported reports."""
    yield current
    outlines = _wiring(project, only_empty=True)
    if outlines:
        data = json.loads(current)
        data["wired"] = {**outlines, **data["wired"]}
        yield _dump(data, None)


def stored_key(project: model.Project, current: str, cache: Path) -> str | None:
    """Find the exact key that the year's reader must check against the file."""
    return next((k for k in compatible_keys(project, current) if year_store.path_of(cache, fingerprint(k)).is_file()), None)


def parts(project: model.Project, layouts: dict) -> dict:
    """The inputs of the year, each with its mark, to say what changed (the energy one by one)."""
    data = inputs(project, layouts)
    # Laying a field changes the layout. Only an actual electrical target accounts for a wiring change.
    data["wired"] = {sid: targets for sid, targets in data["wired"].items() if any(targets)}
    energy = data.pop("energy") or {}
    out = {f"energy.{k}": v for k, v in energy.items()}
    out.update(data)
    return {name: fingerprint(json.dumps(value, sort_keys=True, default=str)) for name, value in out.items()}
