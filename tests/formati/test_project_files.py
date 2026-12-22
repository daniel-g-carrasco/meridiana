"""The project file (model.py): everything comes back as it was saved, the previous save kept as .bak, a damaged
file opened from it and said; a file edited by hand or damaged refused with the path of the key; one frozen file
for every version of the format, opened as it is (tests/formati/file), and the migrations field by field.
The files of the settings and the damaged ones are in test_formats."""

import copy
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _setup
from _fixtures import capannone_rho as sample

from meridiana.core.model import model
from meridiana.app.session import ProjectSession
from meridiana.data import atomic, project_archive


class Files(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.file = self.dir / "progetto.meridiana"

    def test_a_project_comes_back_as_it_was_saved(self):
        p = sample()
        p.save(self.file)
        q, notice = model.Project.load(self.file)
        self.assertIsNone(notice)
        self.assertEqual(q.to_json() | {"modified": None}, p.to_json() | {"modified": None})

    def test_the_maker_chosen_for_the_inverters_comes_back(self):
        """R141 wrote it in the energy of the variant and the file's check did not know it: Daniel, 27/10/2026,
        opened his project and read «1 keys this Meridiana does not know were left out: ...inverter_maker»."""
        p = sample()
        p.energy["inverter_maker"] = "Huawei"
        p.save(self.file)
        q, notice = model.Project.load(self.file)
        self.assertIsNone(notice)
        self.assertEqual(q.energy["inverter_maker"], "Huawei")
    def test_registry_identity_travels_with_the_project(self):
        p = sample()
        p.job_id = "example-job-id"
        p.series_id = "example-series-id"
        p.save(self.file)
        q, notice = model.Project.load(self.file)
        self.assertIsNone(notice)
        self.assertEqual((q.job_id, q.series_id), ("example-job-id", "example-series-id"))
        self.assertEqual(json.loads(self.file.read_text(encoding="utf-8"))["version"], model.FORMAT_VERSION)

    def test_a_second_save_keeps_the_first_as_backup(self):
        p = sample()
        p.save(self.file)
        p.name = "Rinominato"
        p.save(self.file)
        backup = json.loads((self.dir / "progetto.meridiana.bak").read_text(encoding="utf-8"))
        self.assertEqual(backup["name"], "Capannone Rho")

    def test_a_damaged_file_opens_the_previous_save_and_says_so(self):
        p = sample()
        p.save(self.file)
        p.save(self.file)
        self.file.write_text('{"format": "meridiana-proj', encoding="utf-8")
        q, notice = model.Project.load(self.file)
        self.assertEqual(q.name, "Capannone Rho")
        self.assertIn("previous save", notice)

    def test_a_newer_format_is_refused(self):
        data = sample().to_json()
        data["version"] = model.FORMAT_VERSION + 1
        with self.assertRaises(ValueError):
            model.Project.from_json(data)

    def test_a_file_of_the_first_format_is_read(self):
        data = sample().to_json()
        data["version"] = 1
        for raw in data["exclusions"]:
            raw.pop("height")
        for raw in data["buildings"]:
            raw.pop("parapet")
        q = model.Project.from_json(data)
        self.assertIsNone(q.exclusions[1].height)          # the default of its kind
        self.assertEqual(q.buildings[0].parapet, 0.0)

    def test_something_else_is_not_a_project(self):
        with self.assertRaises(ValueError):
            model.Project.from_json({"name": "x"})


class LegacyRecovery(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.path = Path(folder) / "project.meridiana"
        self.backup = self.path.with_suffix(".meridiana.bak")
        project = model.Project(name="First save", job_id="Example job")
        project.add_variant("Alternative")
        project.save(self.path)
        self.first = self.path.read_bytes()
        project.name = "Second save"
        project.save(self.path)
        self.second = self.path.read_bytes()
        self.assertEqual(self.backup.read_bytes(), self.first)

    def assert_no_staging_files(self):
        self.assertCountEqual(self.path.parent.iterdir(), [self.path, self.backup])

    def test_repair_keeps_the_previous_readable_backup(self):
        self.path.write_bytes(b"{")
        project, notice = model.Project.load(self.path)
        self.assertIn("previous save", notice)
        self.assertEqual(project.name, "First save")
        project.save(self.path)
        self.assertEqual(self.backup.read_bytes(), self.first)
        reopened, notice = model.Project.load(self.path)
        self.assertIsNone(notice)
        self.assertEqual(reopened.to_json(), project.to_json())
        self.assert_no_staging_files()

    def test_valid_json_with_an_invalid_project_field_is_not_backed_up(self):
        damaged = json.loads(self.second)
        damaged["site"]["lat"] = "north"
        self.path.write_text(json.dumps(damaged), encoding="utf-8")
        recovered, notice = model.Project.load(self.path)
        self.assertIn("site.lat", notice)
        recovered.save(self.path)
        self.assertEqual(self.backup.read_bytes(), self.first)
        self.assertEqual(model.Project.load(self.path)[0].job_id, "Example job")
        self.assert_no_staging_files()

    def test_readable_older_project_is_backed_up_without_reserializing_it(self):
        historical = json.loads(self.second)
        historical["version"] = 30
        historical.pop("regulatory_profile")
        historical["site"].pop("timezone")
        historical["extra_legacy_field"] = "Kept in the original bytes"
        raw = json.dumps(historical).encode("utf-8")
        self.path.write_bytes(raw)
        project, notice = model.Project.load(self.path)
        self.assertIn("extra_legacy_field", notice)
        project.save(self.path)
        self.assertEqual(self.backup.read_bytes(), raw)
        reopened, notice = model.Project.load(self.path)
        self.assertIsNone(notice)
        self.assertEqual(reopened.to_json(), project.to_json())
        self.assertEqual((reopened.job_id, reopened.variant), ("Example job", "v2"))
        self.assert_no_staging_files()

    def test_failed_replace_leaves_a_recoverable_file_and_the_session_ready_to_retry(self):
        self.path.write_bytes(b"{")
        session = ProjectSession(model.Project())
        self.assertIn("previous save", session.open(self.path))
        session.edit("Rename", lambda p: setattr(p, "name", "Repaired project"))
        project = session.project
        state = project.to_json()
        saved = session.saved_state
        replace = atomic.os.replace

        def fail_final(source, target):
            if Path(target) == self.path:
                raise OSError("final replace interrupted")
            return replace(source, target)

        with mock.patch.object(atomic.os, "replace", side_effect=fail_final):
            with self.assertRaisesRegex(OSError, "final replace interrupted"):
                session.save()
        self.assertEqual(self.path.read_bytes(), b"{")
        self.assertEqual(self.backup.read_bytes(), self.first)
        self.assert_no_staging_files()
        self.assertIn("previous save", model.Project.load(self.path)[1])
        self.assertIs(session.project, project)
        self.assertEqual(project.to_json(), state)
        self.assertEqual(session.path, self.path)
        self.assertEqual(session.saved_state, saved)
        self.assertTrue(session.dirty())
        session.undo.undo()
        self.assertEqual(session.project.name, "First save")
        session.undo.redo()
        session.save()
        self.assertFalse(session.dirty())
        reopened, notice = model.Project.load(self.path)
        self.assertIsNone(notice)
        self.assertEqual(reopened.name, "Repaired project")
        self.assertEqual(reopened.variant, "v2")
        self.assertEqual(self.backup.read_bytes(), self.first)
        previous = self.path.read_bytes()
        session.edit("Rename again", lambda p: setattr(p, "name", "Third save"))
        session.save()
        self.assertEqual(self.backup.read_bytes(), previous)
        self.assert_no_staging_files()

    def test_failed_backup_copy_does_not_touch_either_complete_file(self):
        project, _ = model.Project.load(self.path)

        def stop_copy(_source, destination):
            if hasattr(destination, "write"):
                destination.write(b"{")
            else:
                Path(destination).write_bytes(b"{")
            raise OSError("backup copy interrupted")

        with (mock.patch.object(atomic.shutil, "copy2", side_effect=stop_copy),
              mock.patch.object(atomic.shutil, "copyfileobj", side_effect=stop_copy)):
            with self.assertRaisesRegex(OSError, "backup copy interrupted"):
                project.save(self.path)
        self.assertEqual(self.path.read_bytes(), self.second)
        self.assertEqual(self.backup.read_bytes(), self.first)
        self.assert_no_staging_files()

    def test_future_json_is_neither_recovered_nor_replaced(self):
        project, _ = model.Project.load(self.path)
        future = json.loads(self.second)
        future["version"] = model.FORMAT_VERSION + 1
        raw = json.dumps(future).encode("utf-8")
        self.path.write_bytes(raw)
        with self.assertRaises(project_archive.FutureVersionError):
            model.Project.load(self.path)
        with self.assertRaises(project_archive.FutureVersionError):
            project.save(self.path)
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(self.backup.read_bytes(), self.first)
        self.assert_no_staging_files()


class Damaged(unittest.TestCase):
    """A file edited by hand or damaged is said with the path of the key, never a crash later (study 18, A 5.1,
    G 6.1: twenty files, eight of them crashed the window's slot)."""

    def base(self) -> dict:
        return json.loads(json.dumps(sample().to_json()))

    def refused(self, data, words: str) -> None:
        with self.assertRaises(ValueError) as caught:
            model.Project.from_json(data)
        self.assertIn(words, str(caught.exception))

    def test_a_version_that_is_not_a_number_is_refused(self):
        self.refused({**self.base(), "version": "6"}, "version")
        self.refused({**self.base(), "version": 0}, "version")

    def test_a_building_that_is_not_a_table_or_has_no_id_is_refused(self):
        self.refused({**self.base(), "buildings": ["x"]}, "buildings[0]")
        self.refused({**self.base(), "buildings": [{"name": "a", "footprint": []}]}, "'id' is missing")

    def test_a_footprint_of_text_or_of_two_points_is_refused(self):
        b = self.base()
        b["buildings"][0]["footprint"] = "abc"
        self.refused(b, "buildings[0].footprint")
        b["buildings"][0]["footprint"] = [[0, 0], [1, 1]]
        self.refused(b, "at least 3")

    def test_nan_and_absurd_numbers_are_refused_with_their_path(self):
        self.refused(json.loads(json.dumps(self.base()).replace("45.5226", "NaN")), "site.lat")
        self.refused({**self.base(), "site": {"lat": 1e308, "lon": 9.0, "address": ""}}, "site.lat")
        b = self.base()
        b["buildings"][0]["height"] = 1e300
        self.refused(b, "buildings[0].height")

    def test_a_module_without_its_size_is_refused_before_the_layout(self):
        b = self.base()
        b["variants"][0]["design"]["modules"] = {"m1": {"manufacturer": "X", "model": "Y"}}
        self.refused(b, "modules[m1]")

    def test_variants_that_are_not_tables_are_refused(self):
        self.refused({**self.base(), "variants": ["v1"], "variant": "v1"}, "variants[0]")

    def test_unknown_keys_are_left_out_and_said(self):
        unknown: list = []
        data = {**self.base(), "foo": 1}
        data["site"]["bar"] = 2
        p = model.Project.from_json(data, unknown=unknown)
        self.assertEqual(sorted(unknown), ["foo", "site.bar"])
        self.assertNotIn("foo", p.to_json())
        d = Path(tempfile.mkdtemp())
        (d / "p.meridiana").write_text(json.dumps(data), encoding="utf-8")
        _p, notice = model.Project.load(d / "p.meridiana")
        self.assertIn("2 keys this Meridiana does not know were left out: ", notice)
        self.assertIn("site.bar", notice)
        del data["foo"]
        (d / "p.meridiana").write_text(json.dumps(data), encoding="utf-8")
        _p, notice = model.Project.load(d / "p.meridiana")
        self.assertEqual(notice, "1 key this Meridiana does not know was left out: site.bar")     # one, not «1 keys»

    def test_the_windows_own_snapshots_skip_the_check(self):
        data = {**self.base(), "foo": 1}
        model.Project.from_json(data, check=False)


class Formats(unittest.TestCase):
    """One frozen file for every version of the format, opened as it is: the files of the designer never stop
    opening (study 18, D 6.1)."""

    def test_every_version_of_the_format_opens(self):
        folder = _setup.FORMATS
        for version in range(1, model.FORMAT_VERSION + 1):
            with self.subTest(version=version):
                p, notice = model.Project.load(folder / f"progetto-v{version}.meridiana")
                self.assertIsNone(notice)
                self.assertEqual(p.name, "Capannone Rho")
                self.assertEqual([b.name for b in p.buildings], ["Capannone"])
                self.assertEqual(len(p.subfields), 1)
                self.assertEqual(p.online_allowed("epw", True), version == 38)
                if version == 34:
                    self.assertTrue(p.subfields[0].fixed_rack)
                    self.assertEqual(p.fill(p.subfields[0]).count, 12)
                self.assertEqual(p.variants[0]["id"], p.variant)
                self.assertEqual(p.to_json()["version"], model.FORMAT_VERSION)

    def test_the_sixth_format_migrates_to_the_seventh_field_by_field(self):
        folder = _setup.FORMATS
        six = json.loads((folder / "progetto-v6.meridiana").read_text(encoding="utf-8"))
        seven = json.loads((folder / "progetto-v7.meridiana").read_text(encoding="utf-8"))
        migrated = model.MIGRATIONS[6](six)
        for key in model.DESIGN:                            # the design of the one in hand went into its variant
            self.assertNotIn(key, migrated)
            self.assertEqual(migrated["variants"][0]["design"][key], six[key])
        self.assertEqual(migrated["variants"][0]["design"], seven["variants"][0]["design"])
        for key in ("name", "site", "sun_window", "buildings", "exclusions", "consumption", "rules", "variant",
                    "underlays", "created", "modified"):
            self.assertEqual(migrated[key], seven[key], key)
        self.assertNotIn("app_version", seven)
        p6, p7 = model.Project.load(folder / "progetto-v6.meridiana")[0], model.Project.load(folder / "progetto-v7.meridiana")[0]
        self.assertEqual(p6, p7)
        # a pitch drawn by hand gets an id on the way
        six["buildings"][0]["roof"] = {"type": "free", "free_pitches": [
            {"ring": [[0, 0], [10, 0], [10, 5], [0, 5]], "eave_side": 0, "eave": 6.0, "tilt": 20.0}]}
        self.assertEqual(model.MIGRATIONS[6](six)["buildings"][0]["roof"]["free_pitches"][0]["id"], "p1")

    def test_the_seventh_format_migrates_to_the_eighth_with_the_inverter_first_of_a_list(self):
        folder = _setup.FORMATS
        seven = json.loads((folder / "progetto-v7.meridiana").read_text(encoding="utf-8"))
        rec = {"manufacturer": "Acme", "model": "50K", "ac_power_nominal_w": 50000}
        seven["variants"][0]["design"]["energy"] = {"inverter": rec, "inverter_count": 3, "dc_ac_ratio": 1.2,
                                                    "strings": {"n_series": 15, "per_mppt": [2, 1]}}
        seven["variants"].append({"id": "v2", "name": "Senza", "note": "",
                                  "design": {"energy": {"inverter_count": 2}}})
        eight = model.MIGRATIONS[7](seven)
        energy = eight["variants"][0]["design"]["energy"]
        self.assertEqual(energy["inverters"], [{"record": rec, "count": 3, "name": ""}])
        self.assertNotIn("inverter", energy)
        self.assertNotIn("inverter_count", energy)
        self.assertEqual((energy["dc_ac_ratio"], energy["strings"]), (1.2, {"n_series": 15, "per_mppt": [2, 1]}))
        self.assertEqual(eight["variants"][1]["design"]["energy"], {})     # a count without an inverter meant nothing
        p = model.Project.from_json(seven)
        self.assertEqual(p.energy["inverters"][0]["count"], 3)
        # the file of format 8 has the inverters, an input chosen for its sub-field and strings by hand
        p8, notice = model.Project.load(folder / "progetto-v8.meridiana")
        self.assertIsNone(notice)
        self.assertEqual((p8.energy["inverters"][0]["count"], p8.subfields[0].params["mppt"]), (2, 2))
        self.assertFalse(p8.energy["strings"]["auto"])

    def test_the_ninth_format_has_the_sides_the_ridge_and_the_covering_of_a_roof(self):
        folder = _setup.FORMATS
        p, notice = model.Project.load(folder / "progetto-v9.meridiana")
        self.assertIsNone(notice)
        b = p.buildings[0]
        self.assertEqual((b.roof.edges, b.roof.ridge_height, b.roof.covering),
                         (["eave", "gable", "eave", "gable"], 10.2, "metal"))
        self.assertAlmostEqual(b.slope(), math.degrees(math.atan(0.7 / 10.0)), places=9)   # from the ridge
        self.assertAlmostEqual(b.ridge(), 10.2, places=9)
        self.assertEqual(p.surface_of(p.subfields[0]).azimuth, 0.0)                       # the eave of side 1

    def test_the_twelfth_format_keeps_a_project_reserved_and_the_older_ones_open_not_reserved(self):
        """Task 14: a reserved project is never sent to a cloud model; the mark has its own format, so that an older
        Meridiana refuses the file instead of saving it again without the mark."""
        folder = _setup.FORMATS
        p, notice = model.Project.load(folder / "progetto-v12.meridiana")
        self.assertIsNone(notice)
        self.assertTrue(p.reserved)
        self.assertTrue(p.to_json()["reserved"])
        self.assertFalse(model.Project.load(folder / "progetto-v11.meridiana")[0].reserved)
        eleven = json.loads((folder / "progetto-v11.meridiana").read_text(encoding="utf-8"))
        twelve = json.loads((folder / "progetto-v12.meridiana").read_text(encoding="utf-8"))
        self.assertEqual(model.MIGRATIONS[11](eleven), {**eleven, "reserved": False})
        self.assertEqual({k: v for k, v in twelve.items() if k not in ("reserved", "version")},
                         {k: v for k, v in eleven.items() if k != "version"})
        twelve["reserved"] = "yes"
        with self.assertRaisesRegex(ValueError, "reserved"):
            model.Project.from_json(twelve)

    def test_the_thirteenth_format_keeps_the_optimizers_of_an_inverter(self):
        """Task 22: a SolarEdge inverter keeps its power optimizers in its entry; an older Meridiana would drop them at
        the first change of a count, so they have a format of their own and a file before migrates unchanged."""
        from meridiana.core.energy import system
        folder = _setup.FORMATS
        p, notice = model.Project.load(folder / "progetto-v13.meridiana")
        self.assertIsNone(notice)
        (entry,) = system.inverter_entries(p.energy)
        self.assertEqual((entry["record"]["model"], entry["optimizer"]["model"], entry["per_optimizer"]),
                         ("SE5000H", "S500", 1))
        self.assertEqual(p.to_json()["variants"][0]["design"]["energy"]["inverters"][0]["optimizer"]["model"], "S500")
        twelve = json.loads((folder / "progetto-v12.meridiana").read_text(encoding="utf-8"))
        self.assertEqual(model.MIGRATIONS[12](twelve), twelve)
        thirteen = json.loads((folder / "progetto-v13.meridiana").read_text(encoding="utf-8"))
        thirteen["variants"][0]["design"]["energy"]["inverters"][0]["per_optimizer"] = 3
        with self.assertRaisesRegex(ValueError, "per_optimizer"):
            model.Project.from_json(thirteen)
        thirteen["variants"][0]["design"]["energy"]["inverters"][0]["per_optimizer"] = 2
        thirteen["variants"][0]["design"]["energy"]["inverters"][0]["optimizer"] = "S500"
        with self.assertRaisesRegex(ValueError, "optimizer"):
            model.Project.from_json(thirteen)

    def test_the_fourteenth_format_keeps_the_proposal_of_before_and_never_proposes_by_itself(self):
        """R114, R118: from format 14 the strings are the designer's and nothing makes them by itself. A file of 13
        whose strings were Meridiana's live proposal (no «auto», or «auto» true) keeps it as an explicit «auto», which
        the window writes down at the first layout; strings by hand stay by hand; a file of 14 without strings has
        none."""
        from meridiana.core.energy import plant
        folder = _setup.FORMATS
        p, notice = model.Project.load(folder / "progetto-v14.meridiana")
        self.assertIsNone(notice)
        self.assertNotIn("auto", p.energy["strings"])                              # the designer's, by hand
        self.assertEqual(len(p.energy["strings"]["runs"]), 1)
        proposal = next(v for v in p.variants if v["id"] == "v2")["design"]["energy"]["strings"]
        self.assertTrue(proposal["auto"])
        thirteen = json.loads((folder / "progetto-v13.meridiana").read_text(encoding="utf-8"))
        energy = thirteen["variants"][0]["design"]["energy"]
        self.assertEqual(model.MIGRATIONS[13](thirteen)["variants"][0]["design"]["energy"]["strings"],
                         energy["strings"])                                          # by hand: unchanged
        energy.pop("strings")
        self.assertEqual(model.MIGRATIONS[13](thirteen)["variants"][0]["design"]["energy"]["strings"], {"auto": True})
        thirteen["variants"][0]["design"]["energy"] = {}
        self.assertEqual(model.MIGRATIONS[13](thirteen)["variants"][0]["design"]["energy"], {"strings": {"auto": True}})
        fresh = model.Project(name="Nuovo")
        self.assertFalse(plant.build(fresh, groups=[]).auto)
        self.assertIsNone(model.Project.from_json(fresh.to_json()).energy.get("strings"))

    def test_the_fifteenth_format_keeps_optional_grid_data_and_migrates_the_rule_inputs(self):
        folder = _setup.FORMATS
        p, notice = model.Project.load(folder / "progetto-v15.meridiana")
        self.assertIsNone(notice)
        self.assertEqual(p.network.distributor, "E-distribuzione")
        self.assertEqual(p.network.pod, "IT001E12345678")
        self.assertEqual(p.network.voltage_v, 400)
        self.assertEqual(p.network.technical_rule(), "CEI 0-21")
        self.assertEqual((p.network.available_kw, p.network.requested_kw), (30, 25))
        self.assertEqual(p.rules, {"connection": "BT", "contracted_kw": 30})
        fourteen = json.loads((folder / "progetto-v14.meridiana").read_text(encoding="utf-8"))
        fourteen["rules"] = {"connection": "MT", "contracted_kw": 80}
        migrated = model.MIGRATIONS[14](fourteen)
        self.assertEqual(migrated["network"], {"level": "MT", "available_kw": 80})
        self.assertEqual(migrated["rules"], fourteen["rules"])
        old = model.Project.from_json(fourteen)
        self.assertEqual((old.network.level, old.network.available_kw), ("MT", 80))
        self.assertEqual(old.rules, fourteen["rules"])

    def test_the_sixteenth_format_keeps_each_coordinate_consent_and_old_files_start_offline(self):
        folder = _setup.FORMATS
        p, notice = model.Project.load(folder / "progetto-v16.meridiana")
        self.assertIsNone(notice)
        self.assertEqual(p.network_consent, {"tiles": "2026-10-27", "pvgis": "2026-10-27"})
        fifteen = json.loads((folder / "progetto-v15.meridiana").read_text(encoding="utf-8"))
        self.assertEqual(model.MIGRATIONS[15](fifteen), {**fifteen, "network_consent": {}})
        old = model.Project.from_json(fifteen)
        self.assertEqual(old.network_consent, {})
        self.assertFalse(old.online_allowed("tiles", True))
        self.assertFalse(old.online_allowed("pvgis", True))

    def test_the_seventeenth_format_keeps_the_climate_inside_the_project(self):
        """R196 (incarico 24): the typical year and the horizon of the site inside the project. Kimi's 24 and 8 had
        both made a format 15; merged on 28/10/2026, the climate is 17, after 8's grid data (15) and consents (16)."""
        folder = _setup.FORMATS
        p, notice = model.Project.load(folder / "progetto-v17.meridiana")
        self.assertIsNone(notice)
        self.assertEqual(p.network_consent, {"tiles": "2026-10-27", "pvgis": "2026-10-27"})
        sixteen = json.loads((folder / "progetto-v16.meridiana").read_text(encoding="utf-8"))
        self.assertEqual(model.MIGRATIONS[16](sixteen), {**sixteen, "climate": {}, "resources": {}})
        self.assertEqual(model.Project.from_json(sixteen).climate, {})
        p.climate = {"tmy": {"outputs": {"tmy_hourly": []}}}
        self.assertEqual(model.Project.from_json(p.to_json()).climate, p.climate)

    def test_both_seventeenth_formats_keep_weather_and_resources_after_integration(self):
        data = json.loads((_setup.FORMATS / "progetto-v17.meridiana").read_text(encoding="utf-8"))
        weather = {"tmy": {"source": "invented offline weather"}}
        for stored in ({"climate": weather}, {"resources": {"weather": weather}}):
            with self.subTest(stored=stored):
                raw = {**data, "climate": {}, "resources": {}, **stored}
                project = model.Project.from_json(raw)
                self.assertEqual(project.climate, weather)
                project.job_id, project.series_id = "job", "series"
                reopened = model.Project.from_json(project.to_json())
                self.assertEqual(reopened.climate, weather)
                self.assertEqual(reopened.resources, project.resources)
                self.assertEqual((reopened.job_id, reopened.series_id), ("job", "series"))

    def test_the_input_of_a_sub_field_lays_out_nothing_again(self):
        p = sample()
        sf = p.subfields[0]
        key = p.layout_key(sf)
        sf.params["inverter"], sf.params["mppt"] = 2, 1
        self.assertEqual(p.layout_key(sf), key)
        sf.params["tilt"] = 22.0
        self.assertNotEqual(p.layout_key(sf), key)

    def test_the_twenty_fourth_format_keeps_the_activity_and_the_older_ones_leave_it_not_specified(self):
        # R327: a building subject to control before format 24 stays subject, its category as it was, with the
        # activity of DPR 151/2011 not specified (0); the 24th file keeps the activity chosen (70, depots)
        folder = _setup.FORMATS
        old, _notice = model.Project.load(folder / "progetto-v23.meridiana")
        self.assertEqual((old.buildings[0].fire.subject, old.buildings[0].fire.category,
                          old.buildings[0].fire.activity), (True, "B", 0))
        new, _notice = model.Project.load(folder / "progetto-v24.meridiana")
        self.assertEqual((new.buildings[0].fire.subject, new.buildings[0].fire.category,
                          new.buildings[0].fire.activity), (True, "B", 70))
        self.assertEqual(model.Project.from_json(new.to_json()).buildings[0].fire.activity, 70)
        for wrong in (81, -1, "70", 7.0):
            data = new.to_json()
            data["buildings"][0]["fire"]["activity"] = wrong
            with self.subTest(activity=wrong), self.assertRaises(ValueError) as caught:
                model.Project.from_json(data)
            self.assertIn("buildings[0].fire.activity", str(caught.exception))

    def test_the_twenty_seventh_format_is_written_as_it_was_and_the_twenty_eighth_has_the_solids(self):
        # format 28 (study 37): the new fields of a building (base, on, part_of, roof.plane, roof.saddles) go into the
        # file only when they hold, so a file of 27 saved again differs by its version alone
        folder = _setup.FORMATS
        before = json.loads((folder / "progetto-v27.meridiana").read_text(encoding="utf-8"))
        again = model.Project.from_json(copy.deepcopy(before)).to_json()
        self.assertEqual(again.pop("version"), model.FORMAT_VERSION)       # 29 since R523 (below)
        for was, now in zip(before["buildings"], again["buildings"], strict=True):
            for key in ("base", "on", "part_of"):
                self.assertNotIn(key, now)
            for key in ("plane", "saddles"):
                self.assertNotIn(key, now["roof"])
            for key, value in was.items():          # what the file had, as it had it (keep_eave came after this file)
                if key == "roof":
                    self.assertEqual({k: v for k, v in now[key].items() if k != "keep_eave"}, value)
                else:
                    self.assertEqual(now[key], value, key)
        new, _notice = model.Project.load(folder / "progetto-v28.meridiana")
        b = new.buildings[0]
        self.assertEqual((b.roof.type, b.roof.saddles["direction"], b.base, b.on), ("saddles", 90.0, 0.0, ""))
        self.assertGreater(len(b.pitches()), 4)
        self.assertEqual(model.Project.from_json(new.to_json()).buildings[0].roof.saddles, b.roof.saddles)
        for wrong in ({"base": -2.0}, {"roof": {**new.to_json()["buildings"][0]["roof"], "plane": [1.0]}}):
            data = new.to_json()
            data["buildings"][0].update(wrong)
            with self.subTest(wrong=list(wrong)), self.assertRaises(ValueError):
                model.Project.from_json(data)

    def test_the_twenty_eighth_format_is_written_as_it_was_and_the_twenty_ninth_has_the_layout_defaults(self):
        # format 29 (R523, r20-posa; 28 there too until the union with r20-solidi): `layout_defaults` goes into the
        # file only when it holds, so a file of 28 saved again differs by its version alone
        folder = _setup.FORMATS
        before = json.loads((folder / "progetto-v28.meridiana").read_text(encoding="utf-8"))
        again = model.Project.from_json(copy.deepcopy(before)).to_json()
        self.assertEqual((before.pop("version"), again.pop("version")), (28, model.FORMAT_VERSION))
        self.assertNotIn("layout_defaults", again)
        self.assertEqual(again.pop("regulatory_profile"), "it")
        self.assertEqual(again["site"].pop("timezone"), "Europe/Rome")
        self.assertEqual(set(again) - set(before), set())
        new, _notice = model.Project.load(folder / "progetto-v29.meridiana")
        self.assertTrue(new.layout_defaults)
        self.assertEqual(model.Project.from_json(new.to_json()).layout_defaults, new.layout_defaults)

    def test_the_twenty_ninth_format_is_written_as_it_was_and_the_thirtieth_has_the_objects_model(self):
        # format 30 (R374, r22-f2): a 3D object's `asset` goes into the file only when set, so a file of 29 saved
        # again differs by its version alone; the frozen file of 30 holds a lamp with the other lamp's model, a fence
        # along its path and a container
        folder = _setup.FORMATS
        before = json.loads((folder / "progetto-v29.meridiana").read_text(encoding="utf-8"))
        again = model.Project.from_json(copy.deepcopy(before)).to_json()
        self.assertEqual((before.pop("version"), again.pop("version")), (29, model.FORMAT_VERSION))
        self.assertEqual(again.pop("regulatory_profile"), "it")
        self.assertEqual(again["site"].pop("timezone"), "Europe/Rome")
        self.assertEqual(set(again) - set(before), set())
        self.assertEqual([x["kind"] for x in again["props"]], [x["kind"] for x in before["props"]])
        self.assertTrue(all("asset" not in x for x in again["props"]))
        new, _notice = model.Project.load(folder / "progetto-v30.meridiana")
        self.assertEqual([(x.kind, x.asset) for x in new.props][-3:], [("lamp", "street_light"), ("fence", None), ("container", None)])
        self.assertEqual(len(new.props[-2].path), 3)
        raw = model.Project.from_json(new.to_json()).to_json()["props"]
        self.assertEqual([x.get("asset") for x in raw][-3:], ["street_light", None, None])
        self.assertNotIn("asset", raw[-1])

    def test_the_thirty_first_format_is_written_as_it_was_and_the_thirty_second_has_a_raised_obstacle(self):
        # format 32: an obstacle's `base` goes into the file only when it is raised, so a file of 31 saved again
        # differs by its version alone; the frozen file of 32 holds a plant 3 m above the roof, 4 m at its top
        folder = _setup.FORMATS
        before = json.loads((folder / "progetto-v31.meridiana").read_text(encoding="utf-8"))
        again = model.Project.from_json(copy.deepcopy(before)).to_json()
        self.assertEqual((before.pop("version"), again.pop("version")), (31, model.FORMAT_VERSION))
        self.assertEqual(again, before)
        self.assertEqual(model.MIGRATIONS[31]({"a": 1}), {"a": 1})
        new, _notice = model.Project.load(folder / "progetto-v32.meridiana")
        raised = next(e for e in new.exclusions if e.id == "e32")
        self.assertEqual((raised.base, raised.height), (3.0, 4.0))
        self.assertTrue(all(e.base == 0.0 for e in new.exclusions if e.id != "e32"))
        prism = new.obstacle_prism(raised)
        zs = model.roof_z(new.building("b1"), raised.ring)          # the gable roof of the file, 4 degrees
        self.assertEqual((prism["z0"], prism["z1"]), (min(zs) + 3.0, max(zs) + 4.0))
        raw = model.Project.from_json(new.to_json()).to_json()["exclusions"]
        self.assertEqual([x.get("base") for x in raw], [None, None, 3.0])

    def test_the_thirty_second_format_is_written_as_it_was_and_the_thirty_third_names_a_model(self):
        # format 33 (R604): the names given to the imported models go into the file only when set and only for a
        # group that still has a body, so a file of 32 saved again differs by its version alone; the frozen file of 33
        # names the group of its one building
        folder = _setup.FORMATS
        before = json.loads((folder / "progetto-v32.meridiana").read_text(encoding="utf-8"))
        again = model.Project.from_json(copy.deepcopy(before)).to_json()
        self.assertEqual((before.pop("version"), again.pop("version")), (32, model.FORMAT_VERSION))
        self.assertEqual(again, before)
        self.assertEqual(model.MIGRATIONS[32]({"a": 1}), {"a": 1})
        new, notice = model.Project.load(folder / "progetto-v33.meridiana")
        self.assertIsNone(notice)
        self.assertEqual(new.model_names, {"ifc1": "Capannone importato"})
        self.assertEqual(model.Project.from_json(new.to_json()).model_names, {"ifc1": "Capannone importato"})
        new.buildings[0].group = ""                 # the group gone: its name is not written any more
        self.assertNotIn("model_names", new.to_json())
        for bad in ({"ifc1": ""}, {"ifc1": "  "}, {"ifc1": 3}, ["ifc1"]):
            with self.subTest(bad=bad):
                data = json.loads((folder / "progetto-v33.meridiana").read_text(encoding="utf-8"))
                data["model_names"] = bad
                with self.assertRaises(ValueError):
                    model.Project.from_json(data)


if __name__ == "__main__":
    unittest.main()
