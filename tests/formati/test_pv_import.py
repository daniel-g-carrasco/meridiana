"""Selective PV connections on copies of a native project."""
from copy import deepcopy
import base64
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from meridiana.app.exchange import pv_export, pv_import
from meridiana.core.model import fixed_tables, model
from meridiana.data import project_archive, pv_json

from _fixtures import portal_disk

URI = "https://example.org/scambio/nota/v1"
EXTENSION = {"critical": False, "dependsOn": ["geometry"],
             "payload": {"note": "Prova geometria", "series": [3, 1, 4],
                         "opaque": Decimal("1.00000000000000000000001")}}


class PvImportTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.native = self.folder / "source.mer"
        self.copy = self.folder / "source_R01.mer"
        self.exchange = self.folder / "edited.json"
        self.registry = self.folder / "ids"
        project = model.Project(name="PV field")
        project.add_variant("Candidate")
        sid = fixed_tables.put(project, fixed_tables.Spec(repeats=1), (0, 0), "generic-450")
        project.energy = {
            "inverters": [{"name": "Left", "count": 1, "record": {
                "manufacturer": "Demo", "model": "A", "ac_power_nominal_w": 3000, "mppt_count": 2}}],
            "strings": {"auto": False, "runs": [
                {"inverter": 1, "mppt": 1, "modules": [f"{sid}/r1:0:1", f"{sid}/r1:0"]},
                {"inverter": 1, "mppt": 2, "modules": [f"{sid}/r1:1:1", f"{sid}/r1:1"]}]},
        }
        raw = project.to_json()
        raw["x-laboratorio"] = {"outside": Decimal("2.00000000000000000000001"), "series": [9, 2, 1]}
        raw["report"] = {"attachments": [{"path": "file.pdf", "data": base64.b64encode(b"synthetic").decode()}]}
        project_archive.write(self.native, raw, exact_numbers=True)
        self.project, _ = model.Project.load(self.native)
        self.baseline = self.folder / "base.json"
        pv_export.export_project(self.project, self.baseline, self.registry)
        self.studied = pv_json.loads(self.baseline.read_bytes())
        self.ident = next(iter(self.studied["strings"]))
        self.edited = deepcopy(self.studied)
        string = self.edited["strings"][self.ident]
        string["mppt"] = next(key for key in self.studied["mppts"] if key != string["mppt"])
        string["modules"].reverse()
        self.edited["extensions"][URI] = deepcopy(EXTENSION)

    def source(self):
        self.exchange.write_text(pv_json.dumps(self.edited), encoding="utf-8")
        return self.native.read_bytes(), self.exchange.read_bytes()

    def preview(self):
        return pv_import.preview(self.project, self.native, self.exchange, self.registry)

    def test_disjoint_topology_on_copy_preserves_opaque_values_and_results(self):
        self.edited["results"] = {"nameplate": {"metric": "installedDcPowerSTC", "value": 2700, "unit": "W",
                                               "inputName": "base.json",
                                               "inputSha256": hashlib.sha256(self.baseline.read_bytes()).hexdigest(),
                                               "computedAt": "2026-11-23T08:00:00Z", "engine": "Laboratory",
                                               "engineVersion": "1", "method": "Sum"}}
        original_native, original_exchange = self.source()
        plan = self.preview()
        self.assertFalse(plan["conflicts"])
        self.assertEqual(len(plan["changes"]), 1)
        self.assertEqual(plan["historical"], ["nameplate"])
        pv_import.save_copy(plan, self.copy)
        reopened, _ = model.Project.load(self.copy)
        reexport = self.folder / "roundtrip.json"
        pv_export.export_project(reopened, reexport, self.registry)
        roundtrip = pv_json.loads(reexport.read_bytes())
        self.assertEqual(roundtrip["strings"], self.edited["strings"])
        self.assertEqual(roundtrip["extensions"][URI], EXTENSION)
        self.assertIsInstance(roundtrip["extensions"][URI]["payload"]["opaque"], Decimal)
        self.assertEqual(roundtrip["results"], self.edited["results"])
        self.assertEqual(roundtrip["extensions"][pv_export.NAMESPACE]["payload"]["historicalResults"], ["nameplate"])
        source_doc = project_archive.read(self.native, exact_numbers=True)
        copied_doc = project_archive.read(self.copy, exact_numbers=True)
        self.assertEqual(copied_doc["variants"][0], source_doc["variants"][0])
        self.assertEqual(copied_doc["x-laboratorio"], source_doc["x-laboratorio"])
        self.assertEqual(copied_doc["site"], source_doc["site"])
        self.assertEqual(copied_doc["report"], source_doc["report"])
        self.assertEqual(self.native.read_bytes(), original_native)
        self.assertEqual(self.exchange.read_bytes(), original_exchange)
        reopened.subfields[0].params["tilt"] = 22
        with self.assertRaisesRegex(ValueError, "geometry"):
            pv_export.export_project(reopened, self.folder / "geometry.json", self.registry)
        self.assertFalse((self.folder / "geometry.json").exists())

    def test_geometry_critical_partial_and_suspended_reference_block_all_writes(self):
        for problem, expected in (("geometry", "geometry"), ("dependency", "topology"), ("critical", "critical"),
                                  ("partial", "modules"), ("reference", "missing")):
            with self.subTest(problem=problem):
                edited = deepcopy(self.edited)
                if problem == "geometry":
                    next(iter(self.edited["modules"].values()))["center_m"][0] += 1
                elif problem == "dependency":
                    self.edited["extensions"][URI]["dependsOn"].append("topology")
                elif problem == "critical":
                    self.edited["extensions"][URI]["critical"] = True
                elif problem == "partial":
                    del self.edited["modules"]
                else:
                    self.edited["strings"][self.ident]["mppt"] = "missing"
                native, exchange = self.source()
                plan = self.preview()
                self.assertIn(expected, " ".join(plan["conflicts"]))
                with self.assertRaises(ValueError):
                    pv_import.save_copy(plan, self.copy)
                self.assertFalse(self.copy.exists())
                self.assertEqual(self.native.read_bytes(), native)
                self.assertEqual(self.exchange.read_bytes(), exchange)
                self.edited = edited

    def test_revision_conflict_before_preview_and_after_preview(self):
        self.source()
        plan = self.preview()
        self.assertFalse(plan["conflicts"])
        self.exchange.write_text(json.dumps({}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "revision"):
            pv_import.save_copy(plan, self.copy)
        self.assertFalse(self.copy.exists())
        self.source()
        plan = self.preview()
        self.project.energy["strings"]["runs"][0]["mppt"] = 2
        self.project.save(self.native)
        with self.assertRaisesRegex(ValueError, "revision"):
            pv_import.save_copy(plan, self.copy)
        self.assertIn("revision", " ".join(self.preview()["conflicts"]))
        self.assertFalse(self.copy.exists())

    def test_copy_on_a_disk_without_hard_links_or_new_folders(self):
        """The copy is staged beside the chosen file and published without a hard link (Flatpak portal)."""
        self.source()
        plan = self.preview()
        with portal_disk():
            pv_import.save_copy(plan, self.copy)
        model.Project.load(self.copy)
        self.assertEqual([p.name for p in self.folder.iterdir() if p.name.startswith(".")], [])

    def test_existing_destination_and_cancelled_staging_leave_no_writes(self):
        native, exchange = self.source()
        plan = self.preview()
        self.assertFalse(plan["conflicts"])
        taken = self.folder / "taken.mer"
        taken.write_bytes(b"already present")
        with self.assertRaises(FileExistsError):
            pv_import.save_copy(plan, taken)
        self.assertEqual(taken.read_bytes(), b"already present")

        class Cancelled(Exception):
            pass

        def stop_at_promotion(fraction, _message):
            if fraction >= 0.99:
                raise Cancelled

        with self.assertRaises(Cancelled):
            pv_import.save_copy(plan, self.copy, stop_at_promotion)
        self.assertFalse(self.copy.exists())
        self.assertEqual(list(self.folder.glob(".*.mer.*")), [])
        self.assertEqual(self.native.read_bytes(), native)
        self.assertEqual(self.exchange.read_bytes(), exchange)
