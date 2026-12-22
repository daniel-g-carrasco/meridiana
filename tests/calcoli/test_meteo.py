"""The weather of the site from PVGIS 5.3, read from its answers recorded once (tests/calcoli/riferimenti, with
their README) through pvlib's own parser: the typical year, the far horizon, the second opinion PVcalc, and
the errors (the 400 of a point at sea, a 403, an answer cut short, a column missing). When PVGIS 5.3 does not
answer: the typical year and the horizon from PVGIS 6, turned into what the rest of Meridiana reads (8760 hours
of 1990 in UTC, the diffuse from the global and the direct, the sun half an hour after the time stamp), with the
source said. No network: the answers of PVGIS 6 are made up here."""

import gzip
import json
import os
import threading
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import _setup
import numpy as np
import pandas as pd
import requests

from meridiana.core.compute.context import Cancelled
from meridiana.app import weather as weather_api
from meridiana.core.energy import meteo

REF = _setup.REFERENCES


def recorded(name: str) -> bytes:
    data = (REF / name).read_bytes()
    return gzip.decompress(data) if name.endswith(".gz") else data


def answer(body: bytes, status: int = 200, url: str = "") -> requests.Response:
    """A requests.Response as the network gives it: its status, its bytes, JSON."""
    r = requests.Response()
    r.status_code, r._content, r.url = status, body, url
    r.reason = {200: "OK", 400: "BAD REQUEST", 403: "Forbidden"}.get(status, "")
    r.headers["Content-Type"] = "application/json" if body[:1] in (b"{", b"[") else "text/html"
    r._content_consumed = True
    r.encoding = "utf-8"
    return r


class WeatherFiles(unittest.TestCase):
    def test_epw_download_never_follows_a_redirect_or_passes_the_size_limit(self):
        url = "https://climate.onebuilding.org/sources/Stations.kml"
        for response in (answer(b"1234"), answer(b"zip", 302), answer(b"zip", url="https://example.invalid")):
            with mock.patch.object(requests, "get", return_value=response) as get:
                with self.assertRaises(meteo.MeteoError) as error:
                    weather_api.download_bytes(url, 3, lambda: None)
                self.assertNotIn(url, str(error.exception))
                self.assertFalse(get.call_args.kwargs["allow_redirects"])
        with mock.patch.object(requests, "get", return_value=answer(b"zip")):
            self.assertEqual(weather_api.download_bytes(url, 3, lambda: None), b"zip")
        with mock.patch.object(requests, "get") as get:
            with self.assertRaises(Cancelled):
                weather_api.download_bytes(url, 3, mock.Mock(side_effect=Cancelled))
            get.assert_not_called()


