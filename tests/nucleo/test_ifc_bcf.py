"""BCF exchange in a shifted federation, plus negative archive cases."""
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from types import SimpleNamespace
from xml.etree import ElementTree as ET

import _setup  # noqa: F401
import numpy as np
from PIL import Image, PngImagePlugin

from meridiana_ifc import bcf, views
from meridiana_ifc.viewer_mesh import Model, Scene


def federation():
    scene = Scene()
    for i, name in enumerate(("wall", "slab")):
        data = dict(file=f"{name}.ifc", source=name, revision=name, objects={"16": {"guid": str(i) * 22}})
        scene.add(Model(name, data, [], np.array([800000 + i, 50, 90]), np.zeros(3), np.ones(3)))
    scene.layers[1].hidden.add(16)
    return scene


def sample(ortho=False):
    scene = federation()
    viewport = dict(camera=dict(position=[0, 0, 5], target=[0, 0, 0], rotation=[1, 0, 0, 0],
                                fov=60, ortho=ortho),
                    section=dict(active=True, oriented=True, limits=[-1, -2, -3, 1, 2, 3],
                                 frame=dict(origin=[1, 1, 1], axes=[[0, 1, 0], [-1, 0, 0], [0, 0, 1]])))
    saved = views.encode(scene, viewport, scene.layers[0].model.inspect(16)[0], SimpleNamespace(measures=[]))
    image = io.BytesIO()
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("Source", "file:///private/room.ifc")
    Image.new("RGB", (10, 10), "red").save(image, "PNG", pnginfo=metadata)
    topic = bcf.create("Check wall", "Inspector", scene, saved, image.getvalue())
    topic.reply("Move 10 mm", "Reviewer", topic.viewpoints[0].guid)
    return topic


class Exchange(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "issues.bcfzip"
        self.topic = sample()
        with zipfile.ZipFile(io.BytesIO(bcf.pack([self.topic]))) as z:
            self.files = {name: z.read(name) for name in z.namelist()}
        self.view = self.topic.guid + "/viewpoint.bcfv"

    def read(self, **changes):
        with zipfile.ZipFile(self.path, "w") as archive:
            for name, data in (self.files | changes).items():
                archive.writestr(name, data)
        return bcf.load(self.path)[0]

    def test_roundtrip(self):
        for name, data in self.files.items():
            self.assertNotIn("private", name)
            self.assertNotIn(b"private", data)
            self.assertNotIn(b".ifc", data)
        topic = self.read()
        self.assertEqual(topic.comments, self.topic.comments)
        view = topic.viewpoints[0]
        self.assertEqual(view.selected, ["0" * 22])
        self.assertEqual(Image.open(io.BytesIO(view.snapshot)).getpixel((0, 0)), (255, 0, 0, 255))
        xml = ET.fromstring(self.files[self.view])
        self.assertEqual(float(xml.findtext(".//CameraViewPoint/X")), 800000)
        self.assertEqual(float(xml.findtext(".//CameraViewPoint/Y")), 45)
        self.assertEqual(float(xml.findtext(".//CameraDirection/Y")), 1)
        scene = federation()
        scene.origin[0] += 5
        state, warnings = view.bind(scene, {})
        self.assertFalse(warnings)
        self.assertEqual(state.selection, (scene.layers[0], 16))
        self.assertEqual(state.visibility[1][1], {16})
        self.assertEqual(state.viewport["camera"]["position"], [-5, 0, 5])
        self.assertEqual(state.viewport["section"]["frame"]["origin"], [-4, 1, 1])
        self.assertEqual(state.viewport["section"]["limits"], [-1, -2, -3, 1, 2, 3])
        self.assertEqual(len(xml.findall(".//ClippingPlane")), 6)

    def test_orthogonal_extent_and_uncertain_ids(self):
        self.path.write_bytes(bcf.pack([sample(True), sample()]))
        topics = bcf.load(self.path)
        self.assertEqual(len(topics), 2)
        view = topics[0].viewpoints[0]
        camera = view.viewport["camera"]
        self.assertTrue(camera["ortho"])
        scene = federation()
        scene.layers[1].model.catalogue["objects"]["16"]["guid"] = "0" * 22
        state, warnings = view.bind(scene, {})
        self.assertIn("unmatched", warnings)
        self.assertEqual(state.selection, (None, None))
        with zipfile.ZipFile(io.BytesIO(bcf.pack(topics))) as z:
            node = ET.fromstring(z.read(topics[0].guid + "/viewpoint.bcfv"))
            self.assertAlmostEqual(float(node.findtext(".//ViewToWorldScale")), 10 / np.sqrt(3))

    def test_open_cut_warns_and_forwards_original_plane(self):
        root = ET.fromstring(self.files[self.view])
        group = root.find("ClippingPlanes")
        del group[1:]
        topic = self.read(**{self.view: ET.tostring(root)})
        self.assertIn("section", topic.notices)
        self.assertNotIn("section", topic.viewpoints[0].viewport)
        with zipfile.ZipFile(io.BytesIO(bcf.pack([topic]))) as z:
            self.assertEqual(len(ET.fromstring(z.read(self.view)).findall(".//ClippingPlane")), 1)

    def test_rejects_bad_inputs(self):
        markup = self.topic.guid + "/markup.bcf"
        cases = [{"../file": b"x"}, {"C:/data": b"x"}, {"bcf.version": b'<Version VersionId="3.0"/>'},
                 {markup: b'<!DOCTYPE Markup><Markup/>'}, {markup: b"<bad>"},
                 {markup: self.files[markup].replace(b"snapshot.png", b"../secret.png")},
                 {self.view: self.files[self.view].replace(b"800000.0", b"nan")},
                 {self.topic.guid + "/snapshot.png": b"not a picture"}]
        for changes in cases:
            with self.subTest(key=next(iter(changes))), self.assertRaises(ValueError):
                self.read(**changes)
        self.path.write_bytes(b"not a zip")
        with self.assertRaises(ValueError):
            bcf.load(self.path)
        for text in ("file:///tmp/x", "See /home/user/x", r"See C:\private\model", r"\\host\data"):
            with self.assertRaises(ValueError):
                self.topic.reply(text, "Inspector")
