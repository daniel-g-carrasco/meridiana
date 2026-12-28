"""Exercise the actual curated records across both catalogue and sizing rules."""

from dataclasses import replace
from types import SimpleNamespace
import unittest

import _setup  # noqa: F401
from calcoli.test_optimizer_families import checks, setup
from calcoli.test_optimizers import grid as module_grid, group, inverter, module, optimizer_rec, project
from meridiana.app import catalog_compat as compat
from meridiana.core.energy import optimizer_strings as mlpe, optimizers, plant
from meridiana.data.catalog import rules


class OptimizerDatasheets(unittest.TestCase):
    def test_p1100_exclusion_is_not_a_missing_table(self):
        # DS-000012-ENG p. 3. P1100 starts at SE25K, unlike the other P models in this table.
        placed = module_grid(2, 14)
        groups = [group(placed, mod=module(pmax=400, imp=12, isc=13))]
        for model in ("SE16K", "SE17K"):
            with self.subTest(model=model):
                ctx = dict(inverter=inverter(model))
                verdict = compat.check("optimizers", optimizer_rec("P1100"), ctx)
                out = plant.proposal(project(model, optimizer="P1100", per=2), groups=groups)
                check = next(c for c in out.checks[1] if c.key == "opt_rules")
                self.assertEqual((verdict.state, check.level), (compat.NOT_OK, "fail"))
                self.assertIn("DS-000012-ENG", check.source)
                self.assertTrue(plant.proposal_error(out))
                self.assertFalse(out.strings)
                run = dict(inverter=1, mppt=1, modules=[f"s1/{pm.key}" for pm in placed])
                manual = project(model, optimizer="P1100", per=2, strings=dict(auto=False, runs=[run]))
                self.assertEqual(plant.build(manual, groups=groups).strings[0].state, "fail")
                self.assertEqual(compat.check("optimizers", optimizer_rec("P950"), ctx).state, compat.OK)
        ctx = dict(inverter=inverter("SE25K"))
        self.assertEqual(compat.check("optimizers", optimizer_rec("P1100"), ctx).state, compat.OK)
        p = project("SE25K", optimizer="P1100", per=2)
        self.assertEqual([len(s.modules) for s in plant.proposal(p, groups=groups).strings], [28])
        p.energy["inverters"][0]["record"] = dict(ctx["inverter"], optimizer_grid=None, ac_voltage_nominal_v=None)
        out = plant.build(p, groups=groups)
        self.assertEqual(next(c.level for c in out.checks[1] if c.key == "opt_rules"), "warn")
        ctx["inverter"] = p.energy["inverters"][0]["record"]
        self.assertEqual(compat.check("optimizers", optimizer_rec("P1100"), ctx).state, compat.UNKNOWN)

    def test_p_series_minima_include_the_se30k_exception(self):
        # DS-000047-ITA p. 2, both rows of the minimum string length table.
        for model, minimum in (("P370", 16), ("P500", 16), ("P404", 15), ("P601", 15)):
            with self.subTest(model=model):
                record = optimizer_rec(model)
                inv = inverter("SE30K")
                self.assertEqual(rules.rule(record, inv).state, "by_table")
                table, _ = optimizers.rules_for(
                    optimizers.Optimizer.from_record(record), optimizers.fixed_voltage(inv)
                )
                self.assertEqual((table.opt_min, table.opt_max), (minimum, 50))

    def test_dual_input_is_limited_per_connector_but_power_is_combined(self):
        # DS-000012-ENG p. 3, P800p. Each connector takes one module.
        rec = optimizer_rec("P800p")
        self.assertEqual(rules.family(rec).id, "solaredge_p_com")
        self.assertEqual(rules.rule(rec, inverter("SE25K")).modules_per_unit, 2)
        opt = optimizers.Optimizer.from_record(rec)
        for watts, isc, failures in ((400, 7, set()), (401, 7, {"opt_power"}), (400, 7.1, {"opt_isc"})):
            with self.subTest(watts=watts, isc=isc):
                spec = module(pmax=watts, voc=70, vmp=60, imp=6.7, isc=isc)
                checks = optimizers.module_checks(spec, opt, 2, -10, None)
                self.assertEqual({c.key for c in checks if not c.ok}, failures)

    def test_huawei_series_names_do_not_authorize_unlisted_power_ratings(self):
        # SUN2000-450W-P2/600W-P IT p. 1 and PA0 version 202603 p. 2.
        for model in ("SUN2000-600W-P", "SUN2000-600W-PA0"):
            opt = {"manufacturer": "Huawei", "model": model}
            for invalid in ("SUN2000-8KTL-L1", "SUN2000-12KTL-M1"):
                inv = {"manufacturer": "Huawei", "model": invalid}
                self.assertEqual(rules.rule(opt, inv).state, rules.UNKNOWN)

    def test_p800p_grid_and_input_variant_are_required(self):
        opt = optimizers.Optimizer.from_record(optimizer_rec("P800p"))
        inv = optimizers.fixed_voltage(inverter("SE33.3K"))
        for grid, powers in (("three_phase_400", (13500, 15750, 18500)), ("three_phase_480", (15300, 17550, 20300))):
            table, _ = optimizers.rules_for(opt, replace(inv, grid=grid))
            self.assertEqual((table.p_cont, table.p_one, table.p_many), powers)
        for variant in (replace(opt, topology=""), replace(opt, topology="series"), replace(opt, per_unit=1)):
            self.assertIsNone(optimizers.rules_for(variant, inv)[0])
            self.assertEqual(optimizers.module_checks(module(), variant, 2, -10, inv)[0].level, "warn")
        for ac, grid in ((None, None), (400, "three_phase_480"), (480, "three_phase_400")):
            rec = dict(inverter("SE33.3K"), ac_voltage_nominal_v=ac, optimizer_grid=grid)
            self.assertEqual(compat.check("optimizers", optimizer_rec("P800p"), dict(inverter=rec)).state, compat.UNKNOWN)
        self.assertIsNone(optimizers.rules_for(opt, replace(inv, grid="three_phase_480", unit_model="SE25K"))[0])

    def test_huawei_nameplates_and_documented_minimum(self):
        for kw in (5, 6, 8, 10, 12):
            for opt in ("SUN2000-450W-P2", "SUN2000-600W-P"):
                s = setup(opt, "Huawei", f"SUN2000-{kw}K-MAP0")
                self.assertEqual((s.rule.minimum, s.rule.maximum, s.rule.p_string_w), (6, 35, 12000))
                self.assertEqual(checks(s, module(), 6)["mlpe_count"].level, "ok")
        s = setup("SUN2000-450W-P2", "Huawei", "SUN2000-5KTL-L1")
        self.assertEqual(checks(s, module(cells=60), 4)["mlpe_count"].level, "ok")
        for opt in ("SUN2000-450W-P2", "SUN2000-600W-P"):
            l1 = setup(opt, "Huawei", "SUN2000-5KTL-L1")
            for cells in (0, 108, 120):
                self.assertEqual(checks(l1, module(cells=cells), 3)["mlpe_count"].level, "fail")
                self.assertEqual(checks(l1, module(cells=cells), 4)["mlpe_count"].level, "warn")
        self.assertEqual(setup("SUN2000-600W-PA0", "Huawei", "SUN2000-10K-MAP0-BE").rule.maximum, 35)
        self.assertEqual(setup("SUN2000-600W-PA0", "Huawei", "SUN5000-6K-LB0").rule.maximum, 20)
        m5 = "SUN2000-23KTL-M5"
        self.assertEqual(setup("SUN2000-600W-P", "Huawei", m5).rule.state, rules.UNKNOWN)
        self.assertEqual(setup("MERC-1100W-P", "Huawei", m5).rule.state, rules.OK)
        mg = setup("MERC-1300W-P", "Huawei", "SUN5000-150K-MG0")
        self.assertEqual(mg.rule.state, rules.UNKNOWN)  # 2024 table only, no transfer of the 2025 module limits
        self.assertEqual((mg.rule.minimum, mg.rule.maximum, mg.rule.p_string_w), (12, 20, 20000))
        self.assertEqual(setup("MERC-1300W-P", "Huawei", "SUN5000-150KTL-MG0").rule.maximum, 0)
        for name in ("SUN5000-150KTL-MG0", "SUN2000-20K-MB0"):
            s = setup("MERC-1300W-P", "Huawei", name)
            self.assertEqual(s.rule.state, rules.UNKNOWN)
            self.assertEqual(mlpe.length_range(s, module(), -10, (5, 20)), (0, 0))

    def test_picker_and_engine_share_module_limits(self):
        for maker, model, inv, watts, k, level, state in (
            ("Huawei", "MERC-1100W-P", "SUN2000-20KTL-M5", 620, 1, "fail", compat.NOT_OK),
            ("Huawei", "MERC-1300W-P", "SUN2000-20KTL-M5", 705, 2, "ok", compat.OK),
            ("Huawei", "MERC-1300W-P", "SUN2000-20KTL-M5", 716, 1, "ok", compat.OK),
            ("Huawei", "SUN2000-600W-P", "SUN2000-6K-MAP0", 610, 1, "fail", compat.NOT_OK),
            ("Huawei", "SUN2000-450W-P2", "SUN2000-6K-MAP0", 451, 1, "fail", compat.NOT_OK),
            ("Huawei", "SUN2000-450W-P2", "SUN2000-6K-MAP0", 450, 1, "ok", compat.OK),
            ("Sungrow", "SP600S", "SG10RT-P2", 650, 1, "warn", compat.UNKNOWN),
            ("Tigo", "TS4-A-2F (versione 20 A Isc)", "STP 20-50", 520, 1, "fail", compat.NOT_OK),
        ):
            with self.subTest(model=model, watts=watts):
                name = "SMA" if maker == "Tigo" else maker
                s = setup(model, maker, inv, inverter_maker=name)
                spec = dict(pmax=watts, voc=49, vmp=41, imp=watts / 41, isc=watts / 41 + 0.6, beta_voc=-0.25)
                seen = compat.check("optimizers", s.record, dict(module=spec, t_min=-10,
                                    inverter=dict(manufacturer=name, model=inv)))
                self.assertEqual((seen.state, seen.per_unit), (state, k if state == compat.OK else 0), seen)
                found = {c.key: c.level for c in mlpe.module_checks(s, module(**spec), k, -10)}
                self.assertEqual(found["mlpe_power"], level)

    def test_missing_ratings_never_make_a_match(self):
        s = setup("MERC-1100W-P", "Huawei", "SUN2000-20KTL-M5")
        ctx = dict(inverter=dict(manufacturer="Huawei", model=s.inverter), t_min=-10,
                   module=dict(pmax=450, voc=43, vmp=36, imp=12.5, isc=13, beta_voc=-0.25))
        for key in ("max_module_power_w", "max_input_isc_a", "max_input_voltage_v", "max_input_power_w"):
            rec = {k: v for k, v in s.record.items() if k != key}
            self.assertEqual(compat.check("optimizers", rec, ctx).state, compat.UNKNOWN, key)
            self.assertEqual(mlpe.length_range(mlpe.for_optimizer(rec, ctx["inverter"]), module(), -10, (4, 20)), (0, 0))
        self.assertEqual(compat.check("optimizers", s.record, dict(ctx, module={"pmax": 450})).state, compat.UNKNOWN)
        incomplete = mlpe.module_checks(s, module(isc=None), 1, -10)
        self.assertTrue(any(c.level == "warn" and not c.ok for c in incomplete))
        self.assertNotIn("mlpe_isc", {c.key for c in incomplete})
        for model in ("TS4-A-F", "TS4-A-2F"):
            self.assertIsNone(rules.family(dict(manufacturer="Tigo", model=model + " (versione 15 A Isc)")))

    def test_sungrow_design_table_does_not_authorize_partial_use(self):
        first = SimpleNamespace(mppt=1, optimized=("module",))
        second = SimpleNamespace(mppt=2, optimized=())
        for size in ("3.0", "4.0", "7.0", "10"):
            s = setup("SP600S", "Sungrow", f"SG{size}RT-P2")
            self.assertTrue(s.rule.consult)
            self.assertEqual(s.rule.state, rules.UNKNOWN)
            self.assertEqual(mlpe.deployment_checks(s, [first, second])[0].level, "warn" if size == "10" else "fail")
            self.assertEqual(mlpe.deployment_checks(s, [first, SimpleNamespace(mppt=1, optimized=())])[0].level, "fail")
            self.assertEqual(checks(s, module(), 5)["mlpe_count"].level, "fail")
            self.assertEqual(checks(s, module(), 35)["mlpe_output"].level, "warn")