class PVGIS53(unittest.TestCase):
    """The answers of PVGIS 5.3 of 24/10/2026 for Rho (MI), as recorded."""

    def setUp(self):
        self.cache = Path(tempfile.mkdtemp())
        self.asked = []

    def network(self, *bodies):
        """requests.get answering with these, in turn, and noting what was asked."""
        queue = list(bodies)

        def get(url, params=None, **kwargs):
            self.asked.append((url, dict(params or {})))
            return queue.pop(0)
        return mock.patch.object(requests, "get", side_effect=get)

    def test_the_typical_year_of_rho_is_read_as_pvgis_wrote_it(self):
        raw = json.loads(recorded("pvgis53-tmy-rho.json.gz"))
        with self.network(answer(recorded("pvgis53-tmy-rho.json.gz"))):
            m = weather_api.typical_year(45.5226, 9.03, self.cache)
        url, params = self.asked[0]
        self.assertEqual(url, meteo.PVGIS_URL + "tmy")
        self.assertEqual(params, {"lat": 45.5226, "lon": 9.03, "outputformat": "json", "usehorizon": 0})
        self.assertEqual(len(m.data), 8760)
        self.assertEqual(m.data.index[0], pd.Timestamp("1990-01-01 00:00", tz="UTC"))
        self.assertEqual((m.elevation, m.time_offset_h), (151.0, 0.1767))
        self.assertEqual(m.source.label, "PVGIS 5.3, typical year from PVGIS-SARAH3 + ERA5, 2005-2023")
        rows = raw["outputs"]["tmy_hourly"]
        self.assertAlmostEqual(m.summary["ghi_kwh_m2"], sum(r["G(h)"] for r in rows) / 1000, places=6)   # 1449,8
        self.assertAlmostEqual(m.summary["t_mean"], 13.0708, places=4)
        for hour in (0, 12, 4000, 8759):                    # PVGIS's columns under pvlib's names, hour by hour
            r = rows[hour]
            self.assertEqual([m.data.ghi.iloc[hour], m.data.dni.iloc[hour], m.data.dhi.iloc[hour],
                              m.data.temp_air.iloc[hour], m.data.wind_speed.iloc[hour], m.data.pressure.iloc[hour],
                              m.data.relative_humidity.iloc[hour]],
                             [r["G(h)"], r["Gb(n)"], r["Gd(h)"], r["T2m"], r["WS10m"], r["SP"], r["RH"]])
        with self.network():                                 # from the cache: nothing asked
            again = weather_api.typical_year(45.5226, 9.03, self.cache)
        self.assertEqual(len(self.asked), 1)
        self.assertEqual(again.source.label, m.source.label)
        self.assertTrue((again.data == m.data).all().all())

    def test_the_horizon_of_rho_comes_from_the_terrain_model_with_north_at_zero(self):
        with self.network(answer(recorded("pvgis53-printhorizon-rho.json"))):
            h = weather_api.horizon(45.5226, 9.03, self.cache)
        self.assertEqual(self.asked[0][0], meteo.PVGIS_URL + "printhorizon")
        self.assertIn("PVGIS 5.3, horizon from the terrain model", h.source.label)
        self.assertEqual(len(h.azimuth), 48)                 # 49 directions, North written twice
        # PVGIS counts from the South (A = -180 is North); Meridiana from the North, clockwise
        self.assertAlmostEqual(float(h.at(0.0)), 1.5)        # A = -180
        self.assertAlmostEqual(float(h.at(30.0)), 1.9)       # A = -150, the highest: the Alps to the NNE
        self.assertAlmostEqual(float(h.at(180.0)), 0.8)      # A = 0, the South
        self.assertAlmostEqual(float(h.at(26.25)), (1.1 + 1.9) / 2)    # between 22,5 and 30 degrees, interpolated
        self.assertGreater(h.diffuse_factor(15.0, 180.0), 0.99)        # a horizon this low hides little sky

    def test_a_damaged_horizon_profile_speaks_italian(self):
        from meridiana import i18n
        path = meteo._cache_file(self.cache, "horizon", 45.5226, 9.03)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"fetched": "2026-10-25", "azimuth": [0.0], "elevation": [1.0]}), encoding="utf-8")
        before = i18n._translation
        self.addCleanup(lambda: setattr(i18n, "_translation", before))
        i18n.setup("it")
        with self.assertRaises(meteo.MeteoError) as caught:
            weather_api.horizon(45.5226, 9.03, self.cache, network=False)
        self.assertEqual(str(caught.exception), "profilo dell'orizzonte danneggiato")

    def test_http_status_is_kept_but_server_text_and_url_are_private(self):
        with self.network(answer(recorded("pvgis53-tmy-mare-400.json"), 400, "https://private.invalid"),
                          answer(b"private details", 503)):
            with self.assertRaises(meteo.FetchError) as caught:
                weather_api.typical_year(40.0, -30.0, self.cache)
        self.assertEqual(caught.exception.attempts, (("5.3", "HTTP 400"), ("6", "HTTP 503")))
        self.assertNotIn("Location over the sea", str(caught.exception))
        self.assertNotIn("private", str(caught.exception))

    def test_redirects_are_classified_from_headers_without_following_or_reading_them(self):
        jrc = "https://joint-research-centre.ec.europa.eu/temporary-unavailability-services_en"
        for status, location, maintenance in (
            (301, jrc, True), (302, jrc, True), (307, jrc, True),
            (302, jrc + "/other", False),
            (307, jrc.replace(".europa.eu", ".europa.eu.example.invalid"), False),
        ):
            with self.subTest(status=status, location=location):
                def send(_adapter, request, *, location=location, status=status, **_kwargs):
                    if request.url.startswith((meteo.PVGIS_URL, meteo.PVGIS6_URL)):
                        response = answer(b"", status, request.url)
                        response.headers["Location"] = location
                        response.request = request
                        response.raw = mock.Mock(spec=["read", "close", "release_conn"])
                        response.raw.read.return_value = b""
                        response._content = False
                        response._content_consumed = False
                        self.addCleanup(response.raw.read.assert_not_called)
                        return response
                    response = answer(b"<html>Unusable</html>", 200, request.url)
                    response.request = request
                    return response

                with mock.patch.object(requests.adapters.HTTPAdapter, "send", autospec=True, side_effect=send) as sent:
                    with self.assertRaises(meteo.FetchError) as caught:
                        weather_api.typical_year(45.5226, 9.03, self.cache)
                expected = (("5.3", "maintenance"), ("6", "maintenance")) if maintenance else (("5.3", f"HTTP {status}"),)
                self.assertEqual(caught.exception.attempts, expected)
                self.assertEqual(sent.call_count, len(expected))
                self.assertNotIn(location, str(caught.exception))

    def test_only_trusted_maintenance_html_is_classified_before_decoding(self):
        api = meteo.PVGIS_URL + "tmy"
        jrc = "https://joint-research-centre.ec.europa.eu/temporary-unavailability-services_en"
        maintenance = (b"<!doctype html><html><title>Temporary unavailability of services</title>"
                       b"<body>Joint Research Centre. private server details</body></html>")
        for final, content_type, body, status, reason in (
            (jrc, "text/html; charset=utf-8", maintenance, 200, "maintenance"),
            (api, "text/html", maintenance, 503, "maintenance"),
            (jrc + "-other", "text/html", maintenance, 200, "response"),
            (jrc, "text/html", b"<html>Unrelated page</html>", 200, "response"),
            (api, "text/html", b"<html><!-- Temporary unavailability of services -->Wrong</html>", 200, "response"),
            (api, "text/html", b"<html><![malformed[Temporary unavailability of services]]></html>", 200, "response"),
            (api, "application/json", maintenance, 200, "response"),
            (api, "text/html", b'{"value": 1}', 200, "response"),
            (api, "application/json", b"private server details", 200, "response"),
            ("https://example.invalid", "application/json", b'{"value": 1}', 200, "response"),
        ):
            with self.subTest(final=final, content_type=content_type, status=status, body=body[:20]):
                response = answer(body, status, final)
                response.headers["Content-Type"] = content_type
                with (mock.patch.object(requests, "get", return_value=response),
                      mock.patch.object(weather_api.json, "loads", side_effect=AssertionError("premature JSON decode")),
                      self.assertRaises(meteo.FetchError) as caught):
                    fetch = lambda: weather_api._get_json(api, {}, 5)
                    weather_api._download(fetch, fetch, lambda: None)
                self.assertEqual(caught.exception.attempts, (("5.3", reason), ("6", reason)))
                self.assertNotIn("private", str(caught.exception))

    def test_revocation_during_stream_closes_the_response_without_fallback(self):
        revoked = False
        response = answer(b"{}", 200)
        response.raw = mock.Mock()
        response._content_consumed = False

        def checkpoint():
            if revoked:
                raise Cancelled

        def chunks(chunk_size):
            nonlocal revoked
            revoked = True
            yield b"{}"
            self.fail("read continued after revocation")

        with (mock.patch.object(response, "iter_content", side_effect=chunks),
              mock.patch.object(requests, "get", return_value=response) as get):
            with self.assertRaises(Cancelled):
                weather_api.typical_year(45.5226, 9.03, self.cache, checkpoint=checkpoint)
        get.assert_called_once()
        self.assertFalse(get.call_args.kwargs["allow_redirects"])
        self.assertTrue(get.call_args.kwargs["stream"])
        self.assertEqual(get.call_args.kwargs["timeout"], (10.0, 10.0))
        response.raw.close.assert_called_once()
        self.assertFalse(meteo.cached(45.5226, 9.03, self.cache))

    def test_an_answer_cut_short_or_without_a_column_is_said_and_not_kept(self):
        raw = json.loads(recorded("pvgis53-tmy-rho.json.gz"))
        short = {**raw, "outputs": {**raw["outputs"], "tmy_hourly": raw["outputs"]["tmy_hourly"][:100]}}
        without = {**raw, "outputs": {**raw["outputs"], "tmy_hourly": [
            {k: v for k, v in r.items() if k != "Gd(h)"} for r in raw["outputs"]["tmy_hourly"]]}}
        for broken in (short, without):
            with self.network(answer(json.dumps(broken).encode()), answer(b"{}", 503)):
                with self.assertRaises(meteo.FetchError) as caught:
                    weather_api.typical_year(45.5226, 9.03, self.cache)
                self.assertEqual(caught.exception.attempts, (("5.3", "response"), ("6", "HTTP 503")))
                self.assertFalse(meteo.cached(45.5226, 9.03, self.cache))


    def test_corrupt_cache_offline_never_requests_weather_or_horizon(self):
        for kind, fetch in (("tmy", weather_api.typical_year), ("horizon", weather_api.horizon)):
            path = meteo._cache_file(self.cache, kind, 45.5226, 9.03)
            path.parent.mkdir(exist_ok=True)
            path.write_text("{", encoding="utf-8")
            with self.network(), self.assertRaises(meteo.MeteoError):
                fetch(45.5226, 9.03, self.cache, network=False)
        self.assertEqual(self.asked, [])

    def test_network_errors_have_safe_distinct_codes(self):
        import socket

        for error, code in (
            (requests.ConnectionError(socket.gaierror("private DNS name")), "dns"),
            (requests.ConnectionError("private host"), "connection"),
            (requests.exceptions.ProxyError("private proxy"), "proxy"),
            (requests.exceptions.SSLError("private certificate"), "tls"),
            (requests.Timeout("private URL"), "timeout"),
        ):
            with self.subTest(code=code), mock.patch.object(requests, "get", side_effect=error):
                with self.assertRaises(meteo.FetchError) as caught:
                    weather_api.typical_year(45.5226, 9.03, self.cache)
                self.assertEqual(caught.exception.attempts, (("5.3", code), ("6", code)))
                self.assertNotIn("private", str(caught.exception))

    def test_the_second_opinion_is_pvgis_s_own_estimate_and_stays_in_the_cache(self):
        with self.network(answer(recorded("pvgis53-pvcalc-rho.json"))):
            e = weather_api.pvcalc(45.5226, 9.03, 10.0, 15.0, 0.0, 14.0, self.cache)
        url, _params = self.asked[0]
        self.assertTrue(url.startswith(meteo.PVGIS_URL + "PVcalc?lat=45.52260&lon=9.03000&peakpower=10.000&loss=14.00"))
        self.assertIn("pvtechchoice=crystSi2025", url)
        self.assertAlmostEqual(e.yearly_kwh, 13220.71, places=2)
        self.assertEqual(len(e.monthly_kwh), 12)
        self.assertAlmostEqual(e.monthly_kwh[6], 1742.24, places=2)               # July
        self.assertAlmostEqual(sum(e.monthly_kwh), e.yearly_kwh, delta=1.0)
        self.assertIn("PVGIS 5.3 PVcalc (PVGIS-SARAH3), system losses 14%", e.source.label)
        with self.network():                                 # the cache, and no network needed for it
            again = weather_api.pvcalc(45.5226, 9.03, 10.0, 15.0, 0.0, 14.0, self.cache, network=False)
        self.assertEqual((again.yearly_kwh, len(self.asked)), (e.yearly_kwh, 1))

    def test_the_second_opinion_refused_or_strange_is_said(self):
        with self.assertRaises(meteo.MeteoError) as caught:
            weather_api.pvcalc(45.5226, 9.03, 10.0, 15.0, 0.0, 14.0, self.cache, network=False)
        self.assertIn("not in the cache yet", str(caught.exception))
        with self.network(answer(b"This url is blocked", 403)), self.assertRaises(meteo.MeteoError) as caught:
            weather_api.pvcalc(45.5226, 9.03, 10.0, 15.0, 0.0, 14.0, self.cache)
        self.assertIn("403", str(caught.exception))
        strange = json.loads(recorded("pvgis53-pvcalc-rho.json"))
        del strange["outputs"]["totals"]
        with self.network(answer(json.dumps(strange).encode())), self.assertRaises(meteo.MeteoError) as caught:
            weather_api.pvcalc(45.5226, 9.03, 10.0, 15.0, 0.0, 14.0, self.cache)
        self.assertEqual(caught.exception.attempts, (("5.3", "response"),))


