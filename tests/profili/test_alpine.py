"""Boundary checks and changes of legal scope, independent of the UI language."""

import unittest

from meridiana.core.rules.profiles.alpine import COUNTRIES
from meridiana.core.rules.profiles.national import Limit


_AT, _DE, _CH = (next(country for country in COUNTRIES if country.id == code)
                 for code in ("at", "de", "ch"))


def _limits(country, answers):
    return {f.key for f in country.visible(answers) if isinstance(f, Limit)}


def _decisions(country, answers):
    return [i.level for i in country.findings(answers) if i.level in ("fail", "ok")]


class ViennaTest(unittest.TestCase):
    roof = dict(at_law="wien", at_case="g34", at_extent=40, at_wall="measure", at_axis=1,
                at_boundary="measure", at_plot=1, at_access="yes", at_landing=3,
                at_cover="a2", at_arrays="many", at_openings="yes", at_arrays_a2=1, at_openings_a2=1)

    def test_roof_measures_and_firefighter_landing(self):
        for case in ("g34", "g5", "large"):
            answers = dict(self.roof, at_case=case)
            with self.subTest(case=case):
                self.assertEqual(_decisions(_AT, answers), ["ok"] * 6)
                for key, value in (("at_extent", 40.01), ("at_axis", 0.99), ("at_plot", 0.99),
                                   ("at_landing", 2.99), ("at_arrays_a2", 0.99), ("at_openings_a2", 0.99)):
                    self.assertEqual(_decisions(_AT, {**answers, key: value}).count("fail"), 1, key)

    def test_non_a2_replaces_both_gaps_but_not_wall_or_boundary(self):
        answers = dict(self.roof, at_cover="other", at_arrays_other=1.99, at_openings_other=2)
        self.assertEqual(_decisions(_AT, answers).count("ok"), 5)
        self.assertEqual(_decisions(_AT, answers).count("fail"), 1)
        answers.update(at_arrays_other=2, at_openings_other=1.99)
        self.assertEqual(_decisions(_AT, answers)[-2:], ["ok", "fail"])
        answers.update(at_cover="")
        self.assertEqual(_limits(_AT, answers), {"at_extent", "at_axis", "at_plot", "at_landing"})
        known = _AT.findings(dict(answers, at_cover="other"))
        self.assertEqual([i.level for i in _AT.findings(answers) if i not in known], ["warn"])

    def test_equivalent_protection_is_local_to_each_reference(self):
        answers = dict(self.roof, at_wall="equiv", at_access="no", at_arrays="one", at_openings="no")
        self.assertEqual(_limits(_AT, answers), {"at_extent", "at_plot"})
        answers.update(at_wall="measure", at_boundary="equiv")
        self.assertEqual(_limits(_AT, answers), {"at_extent", "at_axis"})
        answers.update(at_wall="none")
        self.assertEqual(_limits(_AT, answers), {"at_extent"})

    def test_pending_case_other_land_and_out_of_scope_roofs(self):
        for change in (dict(at_law="prior"), dict(at_law="other"), dict(at_law=""),
                       dict(at_case="small"), dict(at_case="other"), dict(at_case="wall")):
            answers = {**self.roof, **change}
            with self.subTest(change=change):
                self.assertFalse(_limits(_AT, answers))
                self.assertFalse(_decisions(_AT, answers))
                self.assertTrue(any(i.level == "warn" for i in _AT.findings(answers)))

    def test_industrial_facade_has_its_own_array_spacing(self):
        answers = dict(self.roof, at_case="factory", at_facade_arrays="many",
                       at_facade_extent=40, at_facade_gap=2)
        self.assertEqual(_decisions(_AT, answers), ["ok", "ok"])
        answers.update(at_facade_extent=40.01, at_facade_gap=1.99)
        self.assertEqual(_decisions(_AT, answers), ["fail", "fail"])
        answers.update(at_facade_arrays="one")
        self.assertEqual(_limits(_AT, answers), {"at_facade_extent"})

    def test_fire_penetration_depends_on_class_and_special_conditions(self):
        def requirements(case, choice):
            items = _AT.findings(dict(self.roof, at_case=case, at_penetration=choice))
            return [i.level for i in items if "3.13.2-3" in i.source]

        self.assertFalse(requirements("g34", "no"))
        self.assertEqual(requirements("g34", "yes"), ["warn"])
        self.assertEqual(requirements("g5", "no"), ["warn"])
        self.assertFalse(requirements("large", "yes"))

    def test_type_a_and_microgeneration_are_not_interchangeable(self):
        mini = dict(at_tor="current", at_capacity="mini")
        self.assertTrue(any("LFSM-O" in i.text for i in _AT.findings(mini)))
        for change in (dict(at_tor="other"), dict(at_capacity="a"), dict(at_capacity="higher")):
            self.assertFalse(any("LFSM-O" in i.text for i in _AT.findings({**mini, **change})))


