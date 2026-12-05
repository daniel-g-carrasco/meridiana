"""The attribution document points to the sources and notices that the project carries."""
import hashlib
import json
import re
import unittest

import _setup

ROOT = _setup.ROOT
PREFIXES = (".github/", "app/", "assistant/", "build-aux/", "data/", "docs/", "src/", "tests/", "tools/")


def local_references(text):
    """Relative checkout paths in code spans. The iD module paths and the voice filenames refer upstream."""
    for name in re.findall(r"\x60([^\x60\r\n]+)\x60", text):
        if name.startswith(PREFIXES) or name in {"LICENSE", "requirements.txt", "pyproject.toml"}:
            yield name


class Attributions(unittest.TestCase):
    def setUp(self):
        self.references = set(local_references((ROOT / "ATTRIBUTIONS.md").read_text(encoding="utf-8")))

    def test_every_local_reference_resolves_in_the_checkout(self):
        self.assertIn("LICENSE", self.references)
        missing = sorted(name for name in self.references if not list(ROOT.glob(name)))
        self.assertEqual(missing, [])

    def test_bundled_fonts_and_catalogues_have_named_notices(self):
        for directory in (ROOT / "data/fonts").iterdir():
            if directory.is_dir() and list(directory.glob("*.ttf")):
                notice = directory / "OFL.txt"
                self.assertIn(notice.relative_to(ROOT).as_posix(), self.references)
                self.assertIn("SIL OPEN FONT LICENSE", notice.read_text(encoding="utf-8").upper())
        folder = ROOT / "src/meridiana/data/catalog/data"
        notice = folder / "LICENSE-NREL-SAM.txt"
        self.assertIn(notice.relative_to(ROOT).as_posix(), self.references)
        self.assertIn("Alliance for Energy Innovation, LLC", notice.read_text(encoding="utf-8"))
        for filename in ("modules_cec.json.gz", "inverters_cec.json.gz"):
            self.assertIn((folder / filename).relative_to(ROOT).as_posix(), self.references)

    def test_mesh_manifest_describes_the_notice_and_bytes_of_each_baked_model(self):
        folder = ROOT / "data/models"
        for filename in ("catalog.json", "sources.json", "CC0-1.0.txt", "licenses/"):
            self.assertIn(folder.relative_to(ROOT).as_posix() + "/" + filename, self.references)
        meshes = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))["models"]
        sources = json.loads((folder / "sources.json").read_text(encoding="utf-8"))["sources"]
        evidence = {source["license_evidence"]: source for source in sources}
        self.assertTrue(meshes)
        for mesh in meshes:
            with self.subTest(mesh=mesh["key"]):
                notice_path = mesh["license_evidence"]
                notice = json.loads((folder / notice_path).read_text(encoding="utf-8"))
                for field in ("license", "author", "source_url"):
                    self.assertEqual(mesh[field], notice[field])
                    self.assertEqual(mesh[field], evidence[notice_path][field])
                self.assertEqual(mesh["license"], "CC0-1.0")
                self.assertEqual(hashlib.sha256((folder / mesh["file"]).read_bytes()).hexdigest(), mesh["sha256"])
