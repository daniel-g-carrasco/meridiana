"""OneBuilding service tests with a synthetic catalog and archives."""
import os
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock, patch
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

import _setup  # noqa: F401

from meridiana.app import epw_online
from meridiana.core.compute.context import Cancelled
from meridiana.core.energy import meteo

ORIGIN = "https://climate.onebuilding.org"
INDEX = ORIGIN + "/sources/Region6_Europe_TMYx_EPW_Processing_locations.kml"
PATH = "/WMO_Region_6_Europe/ITA_Italy/LZ_Lazio/"
SITE = (41.89, 12.49)
OLDER = "ITA_LZ_Test.Near.123456_TMYx.2009-2023"
NEWER = "ITA_LZ_Test.Near.123456_TMYx.2011-2025"
ARCHIVE = ORIGIN + PATH + NEWER + ".zip"


def station(stem, lat=41.9, lon=12.49):
    return ORIGIN + PATH + stem + ".zip", lat, lon


def index(*entries):
    rows = "".join(
        f"<Placemark><description>URL {escape(url)}</description>"
        f"<Point><coordinates>{lon},{lat},20</coordinates></Point></Placemark>"
        for url, lat, lon in entries
    )
    return f'<kml xmlns="http://earth.google.com/kml/2.1"><Document>{rows}</Document></kml>'.encode()


def archive(*members):
    target = BytesIO()
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as zipped:
        for name, content in members:
            zipped.writestr(name, content)
    return target.getvalue()


