"""Tool declarations for hosts of IfcScene. No dependency on an MCP implementation."""


def _range(low, high):
    return {"type": "number", "minimum": low, "maximum": high}


UNIT = _range(0, 1)
ANGLE = _range(-360, 360)
COMMANDS = {
    "fit_scene": ("Fit the loaded IFC models.", {}),
    "set_projection": ("Set parallel or perspective projection.", {"orthographic": {"type": "boolean"}}),
    "orient_view": ("Orient the camera in degrees.", {"bearing": ANGLE, "elevation": _range(-90, 90)}),
    "set_section": ("Enable or disable the section box.", {"active": {"type": "boolean"}}),
    "reset_section": ("Reset the section to the scene bounds.", {}),
    "rotate_section": ("Rotate the active box about a local IFC axis.",
                       {"axis": {"enum": ["X", "Y", "Z"]}, "degrees": ANGLE}),
    "align_section": ("Place the active box on a visible face at normalized viewport coordinates from top left.",
                      {"x": UNIT, "y": UNIT}),
}
