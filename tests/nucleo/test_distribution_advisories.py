from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import distribution_advisories as advisories
from tools.distribution_inventory import sha256


def document(channel):
    file = advisories.binary_name(channel, "v0.2.2")
    return {"schema": 1, "channel": channel, "architecture": "x86_64", "ecosystem": "PyPI",
            "source_sha": "a" * 40, "artifact": {"name": file, "sha256": "b" * 64},
            "distributions": [{"name": "pypdf", "version": "6.21.4"}, {"name": "anthropic", "version": "2.3.0"}],
            "policy_issues": [], "native": {"advisory_coverage": "not-matched", "paths": ["libtest.so"]}}


class AdvisoryRefresh(unittest.TestCase):
    def test_a_new_advisory_changes_the_outcome_for_the_same_inventory(self):
        installed = [document("windows"), document("flatpak")]
        original = deepcopy(installed)
        called = []

        def no_alert(name, version):
            called.append((name, version))
            return []

        cleared = advisories.scan(installed, no_alert)
        self.assertEqual(called, [("anthropic", "2.3.0"), ("pypdf", "6.21.4")])
        self.assertEqual(advisories.result_code(cleared), 0)
        self.assertEqual(cleared["native_coverage"][0]["paths"], 1)
        self.assertEqual(cleared["native_coverage"][0]["advisory_coverage"], "not-matched")

        def newly_listed(name, version):
            if (name, version) == ("pypdf", "6.21.4"):
                return [{"id": "synthetic-advisory", "severity": "medium"}]
            return []

        alerted = advisories.scan(installed, newly_listed)
        self.assertEqual(advisories.result_code(alerted), 1)
        self.assertEqual(alerted["matches"][0]["channels"], ["flatpak", "windows"])
        self.assertEqual(installed, original)

    def test_api_error_is_incomplete_and_other_matches_are_kept(self):
        def lookup(name, version):
            if name == "anthropic":
                raise advisories.QueryError("API unavailable")
            return [{"id": "synthetic-advisory", "severity": "medium"}]

        report = advisories.scan([document("windows")], lookup)
        self.assertEqual(advisories.result_code(report), 2)
        self.assertEqual(report["failures"][0]["name"], "anthropic")
        self.assertEqual(report["matches"][0]["version"], "6.21.4")

    def test_release_sidecar_is_bound_to_the_approved_digest_and_binary(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "meridiana-windows-inventory.json"
            record = document("windows")
            path.write_text(json.dumps(record), encoding="utf-8")
            name = record["artifact"]["name"]
            assets = {path.name: {"digest": "sha256:" + sha256(path)}, name: {"digest": "sha256:" + "b" * 64}}
            self.assertEqual(advisories.release_inventory(path, "windows", "a" * 40, name, assets), record)
            with self.assertRaisesRegex(ValueError, "source revision"):
                advisories.release_inventory(path, "windows", "c" * 40, name, assets)
            assets[name]["digest"] = "sha256:" + "d" * 64
            with self.assertRaisesRegex(ValueError, "published binary"):
                advisories.release_inventory(path, "windows", "a" * 40, name, assets)
            path.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "sidecar"):
                advisories.release_inventory(path, "windows", "a" * 40, name, assets)

    def test_no_release_is_an_incomplete_review_even_without_advisories(self):
        def fetch(*args):
            self.assertEqual(args, ("api", "--paginate", "--slurp", "repos/example/app/releases?per_page=100"))
            return "[[]]"

        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "receipt.json"
            args = ["advisories", "--released", "example/app", "--output", str(output)]
            stream = io.StringIO()
            with patch.object(advisories, "github", side_effect=fetch), patch("sys.argv", args), redirect_stdout(stream):
                self.assertEqual(advisories.main(), 2)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "incomplete")
            self.assertEqual(report["distinct_pairs"], 0)
            self.assertEqual([failure["channel"] for failure in report["source_failures"]], ["windows", "flatpak"])
            self.assertIn("windows: no stable release", stream.getvalue())
            self.assertIn("flatpak: no stable release", stream.getvalue())

    def test_missing_sidecar_of_newest_windows_installer_does_not_reuse_old_release(self):
        windows = [{"tag_name": tag, "published_at": date, "draft": False, "prerelease": False, "assets": assets}
                   for tag, date, assets in (
                       ("v0.2.1", "2026-11-22", [{"name": "meridiana-setup-v0.2.1-windows-x64.exe"},
                                                  {"name": "meridiana-windows-inventory.json"}]),
                       ("v0.2.2", "2026-11-26", [{"name": "meridiana-setup-v0.2.2-windows-x64.exe"}]),
                   )]

        def fetch(*args):
            self.assertIn("--slurp", args)
            return json.dumps([windows])

        sources, failures = advisories.released("example/app", fetch)
        self.assertEqual(sources, [])
        self.assertEqual(failures[0], {"channel": "windows", "error": "latest binary (v0.2.2) has no "
                                                                      "meridiana-windows-inventory.json"})
