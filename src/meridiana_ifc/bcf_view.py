"""BCF 2.1 VisualizationInfo adapter for the shared saved viewport.

BCF uses IFC metres. For legacy cameras follow buildingSMART's 3.0 guidance:
vertical extent, vertical FOV, plane normals pointing into the discarded space.
"""
from __future__ import annotations

import copy
import math
import re
from dataclasses import dataclass, field
from uuid import uuid4
from xml.etree import ElementTree as ET

import numpy as np
from scipy.spatial.transform import Rotation

from . import views

_TO_IFC = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])
_IFC_ID = re.compile(r"[A-Za-z0-9_$]{22}")


def _index(scene):
    result = {}
    for layer in scene.layers:
        for step, obj in layer.model.catalogue["objects"].items():
            guid = obj.get("guid") or ""
            if _IFC_ID.fullmatch(guid):
                result[guid] = None if guid in result else (layer, int(step))
    return result


@dataclass
class Viewpoint:
    guid: str = field(default_factory=lambda: str(uuid4()))
    snapshot: bytes = b""
    viewport: dict = field(default_factory=dict)
    selected: list[str] = field(default_factory=list)
    visible: bool = True
    exceptions: list[str] = field(default_factory=list)
    warnings: set[str] = field(default_factory=set)
    # Keep unsupported planes for forwarding, never approximate a cut on screen.
    extra_planes: list = field(default_factory=list)

    def bind(self, scene, current):
        """BCF has no revision fingerprint. Bind only unique GlobalIds in the open set."""
        index = _index(scene)
        warnings = set(self.warnings)
        if any(not index.get(g) for g in self.selected + self.exceptions):
            warnings.add("unmatched")
        selection = next((index[g] for g in self.selected if index.get(g)), (None, None))
        exceptions = set(self.exceptions)
        visibility = []
        for layer in scene.layers:
            hidden = set()
            for step, obj in layer.model.catalogue["objects"].items():
                guid = obj.get("guid")
                if self.visible == (guid in exceptions and bool(index.get(guid))):
                    hidden.add(int(step))
            visibility.append((layer, hidden))
        state = copy.deepcopy(self.viewport)
        if "camera" not in state:
            state["camera"] = copy.deepcopy(current["camera"])
            state["origin"] = scene.origin.tolist()
        if "section" not in state:
            section = copy.deepcopy(current["section"])
            section["active"] = False
            section["frame"]["origin"] = (
                section["frame"]["origin"] + _TO_IFC.T @ (scene.origin - state["origin"])
            ).tolist()
            state["section"] = section
        return views.Restore(views.viewport(state, scene.origin), visibility, selection, []), warnings


def capture(scene, saved, snapshot):
    """Use the same checked view as a .ifcview, but never transmit its file records."""
    state = views.decode(saved, scene)
    view = Viewpoint(snapshot=snapshot, viewport=dict(origin=scene.origin.tolist(), **state.viewport))
    index = _index(scene)

    def collect(layer, step, dest):
        guid = layer.model.catalogue["objects"][str(step)].get("guid")
        if index.get(guid):
            dest.append(guid)
        else:
            view.warnings.add("unmatched")

    if state.selection[0] is not None:
        collect(*state.selection, view.selected)
    for layer, hidden in state.visibility:
        for step in sorted(hidden):
            collect(layer, step, view.exceptions)
    camera = view.viewport["camera"]
    if not camera["ortho"] and not 45 <= camera["fov"] <= 60:
        raise ValueError("Field of view outside BCF 2.1 range")
    if state.measurements:
        view.warnings.add("measures")
    return view


def _vector(node, tag):
    v = np.array([float(node.findtext(f"{tag}/{axis}", "nan")) for axis in "XYZ"])
    if not np.all(np.abs(v) <= 1e12):
        raise ValueError("Invalid coordinates")
    return _TO_IFC.T @ v


def _unit(v):
    size = np.linalg.norm(v)
    if size < 1e-10:
        raise ValueError("Degenerate direction")
    return v / size


def _camera(node):
    position = _vector(node, "CameraViewPoint")
    forward = _unit(_vector(node, "CameraDirection"))
    right = _unit(np.cross(forward, _vector(node, "CameraUpVector")))
    matrix = np.column_stack((right, np.cross(right, forward), -forward))
    rotation = Rotation.from_matrix(matrix).as_quat(scalar_first=True).tolist()
    ortho = node.tag == "OrthogonalCamera"
    if ortho:
        height = float(node.findtext("ViewToWorldScale", "nan"))
        if not 0 < height <= 1e12:
            raise ValueError("Invalid orthogonal scale")
        distance = max(1., height)
        fov = math.degrees(2 * math.atan(height / (2 * distance)))
    else:
        fov = float(node.findtext("FieldOfView", "nan"))
        if not 45 <= fov <= 60:
            raise ValueError("Invalid BCF 2.1 field of view")
        distance = 1.
    return dict(position=position.tolist(), target=(position + distance * forward).tolist(),
                rotation=rotation, fov=fov, ortho=ortho)


