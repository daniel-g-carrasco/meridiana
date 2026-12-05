"""Compatibility imports for triangulating IFC faces."""

from meridiana_ifc import polyfill as _engine

__getattr__ = _engine.__getattribute__
