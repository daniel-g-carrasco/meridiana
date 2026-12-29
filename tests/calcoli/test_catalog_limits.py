"""Cross-check catalogue proposals against the equipment used in the electrical plan."""
import unittest
from types import SimpleNamespace

import _setup  # noqa: F401
from meridiana.app import catalog_compat
from meridiana.core.energy import economics, plant, stringing
from meridiana.core.energy.components import InverterSpec, ModuleSpec
from meridiana.core.energy.storage import check_storage
from meridiana.core.rules.checks import string_detail
from meridiana.data import catalog


def item(kind, name):
    return next(row for row in catalog.load(kind) if row["source"] == "curated" and row["model"] == name)


class ManufacturerLimits(unittest.TestCase):
    def test_tracker_and_connector_must_both_allow_the_module(self):
        for power in range(735, 761, 5):
            module = item("modules", f"TSM-{power}NEG21C.20Q")
            self.assertEqual(module["noct"], 43)
            for tag in ("SH15T", "SH20T", "SH25T"):
                rec = item("inverters", tag)
                spec = InverterSpec.from_record(rec)
                self.assertEqual(catalog_compat.check("inverters", rec, {"module": module, "t_min": -10}).state,
                                 catalog_compat.NOT_OK)
                mod = ModuleSpec.from_record(module)
                self.assertEqual([stringing.strings_allowed(mod, spec, k) for k in range(3)], [0, 0, 0])
                plan = stringing.plan(mod, spec, 12, [1, 0, 0], -10, 70)
                self.assertIn("connector_imp0", [c.key for c in plan.checks if not c.ok])

    def test_missing_active_power_never_sizes_an_unrelated_inverter(self):
        from meridiana.app import pipeline
        from meridiana.core.energy import system
        from meridiana.core.model import model

        p = model.Project(name="Lab")
        self.assertGreater(system.inverters_of(p, 750)[0].pac, 0)
        known = next(r for r in catalog.load("microinverters") if r.get("ac_power_nominal_w"))
        unknown = [r for r in catalog.load("microinverters") if not r.get("ac_power_nominal_w")]
        self.assertTrue(unknown)
        module = dict(pmax=300, imp=8, isc=9, vmp=36, voc=42, beta_voc=-0.3)
        for rec in unknown:
            with self.subTest(model=rec["model"]):
                verdict = catalog_compat.check("microinverters", rec, {"module": module, "t_min": -10})
                self.assertNotEqual(verdict.state, catalog_compat.OK)
                self.assertTrue(any(rec["model"] in msg for msg in verdict.reasons))
                p.energy = {"inverter": rec}
                self.assertEqual([(v.model, v.pac) for v in system.inverters_of(p, 750)], [(rec["model"], 0)])
                p.energy = {"inverters": [{"record": rec}, {"record": known}]}
                specs = system.inverters_of(p, 750)
                self.assertEqual([v.model for v in specs], [rec["model"], known["model"]])
                self.assertIsNone(system.combined(specs))
                for operation in (plant.build, plant.proposal):
                    result = operation(p, groups=[])
                    self.assertIn(rec["model"], plant.proposal_error(result))
                    self.assertEqual([u.number for u in result.units], [1, 2])
                result = pipeline.compute(p, {}, None, False)
                self.assertIn(rec["model"], result.error_sim)
                self.assertIsNone(result.sim)
        p.energy = {"inverter": known}
        self.assertEqual(system.combined(system.inverters_of(p, 750)).pac, known["ac_power_nominal_w"])

    def test_unrated_units_cannot_change_existing_numbers_or_disappear_from_exports(self):
        from meridiana.app.exchange import pv_export
        from meridiana.core.model import model

        p = model.Project(name="Lab")
        rec = item("microinverters", "DS3")
        p.energy = {"inverters": [{"record": rec},
                                  {"record": {"model": "A", "pac": 300}},
                                  {"record": {"model": "B", "pac": 500}}]}
        state = plant.build(p, groups=[])
        # Old projects numbered only A and B. Keep their string destinations.
        self.assertEqual([(u.number, u.spec.model) for u in state.units], [(1, "A"), (2, "B"), (3, "DS3")])
        self.assertEqual(plant.unit_keys(p.energy), [(1, 0), (2, 0), (0, 0)])
        self.assertEqual(plant.rename_unit(p.energy, 1, "Lab-A")[1]["name"], "Lab-A")
        kept, _ = plant.remove_unit(p.energy, [], 2, False)
        self.assertEqual([e["record"]["model"] for e in kept], ["DS3", "A"])
        moved, mapping = plant.move_unit(p.energy, 1, 1)
        self.assertEqual([e["record"]["model"] for e in moved], ["B", "A", "DS3"])
        self.assertEqual(mapping, {1: 2, 2: 1, 3: 3})
        state.p_stc_w = 1200
        self.assertEqual(plant.dcac(state), (0.0, None))
        self.assertEqual(plant.move_unit(p.energy, 3, 0), (None, {}))

        def identify(kind, records):
            return {k: f"{kind}{i}" for i, k in enumerate(records)}

        network, index = pv_export._network(p, {}, {}, identify)
        self.assertEqual(len(network["inverters"]), 3)
        self.assertEqual({row["number"]: row["entryIndex"] for row in index["inverters"].values()},
                         {1: 1, 2: 2, 3: 0})

    def test_microinverter_current_is_checked_without_converting_apparent_power(self):
        module = item("modules", "TSM-750NEG21C.20Q")
        rec = {"dc_current_max_per_input_a": 16, "dc_isc_max_per_input_a": 25}
        self.assertEqual(catalog_compat.check("microinverters", rec, {"module": module, "t_min": -10}).state,
                         catalog_compat.NOT_OK)

    def test_protection_is_required_from_two_parallel_strings_and_full_power_is_distinct(self):
        mod = ModuleSpec.from_record(item("modules", "CS6.2-66TM-610"))
        inv = InverterSpec.from_record(item("inverters", "STP 125-70"))
        for profile in ("it", "generic", "be"):
            with self.subTest(profile=profile):
                plan = stringing.plan(mod, inv, 12, [2], -10, 70, ki=1.25, profile_id=profile)
                checks = {c.key: c for c in plan.checks}
                self.assertEqual(checks["parallel_protection0"].level, "warn")
                self.assertIn("IM/GN-EU/3.2", checks["parallel_protection0"].source)
                self.assertEqual(checks["full_power_low"].level, "warn")
                self.assertIn("STP 125-70", checks["full_power_low"].source)
                for key in ("full_power_low", "parallel_protection0", "mlpe_spread", "mlpe_partial_mppt"):
                    self.assertTrue(string_detail(key, profile_id=profile), key)
                one = stringing.plan(mod, inv, 12, [1], -10, 70, ki=1.25, profile_id=profile)
                self.assertNotIn("parallel_protection0", [c.key for c in one.checks])
        one = stringing.plan(mod, inv, 12, [1], -10, 70)
        self.assertTrue(plant.acceptable(SimpleNamespace(state="check", lost=False, plan=one)))
        boundary = stringing.StringPlan(12, [3])
        stringing.product_limits(boundary, mod, inv, 15)
        self.assertFalse(boundary.ok)

    def test_unverified_topology_never_enables_legacy_estimates(self):
        battery = item("batteries", "Battery-Box Premium LVS 20.0")
        self.assertEqual(check_storage(battery, {"type": "hybrid"}, "dc", 2).status, "incompatible")
        new = [r for r in catalog.load("batteries") if r.get("requires_storage_coupling")]
        self.assertEqual(len(new), 24)
        for rec in new:
            with self.subTest(name=rec["model"]), self.assertRaises(ValueError):
                economics.Battery.from_settings(economics.Settings.from_dict({"battery": rec}))