class SlowResponse(unittest.TestCase):
    def test_revocation_during_connect_prevents_sending_the_request(self):
        revoked = False

        def checkpoint():
            if revoked:
                raise Cancelled

        adapter = weather_api._checked_adapter(checkpoint)
        self.addCleanup(adapter.close)
        managers = (adapter.poolmanager, adapter.proxy_manager_for("https://127.0.0.1:8080"))
        for manager in managers:
            for scheme, pool in manager.pool_classes_by_scheme.items():
                with self.subTest(manager=type(manager).__name__, scheme=scheme):
                    revoked = False
                    connection = pool.ConnectionCls("127.0.0.1")
                    wire = mock.Mock(spec=["sendall"])

                    def connect(connection=connection, wire=wire):
                        nonlocal revoked
                        connection.sock = wire
                        revoked = True

                    connection.connect = connect
                    with self.assertRaises(Cancelled):
                        connection.send(b"GET /?lat=12&lon=34 HTTP/1.1\r\n\r\n")
                    wire.sendall.assert_not_called()

    def test_cancellation_and_deadline_interrupt_a_trickling_http_response(self):
        for cancel, chunked in ((True, False), (False, False), (True, True), (False, True)):
            with self.subTest(cancel=cancel, chunked=chunked):
                self._check_trickle(cancel, chunked)

    def test_cancellation_and_deadline_interrupt_trickling_headers(self):
        for cancel in (True, False):
            with self.subTest(cancel=cancel):
                self._check_trickle(cancel, False, slow_headers=True)

    def _check_trickle(self, cancel, chunked, *, slow_headers=False):
        started, stop, milestone_sent = threading.Event(), threading.Event(), threading.Event()
        payload = json.dumps({"value": "".join(map(chr, range(65, 123)))}).encode()
        wire = gzip.compress(payload) if chunked else payload
        milestone = len(wire)
        if slow_headers:
            headers = (b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n"
                       + f"Content-Length: {len(payload)}\r\n\r\n".encode())
            wire = headers + payload
            milestone = len(headers)

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1" if chunked else "HTTP/1.0"

            def log_message(self, _format, *_args):
                return

            def do_GET(self):
                if not slow_headers:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    if chunked:
                        self.send_header("Transfer-Encoding", "chunked")
                        self.send_header("Content-Encoding", "gzip")
                    else:
                        self.send_header("Content-Length", str(len(wire)))
                    self.end_headers()
                try:
                    if chunked:
                        self.wfile.write(f"{len(wire):x}\r\n".encode())
                    for i, byte in enumerate(wire):
                        if i == milestone - 1:
                            milestone_sent.set()
                        self.wfile.write(bytes([byte]))
                        if i == 2:
                            started.set()
                        if stop.wait(0.02):
                            return
                    if chunked:
                        self.wfile.write(b"\r\n0\r\n\r\n")
                except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
                    return
                finally:
                    self.close_connection = True

        def checkpoint():
            if cancel and started.is_set():
                raise Cancelled

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            runner = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
            runner.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/local"
                with (mock.patch.dict(os.environ, {"no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"}),
                      self.assertRaises(Cancelled if cancel else requests.Timeout)):
                    weather_api._get_json(url, {}, 3 if cancel else 0.35, checkpoint=checkpoint)
                self.assertTrue(started.is_set())
                self.assertFalse(milestone_sent.is_set(), "the fetch waited for the trickling headers or body")
            finally:
                stop.set()
                server.shutdown()
                runner.join()


