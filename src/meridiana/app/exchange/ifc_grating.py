"""Make IFC gratings opaque so their full shadow is drawn in Meridiana's 3D view (R608)."""

from meridiana_ifc import ifc_grating as _engine

__getattr__ = _engine.__getattribute__

COLOUR = (0.62, 0.65, 0.69)


def shown(colour) -> tuple:
    """The file's colour, or a metal grey, with full opacity for Qt Quick 3D shadows."""
    rgb = tuple(colour[:3]) if colour is not None else COLOUR
    return rgb + (1.0,)
