"""Regulatory boundaries and stale declarations for the three building profiles."""
import unittest
from unittest.mock import patch

from meridiana.core.rules.profiles.iberia import COUNTRIES
from meridiana.core.rules.profiles.national import Limit


ES, PT, FR = COUNTRIES
INDUSTRY = dict(es_roof="new", es_exemption="apply", es_span="over", es_area="large")
SCIE = dict(pt_scope="main", pt_building="current", pt_access="except")
ICPE = dict(fr_area="main", fr_icpe="in", fr_date="current", fr_mount="roof", fr_wall="yes")


def limits(country, values):
    return {f.key for f in country.visible(values) if isinstance(f, Limit)}


def messages(country, values, level="warn"):
    with patch("meridiana.core.rules.profiles.national._", lambda text: text):
        return [i.text for i in country.findings(values) if i.level == level]


class BuildingProfiles(unittest.TestCase):
    def boundary(self, country, values, key, accepted, rejected):
        self.assertIn(key, limits(country, values))
        for value, level in zip((accepted, rejected), ("ok", "fail"), strict=True):
            with self.subTest(key=key, value=value):
                self.assertEqual(len(messages(country, {**values, key: value}, level)), 1)

    def test_grouping_is_independent_of_perimeter_and_roof_layer(self):
        self.boundary(ES, INDUSTRY, "es_group", 45, 45.01)
        self.boundary(ES, INDUSTRY, "es_gap", 1.2, 1.19)
        self.boundary(ES, INDUSTRY, "es_perimeter", 1, 0.99)
        self.boundary(ES, INDUSTRY, "es_cover", 1, 0.99)
        self.assertEqual(limits(ES, dict(INDUSTRY, es_span="within")), {"es_perimeter", "es_cover"})
        self.assertEqual(limits(ES, dict(INDUSTRY, es_area="small")), {"es_gap", "es_group", "es_cover"})

    def test_suppression_does_not_remove_compartment_or_emergency_review(self):
        for option in ("waiver", "review", ""):
            values = dict(INDUSTRY, es_exemption=option, es_gap=0)
            self.assertFalse(limits(ES, values))
            self.assertIn("compartment", " ".join(messages(ES, values)))
        for scope in ("legacy", "other", ""):
            self.assertFalse(limits(ES, dict(INDUSTRY, es_roof=scope)))
        self.assertIn("es_cover", limits(ES, dict(INDUSTRY, es_roof="change")))

    def test_facade_base_is_conditional_on_height_coverage_and_access(self):
        base = dict(es_facade="over", es_height="mid", es_base="yes")
        self.boundary(ES, base, "es_base_height", 3.5, 3.49)
        for change in (dict(es_height="high"), dict(es_base="no"), dict(es_facade="within")):
            self.assertFalse(limits(ES, base | change))
        for height, grade in (("low", "D-s3,d0"), ("mid", "C-s3,d0"), ("high", "B-s3,d0")):
            self.assertIn(grade, " ".join(messages(ES, dict(base, es_height=height))))

    def test_compensation_power_is_not_an_export_limit(self):
        self.boundary(ES, {"es_mode": "comp"}, "es_power", 100, 100.01)
        for mode in ("zero", "export", "shared", "collective", "other"):
            self.assertFalse(limits(ES, dict(es_mode=mode, es_power=150)))
        self.assertIn("zero-export", " ".join(messages(ES, {"es_mode": "zero"})))

    def test_collective_zero_export_requires_allocation_instead_of_a_producer_contract(self):
        notes = " ".join(messages(ES, {"es_mode": "collective"}))
        self.assertIn("agreement among all consumers", notes)
        self.assertIn("zero-export", notes)
        self.assertIn("billing period", notes)
        self.assertNotIn("15 kW", notes)
        self.assertNotIn("renewable supply", notes)

    def test_tax_indicator_is_advisory_and_has_an_alternative(self):
        self.assertFalse(limits(ES, dict(es_tax="class", es_reduction=10)))
        for value, level in ((29.99, "warn"), (30, "info")):
            values = dict(es_tax="energy", es_reduction=value)
            self.assertIn("Certified reduction", " ".join(messages(ES, values, level)))
            self.assertFalse(messages(ES, values, "fail") + messages(ES, values, "ok"))

    def test_access_exception_does_not_cancel_terrace_or_guard_rules(self):
        tall = dict(SCIE, pt_roof="tall", pt_terrace="yes")
        self.boundary(PT, tall, "pt_occupied", 50, 50.01)
        self.assertIn("accessible terrace", " ".join(messages(PT, dict(tall, pt_terrace="no"))))
        roof = dict(SCIE, pt_roof="slope", pt_fixings="yes")
        self.boundary(PT, roof, "pt_guard", 0.6, 0.59)
        self.boundary(PT, roof, "pt_opening", 0.12, 0.13)
        self.assertEqual(limits(PT, dict(roof, pt_fixings="no")), {"pt_guard"})
        self.assertFalse(limits(PT, dict(roof, pt_roof="other")))
        self.assertFalse(limits(PT, dict(roof, pt_building="earlier")))

    def test_upac_procedure_is_separate_from_building_date(self):
        values = dict(pt_scope="main", pt_case="new", pt_building="earlier")
        for power, evidence in (("micro", "injection"), ("notify", "notification receipt"),
                                ("register", "operating certificate"), ("license", "licences")):
            self.assertIn(evidence, " ".join(messages(PT, dict(values, pt_power=power))))
        injection = " ".join(messages(PT, dict(values, pt_power="inject")))
        self.assertIn("notification receipt", injection)
        self.assertNotIn("installer", injection)
        self.assertNotIn("prior control exemption", injection)
        old = dict(values, pt_case="review", pt_power="micro")
        self.assertNotIn("prior control exemption", " ".join(messages(PT, old)))

    def test_eredes_needs_both_ratings_for_exemption(self):
        values = dict(pt_scope="main", pt_grid="eredes", pt_installed="below", pt_connection="within")
        self.assertIn("protection exemption", " ".join(messages(PT, values)))
        for change in (dict(pt_installed="high"), dict(pt_connection="over")):
            notes = " ".join(messages(PT, values | change))
            self.assertIn("Provide interconnection protection", notes)
            self.assertNotIn("protection exemption", notes)
        for change in (dict(pt_connection=""), dict(pt_installed=""), dict(pt_grid="other")):
            self.assertNotIn("protection exemption", " ".join(messages(PT, values | change)))

    def test_territories_never_inherit_stale_mainland_values(self):
        for country, values in ((PT, dict(SCIE, pt_scope="other", pt_roof="slope", pt_guard=0)),
                                (FR, dict(ICPE, fr_area="other", fr_panels=6))):
            self.assertEqual(len(country.visible(values)), 1)
            self.assertEqual([i.level for i in country.findings(values)], ["warn"])

    def test_rei_is_strict_and_cable_exception_never_covers_panels(self):
        ordinary = dict(ICPE, fr_cable="normal")
        self.boundary(FR, ordinary, "fr_panels", 5.01, 5)
        self.boundary(FR, ordinary, "fr_cables", 5.01, 5)
        wrapped = dict(ICPE, fr_cable="wrap")
        self.assertEqual(limits(FR, wrapped), {"fr_panels", "fr_hours", "fr_wrap"})
        self.boundary(FR, wrapped, "fr_panels", 5.01, 5)
        self.boundary(FR, wrapped, "fr_hours", 2, 1.99)
        self.boundary(FR, wrapped, "fr_wrap", 5, 4.99)

    def test_safety_devices_and_all_pole_cutoff_start_in_september_2022(self):
        values = dict(ICPE, fr_device="yes")
        self.boundary(FR, values, "fr_strip", 1, 0.99)
        self.boundary(FR, values, "fr_path", 1, 0.99)
        self.assertIn("all-pole", " ".join(messages(FR, values)))
        prior = dict(values, fr_date="prior")
        self.assertEqual(limits(FR, prior), {"fr_panels"})
        self.assertNotIn("all-pole", " ".join(messages(FR, prior)))
        for date in ("old", "early", ""):
            self.assertFalse(limits(FR, dict(values, fr_date=date)))

    def test_facade_clearance_needs_identified_fire_risk_and_conductors_above_vents(self):
        values = dict(ICPE, fr_mount="facade", fr_smoke="yes", fr_risk="yes")
        self.boundary(FR, values, "fr_vertical", 2, 1.99)
        for change in (dict(fr_risk="no"), dict(fr_risk=""), dict(fr_smoke="no"),
                       dict(fr_icpe="excluded"), dict(fr_icpe="other")):
            self.assertFalse(limits(FR, values | change))
        both = dict(values, fr_mount="both")
        self.assertIn("B_ROOF(t3)", " ".join(messages(FR, both)))
        self.assertNotIn("B_ROOF(t3)", " ".join(messages(FR, dict(both, fr_risk="no"))))

    def test_connection_and_purchase_dates_are_independent_of_icpe(self):
        values = dict(fr_area="main", fr_icpe="other", fr_s21="current", fr_grid="mv")
        current = " ".join(messages(FR, values))
        self.assertIn("50549-2", current)
        self.assertIn("single metering point", current)
        earlier = " ".join(messages(FR, dict(values, fr_grid="lv", fr_s21="prior")))
        self.assertIn("50549-1", earlier)
        self.assertNotIn("single metering point", earlier)
        self.assertNotIn("100 kWp", " ".join(messages(FR, dict(values, fr_s21="legacy"))))

    def test_missing_or_unresolved_measurements_never_pass(self):
        for country, values in ((ES, dict(INDUSTRY, es_gap=-1)), (PT, dict(SCIE, pt_roof="slope")),
                                (FR, dict(ICPE, fr_panels=-1))):
            self.assertTrue(messages(country, values))
            self.assertFalse(messages(country, values, "ok") + messages(country, values, "fail"))