class BavariaTest(unittest.TestCase):
    roof = dict(de_law="by", de_site="roof", de_wall="exposed", de_clearance=0.5)

    def test_distance_is_from_an_exposed_wall_only(self):
        self.assertEqual(_decisions(_DE, self.roof), ["ok"])
        self.assertEqual(_decisions(_DE, dict(self.roof, de_site="both", de_clearance=0.49)), ["fail"])
        for change in (dict(de_wall="protected"), dict(de_wall="none"), dict(de_site="wall"),
                       dict(de_law="other"), dict(de_law=""), dict(de_wall="")):
            self.assertFalse(_limits(_DE, {**self.roof, **change}), change)

    def test_zero_is_a_measurement_and_missing_distance_is_a_warning(self):
        self.assertEqual(_decisions(_DE, dict(self.roof, de_clearance=0)), ["fail"])
        complete = _DE.findings(self.roof)
        for missing in (-1, None):
            answers = dict(self.roof, de_clearance=missing)
            delta = [i.level for i in _DE.findings(answers) if i not in complete]
            self.assertEqual(delta, ["warn"])

    def test_facade_class_and_two_storey_exceptions(self):
        def warnings(case):
            answers = dict(self.roof, de_site="wall", de_facade=case)
            return {i.text for i in _DE.findings(answers) if i.level == "warn" and "Art. 26" in i.source}

        self.assertLess(warnings("low"), warnings("three"))
        self.assertLess(warnings("three"), warnings("short"))
        self.assertLess(warnings("short"), warnings("tall"))

    def test_apparent_power_selects_evidence_only(self):
        answers = dict(de_grid="rated", de_sum="high")
        high = _DE.findings(answers)
        reduced = _DE.findings(dict(answers, de_grid="reduced"))
        self.assertEqual([i.level for i in reduced if i not in high], ["warn"])
        self.assertNotEqual(high, _DE.findings(dict(answers, de_sum="low")))
        self.assertFalse(_decisions(_DE, answers))
        self.assertEqual(_DE.findings(dict(answers, de_grid="other")), _DE.findings({"de_grid": "other"}))


class SwissTest(unittest.TestCase):
    roof = dict(ch_roof="integrated", ch_hazard="normal", ch_base="fuel", ch_area="large",
                ch_division="rf1", ch_cell=1200, ch_barrier=0.5, ch_surface="rf1", ch_films=1.5)

    def test_vkf_details_are_advisory_even_at_the_boundaries(self):
        exact = _CH.findings(self.roof)
        self.assertFalse(_decisions(_CH, self.roof))
        for key, outside in (("ch_cell", 1200.01), ("ch_barrier", 0.49), ("ch_films", 1.51)):
            with self.subTest(key=key):
                issues = _CH.findings({**self.roof, key: outside})
                self.assertEqual([i.level for i in issues if i not in exact], ["warn"])
                self.assertEqual([i.level for i in exact if i not in issues], ["info"])

    def test_area_substrate_and_construction_gate_cavity_measurements(self):
        for change in (dict(ch_base="rf1"), dict(ch_base="none"), dict(ch_area="small"),
                       dict(ch_area="mixed"), dict(ch_division="other"), dict(ch_division="")):
            self.assertEqual(_limits(_CH, {**self.roof, **change}), {"ch_films"}, change)
        self.assertFalse(_limits(_CH, dict(self.roof, ch_roof="mounted")))
        self.assertEqual(_limits(_CH, dict(self.roof, ch_surface="other")), {"ch_cell", "ch_barrier"})

    def test_fire_hazard_room_without_substrate(self):
        risk = dict(self.roof, ch_base="none", ch_hazard="risk")
        with_base = _CH.findings(dict(risk, ch_base="rf1"))
        self.assertEqual([i.level for i in _CH.findings(risk) if i not in with_base], ["warn"])

    def test_interim_category_one_distinguishes_height_and_edge_protection(self):
        medium = dict(ch_facade="current", ch_category="mid", ch_glass="standard",
                      ch_mid_glass=4, ch_high_glass=4, ch_frame=1.5, ch_reduced_glass=1.6)
        high = dict(medium, ch_category="high")
        self.assertEqual(_limits(_CH, medium), {"ch_mid_glass"})
        self.assertEqual(_limits(_CH, high), {"ch_high_glass"})
        for answers, key, minimum in ((medium, "ch_mid_glass", 4), (high, "ch_high_glass", 6),
                                      (dict(high, ch_glass="reduced"), "ch_reduced_glass", 1.6),
                                      (dict(medium, ch_glass="reduced"), "ch_frame", 1.5)):
            with self.subTest(key=key):
                exact = _CH.findings({**answers, key: minimum})
                thin = _CH.findings({**answers, key: minimum - 0.01})
                self.assertEqual([i.level for i in thin if i not in exact], ["warn"])
                self.assertEqual([i.level for i in exact if i not in thin], ["info"])
        for change in (dict(ch_glass="other"), dict(ch_facade="other"), dict(ch_category="low"),
                       dict(ch_category="two"), dict(ch_category="mixed"), dict(ch_category="other")):
            self.assertFalse(_limits(_CH, {**medium, **change}), change)

    def test_superseded_guidance_and_future_tariff_ignore_stale_answers(self):
        current = dict(ch_facade="current", ch_category="two", ch_export="quarter", ch_minimum="under")
        future = dict(ch_facade="other", ch_export="interval")
        self.assertNotEqual(_CH.findings(current), _CH.findings(future))
        self.assertEqual(_CH.findings({**current, **future}), _CH.findings(future))

    def test_ne7_settings_follow_the_declared_power_band(self):
        for code, annex in (("a", "E.1"), ("b", "E.2")):
            findings = _CH.findings({"ch_ne7": code})
            self.assertTrue(any(annex in i.text and i.level == "warn" for i in findings))
