"""Indexed IFC meshes with Meridiana's rendering policy for gratings."""

from meridiana_ifc import ifc_mesh as _engine
from . import ifc_grating

__getattr__ = _engine.__getattribute__


def build(scan, progress=None, cancelled=None, only: set | None = None) -> dict:
    return _engine.build(scan, progress, cancelled, only, grating_colour=ifc_grating.shown)