def _section(planes):
    if len(planes) != 6:
        return None
    # Pair opposite normals, even if the authoring tool shuffled all six faces.
    axes, low, high = [], [], []
    for location, normal in planes:
        if any(np.dot(normal, axis) > 1 - 1e-10 for axis in axes):
            continue
        if any(abs(np.dot(normal, axis)) > 1e-7 for axis in axes):
            return None
        opposite = [p for p, n in planes if np.linalg.norm(normal + n) < 1e-7]
        if len(opposite) != 1:
            return None
        axes.append(-normal)
        low.append(float(-normal @ location))
        high.append(float(-normal @ opposite[0]))
    if len(axes) != 3 or any(a >= b for a, b in zip(low, high, strict=False)):
        return None
    if np.linalg.det(axes) < 0:
        for values in (axes, low, high):
            values[0], values[1] = values[1], values[0]
    centre = (np.array(low) + high) / 2
    frame = dict(axes=np.array(axes).tolist(), origin=(centre @ axes).tolist())
    return dict(frame=frame, active=True, oriented=True, limits=(low - centre).tolist() + (high - centre).tolist())


def parse(view, root):
    if (root.tag != "VisualizationInfo" or len(root.findall("Components")) > 1
            or len(root.findall("ClippingPlanes")) > 1 or len(root.findall("Components/Visibility")) > 1):
        raise ValueError("Invalid viewpoint")
    if root.get("Guid", "").lower() != view.guid:
        # Legacy files (including MaximumInformation) can disagree with the markup.
        view.warnings.add("reference")
    cameras = [n for n in root if n.tag in ("PerspectiveCamera", "OrthogonalCamera")]
    if len(cameras) > 1:
        raise ValueError("Multiple cameras")
    if cameras:
        view.viewport = dict(origin=[0., 0., 0.], camera=_camera(cameras[0]))
    planes = [(_vector(n, "Location"), _unit(_vector(n, "Direction")))
              for n in root.findall("ClippingPlanes/ClippingPlane")]
    if planes:
        section = _section(planes)
        if section and cameras:
            view.viewport["section"] = section
        else:
            view.warnings.add("section")
            view.extra_planes = planes
    if any(root.find(k) is not None for k in ("Bitmap", "Lines", "Components/Coloring", "Components/ViewSetupHints")):
        view.warnings.add("extras")
    visibility = root.find("Components/Visibility")
    if visibility is not None:
        flag = visibility.get("DefaultVisibility", "true")
        if flag not in ("true", "false", "0", "1"):
            raise ValueError("Invalid visibility")
        view.visible = flag in ("true", "1")
    for path, dest in (("Selection", view.selected), ("Visibility/Exceptions", view.exceptions)):
        for node in root.findall(f"Components/{path}/Component"):
            guid = node.get("IfcGuid")
            if not guid and node.findtext("AuthoringToolId"):
                view.warnings.add("unmatched")
            elif not _IFC_ID.fullmatch(guid or ""):
                raise ValueError("Invalid IFC GlobalId")
            else:
                dest.append(guid)
    if len(view.selected) > 1:
        view.warnings.add("multiple")


def _put(node, tag, vector):
    child = ET.SubElement(node, tag)
    for axis, value in zip("XYZ", _TO_IFC @ vector, strict=False):
        ET.SubElement(child, axis).text = str(float(value))


def _planes(box, offset):
    frame = box["frame"]
    for i, limit in enumerate(box["limits"]):
        axis = np.array(frame["axes"][i % 3])
        yield offset + frame["origin"] + limit * axis, axis if i >= 3 else -axis


def serialize(view):
    root = ET.Element("VisualizationInfo", Guid=view.guid)
    components = ET.SubElement(root, "Components")
    if view.selected:
        selected = ET.SubElement(components, "Selection")
        for guid in view.selected:
            ET.SubElement(selected, "Component", IfcGuid=guid)
    visibility = ET.SubElement(components, "Visibility", DefaultVisibility=str(view.visible).lower())
    if view.exceptions:
        exceptions = ET.SubElement(visibility, "Exceptions")
        for guid in view.exceptions:
            ET.SubElement(exceptions, "Component", IfcGuid=guid)
    planes = view.extra_planes
    if view.viewport:
        offset = _TO_IFC.T @ view.viewport["origin"]
        camera = view.viewport["camera"]
        node = ET.SubElement(root, "OrthogonalCamera" if camera["ortho"] else "PerspectiveCamera")
        rotation = Rotation.from_quat(camera["rotation"], scalar_first=True).as_matrix()
        forward = -rotation[:, 2]
        _put(node, "CameraViewPoint", offset + camera["position"])
        _put(node, "CameraDirection", forward)
        _put(node, "CameraUpVector", rotation[:, 1])
        if camera["ortho"]:
            distance = forward @ (np.array(camera["target"]) - camera["position"])
            height = 2 * max(.5, distance) * math.tan(math.radians(camera["fov"]) / 2)
            ET.SubElement(node, "ViewToWorldScale").text = str(float(height))
        else:
            ET.SubElement(node, "FieldOfView").text = str(camera["fov"])
        box = view.viewport.get("section")
        if box and box["active"]:
            planes = _planes(box, offset)
    if planes:
        group = ET.SubElement(root, "ClippingPlanes")
        for point, normal in planes:
            plane = ET.SubElement(group, "ClippingPlane")
            _put(plane, "Location", point)
            _put(plane, "Direction", normal)
    return root