class OnlineEPW(unittest.TestCase):
    def setUp(self):
        cache = tempfile.TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.cache = Path(cache.name)
        self.checkpoint = Mock()
        self.catalog = index(station(OLDER), station(NEWER), station("ITA_LZ_Test.Far.234567_TMYx.2012-2026", 42))
        self.zipped = archive((NEWER + ".epw", b"test EPW"), (NEWER + ".stat", b"unused"))
        self.fetch = self.enterContext(patch.object(epw_online.weather, "download_bytes", side_effect=self.respond))
        self.parse = self.enterContext(patch.object(epw_online.epw, "parse", side_effect=self.parsed))

    def respond(self, url, limit, checkpoint, timeout=60):
        self.assertIs(checkpoint, self.checkpoint)
        self.assertLessEqual(timeout, 60)
        if url == INDEX:
            self.assertLessEqual(len(self.catalog), limit)
            return self.catalog
        self.assertEqual(url, ARCHIVE)
        self.assertLessEqual(len(self.zipped), limit)
        return self.zipped

    def parsed(self, content, lat, lon):
        self.assertEqual(content, b"test EPW")
        return {"meta": {"site": [lat, lon], "station_id": "123456",
                         "inputs": {"location": {"latitude": 41.9, "longitude": 12.49}}}}

    def download(self, site=SITE):
        return epw_online.download(*site, self.cache, self.checkpoint)

    def test_public_station_codes_are_shown_without_echoing_file_text(self):
        raw = self.parsed(b"test EPW", *SITE)
        raw["meta"].update(version=meteo.EPW_VERSION, station_id="", provider="OneBuilding",
                           catalog_station="ABC012", period=[2011, 2025])
        source = meteo._tmy_source(raw["meta"]).label
        self.assertIn("EPW OneBuilding TMYx ABC012", source)
        self.assertEqual(source.count("EPW"), 1)
        raw["meta"]["catalog_station"] = "private information"
        self.assertNotIn("private", meteo._tmy_source(raw["meta"]).label)
        raw["meta"].update(provider="", catalog_station="ABC012")
        self.assertNotIn("ABC012", meteo._tmy_source(raw["meta"]).label)

    def test_selects_nearest_station_and_latest_named_period(self):
        raw = self.download()
        self.parse.assert_called_once_with(b"test EPW", *SITE)
        self.assertEqual(raw["meta"]["provider"], "OneBuilding")
        self.assertEqual(raw["meta"]["catalog_station"], "123456")
        self.assertEqual(raw["meta"]["period"], [2011, 2025])
        self.assertEqual([call.args[0] for call in self.fetch.call_args_list], [INDEX, ARCHIVE])

    def test_caches_public_index_and_refreshes_when_old(self):
        self.download()
        self.fetch.reset_mock()
        self.download((41.895, 12.49))
        self.assertEqual([call.args[0] for call in self.fetch.call_args_list], [ARCHIVE])
        files = [path for path in self.cache.rglob("*") if path.is_file()]
        self.assertEqual(len(files), 1)
        self.assertNotIn(str(SITE[0]), files[0].read_text())
        os.utime(files[0], (1, 1))
        self.fetch.reset_mock()
        self.download()
        self.assertEqual([call.args[0] for call in self.fetch.call_args_list], [INDEX, ARCHIVE])

    def test_no_download_outside_coverage_or_with_an_unverified_period(self):
        self.catalog = index(station("ITA_LZ_Test.Undated.123456_TMYx"),
                             station("ITA_LZ_Test.Inverted.123456_TMYx.2025-2011"),
                             station(NEWER, 42.2))
        with self.assertRaisesRegex(meteo.MeteoError, "within 30 km"):
            self.download()
        self.assertEqual([call.args[0] for call in self.fetch.call_args_list], [INDEX])

    def test_rejects_untrusted_catalog_links(self):
        good = station(NEWER)[0]
        self.catalog = index(
            (good.replace(ORIGIN, ORIGIN + ".example"), *SITE),
            (good.replace("https:", "http:"), *SITE),
            (good.removeprefix(ORIGIN), *SITE),
            (good.replace(PATH, PATH + "../"), *SITE),
            (good.replace(PATH, PATH + "%2e%2e/"), *SITE),
            (good.replace("WMO_Region_6_Europe", "other"), *SITE),
            (good + "?site=private", *SITE),
            (good + "#fragment", *SITE),
            station(NEWER, 42.2),
        )
        with self.assertRaisesRegex(meteo.MeteoError, "within 30 km"):
            self.download()
        self.assertEqual([call.args[0] for call in self.fetch.call_args_list], [INDEX])

    def test_rejects_bad_members_and_decompressed_size_before_parsing(self):
        cases = (
            b"not a zip",
            archive(("../" + NEWER + ".epw", b"test EPW")),
            archive((OLDER + ".epw", b"test EPW")),
            archive((NEWER + ".epw", b"test EPW"), (OLDER + ".epw", b"test EPW")),
            archive((NEWER + ".epw", b"x" * (epw_online.epw.MAX_BYTES + 1))),
        )
        for payload in cases:
            with self.subTest(payload_size=len(payload)):
                self.zipped = payload
                with self.assertRaisesRegex(meteo.MeteoError, "valid OneBuilding EPW"):
                    self.download()
        self.parse.assert_not_called()

    def test_checks_epw_identity_and_both_distances(self):
        for station_id, lat in (("555555", 41.90), ("123456", 41.96), ("123456", 42.3)):
            with self.subTest(station_id=station_id, lat=lat):
                raw = self.parsed(b"test EPW", *SITE)
                raw["meta"]["station_id"] = station_id
                raw["meta"]["inputs"]["location"]["latitude"] = lat
                self.parse.side_effect = None
                self.parse.return_value = raw
                with self.assertRaisesRegex(meteo.MeteoError, "valid OneBuilding EPW"):
                    self.download()

    def test_checks_site_distance_after_reading_epw(self):
        self.catalog = index(station(NEWER, 42.155))
        raw = self.parsed(b"test EPW", *SITE)
        raw["meta"]["inputs"]["location"]["latitude"] = 42.17
        self.parse.side_effect = None
        self.parse.return_value = raw
        with self.assertRaisesRegex(meteo.MeteoError, "valid OneBuilding EPW"):
            self.download()
        self.parse.assert_called_once()

    def test_replaces_network_error_with_safe_translatable_message(self):
        self.fetch.side_effect = meteo.MeteoError("private URL")
        with self.assertRaisesRegex(meteo.MeteoError, "^The OneBuilding service is unavailable or did not return a usable file\\.$"):
            self.download()

    def test_cancelled_propagates_from_network_and_checkpoint(self):
        self.fetch.side_effect = Cancelled
        with self.assertRaises(Cancelled):
            self.download()
        self.fetch.reset_mock()
        self.checkpoint.side_effect = Cancelled
        with self.assertRaises(Cancelled):
            self.download()
        self.fetch.assert_not_called()

    def test_rejects_xml_with_doctype(self):
        self.catalog = b"<!DOCTYPE kml []>" + self.catalog
        with self.assertRaisesRegex(meteo.MeteoError, "OneBuilding station catalog is invalid"):
            self.download()
        self.assertEqual([call.args[0] for call in self.fetch.call_args_list], [INDEX])
