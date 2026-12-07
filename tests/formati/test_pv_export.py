"""The 0.1.0 projection keeps the physical circuit and local identities."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from meridiana.app.exchange import pv_export
from meridiana.core.model import fixed_tables, model

from _fixtures import portal_disk


def project_with_rack():
    project = model.Project(name="PV field")
    sid = fixed_tables.put(project, fixed_tables.Spec(repeats=1), (0, 0), "generic-450")
    project.energy = {
        "inverters": [{"name": "Left", "count": 1, "record": {
            "manufacturer": "Demo", "model": "A", "ac_power_nominal_w": 3000, "mppt_count": 2}},
            {"name": "Right", "count": 1, "record": {
            "manufacturer": "Demo", "model": "B", "ac_power_nominal_w": 3000, "mppt_count": 2}}],
        "strings": {"runs": [
            {"inverter": 1, "mppt": 2, "modules": [f"{sid}/r1:0:1", f"{sid}/r1:0"]},
            {"inverter": 2, "mppt": 1, "modules": [f"{sid}/r1:1:1", f"{sid}/r1:1"]}]},
    }
    return project


class PvExportTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)
        self.project = project_with_rack()

    def export(self, name, **kwargs):
        path = self.directory / (name + ".json")
        pv_export.export_project(self.project, path, self.directory / "ids", **kwargs)
        return json.loads(path.read_text(encoding="utf-8"))

    def test_physical_modules_and_order_survive_rename_and_reorder(self):
        before = self.export("before")
        self.assertEqual(len(before["modules"]), 6)
        self.assertEqual(len(before["tables"]), 1)
        self.assertEqual(len(before["inverters"]), 2)
        self.assertEqual(len(before["mppts"]), 4)
        self.assertEqual(len(before["strings"]), 2)
        for string in before["strings"].values():
            high, low = [before["modules"][key]["center_m"][2] for key in string["modules"]]
            self.assertGreater(high, low)
        self.assertEqual({v["PowerSTC"]["Value"] for v in before["moduleModels"].values()}, {450})
        self.project.name = "Renamed"
        self.project.current_variant()["name"] = "Renamed variant"
        self.project.energy["inverters"].reverse()
        self.project.energy["inverters"][0]["name"] = "Renamed inverter"
        self.project.energy["strings"]["runs"].reverse()
        for run in self.project.energy["strings"]["runs"]:
            run["inverter"] = 3 - run["inverter"]
        again = self.export("again")
        self.assertNotEqual(before["label"], again["label"])
        for key in ("projectId", "variantId", "moduleModels", "inverterModels", "tables", "modules",
                    "inverters", "mppts", "strings"):
            self.assertEqual(before[key], again[key], key)

    def test_observed_removal_retires_identity_and_variant_is_scoped(self):
        before = self.export("base")
        self.project.subfields[0].removed.append("r1:0")
        removed = self.export("removed")
        self.assertEqual(len(set(before["modules"]) - set(removed["modules"])), 1)
        self.project.subfields[0].removed.clear()
        restored = self.export("restored")
        self.assertEqual(len(set(restored["modules"]) - set(before["modules"])), 1)
        self.project.add_variant("Copy")
        copy = self.export("copy")
        self.assertEqual(copy["projectId"], before["projectId"])
        self.assertNotEqual(copy["variantId"], before["variantId"])

    def test_existing_destination_is_preserved(self):
        target = self.directory / "before.json"
        target.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            self.export("before")
        self.assertEqual(target.read_bytes(), b"keep")

    def test_export_on_a_disk_without_hard_links(self):
        """The file is published without a hard link (Flatpak portal, FAT) and no temporary is left."""
        (self.directory / "ids").mkdir()        # the identities live in the profile, not beside the chosen file
        with portal_disk():
            self.assertEqual(len(self.export("portal")["modules"]), 6)
        self.assertEqual(list(self.directory.glob("*.part")), [])
        with portal_disk(), self.assertRaises(FileExistsError):
            self.export("portal")

    def test_cancelling_a_staged_export_publishes_no_file(self):
        class Cancelled(RuntimeError):
            pass

        def stop_when_staged(fraction, _message):
            if fraction >= .98:
                raise Cancelled()

        with self.assertRaises(Cancelled):
            self.export("cancelled", progress=stop_when_staged)
        self.assertFalse((self.directory / "cancelled.json").exists())
        self.assertEqual(list(self.directory.glob("*.part")), [])
        self.assertEqual(len(self.export("retry")["modules"]), 6)

    def test_duplicated_or_unresolved_native_runs_are_reported(self):
        runs = self.project.energy["strings"]["runs"]
        runs.append(dict(runs[0]))
        runs[1]["mppt"] = 99
        exported = self.export("incomplete")
        self.assertEqual(len(exported["strings"]), 1)
        coverage = exported["extensions"][pv_export.NAMESPACE]["payload"]
        self.assertEqual({run["reason"] for run in coverage["topology"]["omittedRuns"]},
                         {"repeated_string_modules", "mppt_unresolved"})

    def test_counted_units_retain_identity_when_reordered_by_native_connection(self):
        energy = self.project.energy
        energy["inverters"][0]["count"] = 2
        energy["inverters"].pop()
        before = self.export("counted")
        self.assertEqual(len(before["inverterModels"]), 1)
        self.assertEqual(len(before["inverters"]), 2)
        for run in energy["strings"]["runs"]:
            run["inverter"] = 3 - run["inverter"]
        after = self.export("renumbered")
        for key in ("inverters", "mppts", "strings"):
            self.assertEqual(after[key], before[key], key)
