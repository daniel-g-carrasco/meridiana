"""Exercise the territorial, documentary and measurement branches."""

import unittest

from meridiana.core.rules.profiles.channel import COUNTRIES
from meridiana.i18n import _


GB, BE, NL = COUNTRIES


def keys(country, **values):
    return {field.key for field in country.visible(values)}


def warnings(country, **values):
    return {item.source for item in country.findings(values) if item.level == "warn"}


class ChannelProfiles(unittest.TestCase):
    def check_limit(self, country, answers, key, examples):
        field = next(field for field in country.visible(answers) if field.key == key)
        for value, expected in examples:
            with self.subTest(key=key, value=value):
                items = country.findings({**answers, key: value})
                self.assertEqual([item.level for item in items if _(field.label) in item.text], [expected])

    def test_uk_jurisdictions_and_stored_answers(self):
        answers = dict(gb_grid="public", gb_location="wall", gb_route="single", gb_seg="candidate")
        self.assertIn("gb_wall", keys(GB, gb_nation="eng", **answers))
        for nation in ("wal", "sco"):
            active = keys(GB, gb_nation=nation, **answers)
            self.assertNotIn("gb_wall", active)
            self.assertTrue({"gb_route", "gb_seg"} <= active)
        for nation in ("ni", ""):
            values = dict(answers, gb_nation=nation, gb_wall="relevant")
            self.assertTrue(keys(GB, **values).isdisjoint({"gb_route", "gb_seg", "gb_wall", "gb_rc"}))
            self.assertFalse(any(item.source.startswith(("Ofgem", "ENA ", "England ADB"))
                                 for item in GB.findings(values)))
        self.assertNotIn("gb_seg", keys(GB, gb_nation="eng", gb_grid="other"))

    def test_insurer_guidance_only(self):
        roof = dict(gb_location="roof", gb_scope="covered")
        for scope in ("home", "integrated", "other", ""):
            active = keys(GB, gb_location="roof", gb_scope=scope, gb_rc="normal")
            self.assertTrue(active.isdisjoint({"gb_rc", "gb_standard_gap", "gb_reduced_gap"}))
        self.check_limit(GB, dict(roof, gb_rc="normal"), "gb_standard_gap", [(2.49, "warn"), (2.5, "info")])
        for case in ("low", "town"):
            self.check_limit(GB, dict(roof, gb_rc=case), "gb_reduced_gap", [(1.19, "warn"), (1.2, "info")])
        self.assertTrue(keys(GB, gb_rc="other", **roof).isdisjoint({"gb_standard_gap", "gb_reduced_gap"}))

    def test_rand_scope_and_equivalent_solution(self):
        project = dict(be_region="fl", be_location="roof", be_zone="rand", be_store="x",
                       be_fields="many", be_features="present", be_cross="over")
        for change in ({"be_region": "wa"}, {"be_region": "bru"}, {"be_location": "wall"},
                       {"be_zone": "other"}, {"be_store": "equiv"}, {"be_store": "other"}, {"be_store": ""}):
            active = keys(BE, **(project | change))
            self.assertTrue(active.isdisjoint({"be_edge", "be_gap", "be_clear", "be_side", "be_cover"}))
        for field in ("be_edge", "be_clear", "be_cover"):
            self.check_limit(BE, project, field, [(1.99, "fail"), (2, "ok")])
        self.check_limit(BE, project, "be_gap", [(2.49, "fail"), (2.5, "ok")])
        self.check_limit(BE, project, "be_side", [(40, "ok"), (40.01, "fail")])
        single = dict(project, be_fields="one", be_features="none", be_store="yz")
        self.assertTrue(keys(BE, **single).isdisjoint({"be_gap", "be_clear", "be_cover"}))
        self.assertIn("Brandweer", " ".join(warnings(BE, **project)))
        self.assertNotIn("Brandweer", " ".join(warnings(BE, **single, be_edge=2, be_side=40)))

    def test_domestic_disconnection_and_earthing(self):
        home = dict(be_rgie="home", be_grid="public")
        self.check_limit(BE, home, "be_trip", [(-1, "warn"), (4.99, "ok"), (5, "fail")])
        self.assertNotIn("be_trip", keys(BE, be_rgie="other", be_grid="public"))
        self.assertNotIn("be_trip", keys(BE, be_rgie="home", be_grid="other"))
        self.check_limit(BE, dict(home, be_frame="protected"), "be_protected", [(2.49, "fail"), (2.5, "ok")])
        self.check_limit(BE, dict(home, be_frame="bare"), "be_unprotected", [(3.99, "fail"), (4, "ok")])
        self.assertTrue(keys(BE, **home, be_frame="excluded").isdisjoint({"be_protected", "be_unprotected"}))

    def test_relay_exemption_and_small_installation_are_distinct(self):
        for case, exemption, warning in (("small", "no", False), ("under", "all", False),
                                         ("under", "no", True), ("under", "", True), ("over", "all", True)):
            values = dict(be_grid="public", be_c10=case, be_exception=exemption)
            self.assertEqual("be_exception" in keys(BE, **values), case == "under")
            self.assertEqual("Synergrid" in " ".join(warnings(BE, **values)), warning)

    def test_walloon_extension(self):
        values = dict(be_grid="public", be_region="wa", be_compensation="modified")
        self.assertIn("be_increase", keys(BE, **values))
        for change in ({"be_region": "fl"}, {"be_region": "bru"}, {"be_compensation": "other"}):
            self.assertNotIn("be_increase", keys(BE, **(values | change)))
        self.assertIn("CWaPE", " ".join(warnings(BE, **values, be_increase="above")))
        self.assertNotIn("CWaPE", " ".join(warnings(BE, **values, be_increase="within")))

    def test_dutch_firebreaks_are_advisory_and_roof_specific(self):
        row = dict(nl_territory="eu", nl_location="roof", nl_roof="row", nl_objects="present")
        self.check_limit(NL, row, "nl_row", [(0.49, "warn"), (0.5, "info")])
        self.check_limit(NL, row, "nl_object_gap", [(0.99, "warn"), (1, "info")])
        wide = dict(row, nl_roof="wide", nl_breaks="yes")
        self.check_limit(NL, wide, "nl_side", [(40, "info"), (40.01, "warn")])
        self.check_limit(NL, wide, "nl_cross", [(1.99, "warn"), (2, "info")])
        narrow = dict(wide, nl_roof="narrow")
        self.check_limit(NL, narrow, "nl_strip", [(0.99, "warn"), (1, "info")])
        self.assertNotIn("nl_cross", keys(NL, **narrow))
        self.assertNotIn("nl_cross", keys(NL, **dict(wide, nl_breaks="no")))
        self.assertTrue(keys(NL, **dict(wide, nl_location="wall")).isdisjoint({"nl_strip", "nl_cross", "nl_object_gap"}))

    def test_dutch_floor_requires_period_and_combined_contract(self):
        case = dict(nl_territory="eu", nl_grid="small", nl_period="floor", nl_contract="same")
        self.check_limit(NL, case, "nl_share", [(-1, "warn"), (49.99, "fail"), (50, "ok")])
        for change in ({"nl_period": "net"}, {"nl_period": "later"}, {"nl_period": ""},
                       {"nl_contract": "split"}, {"nl_contract": "review"}, {"nl_grid": "other"},
                       {"nl_grid": "off"}, {"nl_territory": "other"}, {"nl_territory": ""}):
            values = dict(case | change, nl_share=0)
            self.assertNotIn("nl_share", keys(NL, **values))
            self.assertFalse(any(item.level in ("ok", "fail") for item in NL.findings(values)))