def v6_answer(lat=45.5, lon=9.2):
    """A PVGIS 6 typical year as the service gives it: months from different years, one of them a leap
    February with its 29th, a few hours missing."""
    years = {1: 2015, 2: 2020, 3: 2019, 4: 2021, 5: 2017, 6: 2022, 7: 2020, 8: 2016, 9: 2022, 10: 2014, 11: 2022,
             12: 2019}
    stamps = []
    for month, year in years.items():
        start = pd.Timestamp(year=year, month=month, day=1)
        stamps += list(pd.date_range(start, start + pd.offsets.MonthEnd(1) + pd.Timedelta(hours=23), freq="h"))
    index = pd.DatetimeIndex(stamps)
    hours = index.hour.to_numpy() + 0.5
    day = np.clip(np.sin((hours - 6.0) / 12.0 * np.pi), 0.0, None)
    ghi = 700.0 * day
    dni = 600.0 * day
    ghi[100:103] = np.nan
    values = {"mean_global_horizontal_irradiance": ghi, "mean_direct_normal_irradiance": dni,
              "mean_dry_bulb_temperature": np.full(len(index), 12.0), "mean_wind_velocity": np.full(len(index), 2.0),
              "mean_surface_pressure": np.full(len(index), 101000.0),
              "mean_relative_humidity": np.full(len(index), 70.0)}
    times = [t.strftime("%Y-%m-%d %H:%M:%S") for t in index]
    tmy = {k: {"time": times, "values": [None if np.isnan(v) else float(v) for v in vals]} for k, vals in values.items()}
    return {"source_years": {pd.Timestamp(2000, m, 1).strftime("%B"): y for m, y in years.items()},
            "typical_meteorological_year": tmy}


