"""Compatibility imports for clipping IFC solids."""

from meridiana_ifc import solidcut as _engine

__getattr__ = _engine.__getattribute__
