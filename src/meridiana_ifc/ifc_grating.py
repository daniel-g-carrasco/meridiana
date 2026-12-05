"""Recognise gratings from IFC metadata (R608).

An element of CLASSES (a floor of bars is modelled as a slab, a plate, a covering, a part or a
proxy; never a beam or a column named after the grating it carries) whose name, description, object type, type name
or predefined type holds one of WORDS at the start of a word, or one of JOINED anywhere (German joins its words:
«Stahlgitterrost»), in any case. No geometric rule tells a grating from a thin roof slab without its name (studio
r35-ifc, m04). IFC's enumerations of the slabs, plates and coverings have no value for a grating [I]: a modeller
writes USERDEFINED and says it in the object type, which is read; a predefined type that says it is read too.
Without Qt."""

from __future__ import annotations

import re

CLASSES = ("IFCSLAB", "IFCSLABSTANDARDCASE", "IFCSLABELEMENTEDCASE", "IFCPLATE", "IFCPLATESTANDARDCASE",
           "IFCCOVERING", "IFCBUILDINGELEMENTPART", "IFCBUILDINGELEMENTPROXY")
# the words of the models met and of the languages of the program's users: English, Italian (with the trade name
# «tramex»), French, Spanish, Portuguese
WORDS = ("grating", "grigliat", "tramex", "trámex", "caillebotis", "rejilla", "grelha")
JOINED = ("gitterrost",)
_PATTERN = re.compile("(?<![a-zà-ÿ])(" + "|".join(map(re.escape, WORDS)) + ")|" + "|".join(map(re.escape, JOINED)))


def is_grating(cls: str, predefined: str | None = None, names=()) -> bool:
    """Whether an element is a grating: `cls` its class (any case), `predefined` its PredefinedType (as «FLOOR» or
    «.FLOOR.»), `names` its name, description, object type and type name (None and "" ignored)."""
    if str(cls or "").upper() not in CLASSES:
        return False
    text = " ".join(str(v) for v in (*names, str(predefined or "").strip(".")) if v).lower()
    return bool(_PATTERN.search(text))


def of_entity(e, types: dict | None = None) -> bool:
    """`is_grating` of an IfcOpenShell entity; `types` (from `typed`) gives the name of its type without asking the
    file for it."""
    if e.is_a().upper() not in CLASSES:
        return False
    names = [getattr(e, "Name", None), getattr(e, "Description", None), getattr(e, "ObjectType", None)]
    names.append((types or {}).get(e.id()))
    return is_grating(e.is_a(), getattr(e, "PredefinedType", None), names)


def typed(f) -> dict:
    """{element id: the name of its type} of the file `f`, from its IfcRelDefinesByType: one pass over the relations,
    not one question for each element."""
    out: dict = {}
    for rel in f.by_type("IfcRelDefinesByType"):
        kind = getattr(rel, "RelatingType", None)
        name = getattr(kind, "Name", None) if kind is not None else None
        if not name:
            continue
        for e in rel.RelatedObjects or ():
            out[e.id()] = str(name)
    return out


def of_file(f) -> set:
    """The ids of the gratings of the file `f` (an IfcOpenShell file)."""
    types = typed(f)
    out = set()
    for cls in ("IfcSlab", "IfcPlate", "IfcCovering", "IfcBuildingElementPart", "IfcBuildingElementProxy"):
        try:
            elements = f.by_type(cls)
        except RuntimeError:                # a class the file's schema does not have (IfcBuildingElementPart in 2x3)
            continue
        out.update(e.id() for e in elements if of_entity(e, types))
    return out
