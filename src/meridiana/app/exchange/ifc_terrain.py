"""Compatibility imports for IFC terrain recognition."""

from meridiana_ifc import ifc_terrain as _engine

__getattr__ = _engine.__getattribute__
