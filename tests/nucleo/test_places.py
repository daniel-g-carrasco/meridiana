"""Local place suggestions: the official municipalities and the sites of recent projects, never a network service."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import _setup  # noqa: F401
from _fixtures import capannone_rho

from meridiana.core.model import model
from meridiana.app.maps import places


class Municipalities(unittest.TestCase):
    def test_all_the_current_istat_municipalities_have_a_verified_local_point(self):
        found = places.municipalities()
        self.assertEqual(len(found), 7894)
        rho = next(p for p in found if p.name == "Rho")
        self.assertEqual((rho.code, rho.province, rho.region), ("015182", "Milano", "Lombardia"))
        self.assertAlmostEqual(rho.lat, 45.53178, places=6)
        self.assertAlmostEqual(rho.lon, 9.046984, places=6)
        self.assertIn("Castegnero Nanto", {p.name for p in found})

    def test_search_is_offline_case_and_accent_insensitive_and_says_its_source(self):
        found = places.municipalities()
        self.assertEqual(places.search("aglie", found)[0].name, "Agliè")
        rho = places.search("rho", found)[0]
        self.assertEqual((rho.name, rho.source), ("Rho", "ISTAT"))
        self.assertEqual(places.search("r", found), [])


    def test_full_exact_results_do_not_require_fuzzy_matching(self):
        first = places.PlaceSuggestion("Pavia", "", "", 45.1, 9.1, source="project")
        second = places.PlaceSuggestion("Pavia", "", "", 45.2, 9.2)
        typo = places.PlaceSuggestion("Pavla", "", "", 45.3, 9.3)
        with patch.object(places, "SequenceMatcher", wraps=places.SequenceMatcher) as matcher:
            self.assertEqual(places.search("Pavia", [typo, second, first, first], limit=2), [first, second])
            matcher.assert_not_called()

    def test_fuzzy_results_fill_slots_left_after_deduplicating_exact_matches(self):
        exact = places.PlaceSuggestion("Pavia", "", "", 45.1, 9.1)
        typo = places.PlaceSuggestion("Pavla", "", "", 45.3, 9.3)
        self.assertEqual(places.search("Pavia", [typo, exact, exact], limit=2), [exact, typo])

class RecentProjects(unittest.TestCase):
    def test_a_recent_project_suggests_its_site_and_a_damaged_one_does_not_stop_the_others(self):
        folder = Path(tempfile.mkdtemp())
        good = folder / "shed.meridiana"
        project = capannone_rho()
        project.save(good)
        bad = folder / "bad.meridiana"
        bad.write_text("not JSON", encoding="utf-8")
        found = places.recent([str(bad), str(good), str(folder / "missing.meridiana")])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].name, project.site.address)
        self.assertEqual(places.search(project.name, found)[0], found[0])
        self.assertEqual(found[0].source, "project")
        self.assertEqual((found[0].lat, found[0].lon), (project.site.lat, project.site.lon))
        self.assertEqual(json.loads(good.read_text(encoding="utf-8"))["format"], model.FORMAT)


if __name__ == "__main__":
    unittest.main()