def fake_get(url, params, timeout, *, checkpoint=None):
    if url.startswith(meteo.PVGIS_URL):
        raise requests.HTTPError(response=answer(b"This url is blocked", 403))
    if url.endswith("typical-meteorological-year"):
        return v6_answer()
    if url.endswith("topography/elevation"):
        return {"latitude": 0.79, "longitude": 0.16, "elevation": 140.0}
    if url.endswith("topography/horizon-profile"):
        return {"horizon_profile": {"azimuth": [0.0, 90.0, 180.0, 270.0], "horizon_height": [1.0, 2.0, 3.0, 2.0]}}
    raise AssertionError(url)


class PVGIS6(unittest.TestCase):
    def setUp(self):
        self.cache = Path(tempfile.mkdtemp())

    def test_the_typical_year_comes_from_pvgis_6_when_5_3_does_not_answer(self):
        with mock.patch.object(weather_api, "_get_json", side_effect=fake_get):
            m = weather_api.typical_year(45.5, 9.2, self.cache)
        self.assertEqual(len(m.data), 8760)
        self.assertEqual(m.data.index[0], pd.Timestamp("1990-01-01 00:00", tz="UTC"))
        self.assertEqual(m.time_offset_h, 0.5)                   # the mean of the hour after the stamp
        self.assertEqual(m.elevation, 140.0)
        self.assertIn("PVGIS 6 (beta)", m.source.label)
        self.assertIn("2014-2022", m.source.label)
        d = m.data
        self.assertFalse(d.isna().any().any())                   # the missing hours filled
        self.assertTrue((d.dhi <= d.ghi + 1e-9).all())
        self.assertTrue((d.dhi >= 0).all())
        self.assertGreater(d.dhi.sum(), 0)
        again = weather_api.typical_year(45.5, 9.2, self.cache)       # from the cache, the same source
        self.assertEqual(again.source.label, m.source.label)

    def test_when_neither_answers_both_are_said(self):
        with mock.patch.object(weather_api, "_get_json", side_effect=requests.ConnectionError("no network")):
            with self.assertRaises(meteo.MeteoError) as caught:
                weather_api.typical_year(45.5, 9.2, self.cache)
        self.assertIn("PVGIS 5.3", str(caught.exception))
        self.assertIn("PVGIS 6", str(caught.exception))

    def test_the_horizon_comes_from_pvgis_6_too(self):
        with mock.patch.object(weather_api, "_get_json", side_effect=fake_get):
            h = weather_api.horizon(45.5, 9.2, self.cache)
        self.assertIn("PVGIS 6 (beta)", h.source.label)
        self.assertAlmostEqual(float(h.at(180.0)), 3.0)


if __name__ == "__main__":
    unittest.main()
