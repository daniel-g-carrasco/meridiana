import tempfile
import unittest
from pathlib import Path

from tools import distribution_inventory as inventory


def distribution(site, name, version):
    meta = site / f"{name.replace('-', '_')}-{version}.dist-info" / "METADATA"
    meta.parent.mkdir(parents=True)
    meta.write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n\n", encoding="utf-8")
    return meta


class PackageInventory(unittest.TestCase):
    def test_flatpak_uses_the_extracted_metadata_and_same_site_modules(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "metadata").write_text(
                f"[Application]\nname={inventory.APP}\nruntime=org.kde.Platform/x86_64/6.11\n", encoding="utf-8")
            site = root / "files/lib/python3.13/site-packages"
            stale = distribution(site, "opentelemetry-api", "1.45.1")
            distribution(site, "pypdf", "6.21.4")
            distribution(site, "anthropic", "2.3.0")
            for relative, content in (("pypdf/_version.py", '__version__ = "6.21.4"'),
                                      ("opentelemetry/trace/__init__.py", ""),
                                      ("opentelemetry/version/__init__.py", '__version__ = "1.45.1"'),
                                      ("anthropic/_client.py", "")):
                file = site / relative
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(content, encoding="utf-8")
            packages, native = inventory.flatpak(root, "x86_64")
            self.assertEqual(inventory.policy(packages), ["opentelemetry-api 1.45.1 is below 1.45.2"])
            self.assertEqual(native["external_runtime"], "org.kde.Platform/x86_64/6.11")
            stale.rename(stale.with_name("OLD-METADATA"))
            distribution(site, "opentelemetry-api", "1.45.2")
            with self.assertRaisesRegex(ValueError, "opentelemetry-api.*version"):
                inventory.flatpak(root, "x86_64")
            (site / "opentelemetry/version/__init__.py").write_text('__version__ = "1.45.2"', encoding="utf-8")
            packages, _ = inventory.flatpak(root, "x86_64")
            self.assertEqual(inventory.policy(packages), [])
            (site / "anthropic/_client.py").unlink()
            with self.assertRaisesRegex(ValueError, "anthropic/_client"):
                inventory.flatpak(root, "x86_64")

    def test_windows_reads_the_code_version_and_rejects_different_metadata(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            distribution(root / "_internal", "opentelemetry-api", "1.45.2")
            code = compile('__version__ = "6.21.2"', "pypdf/_version.py", "exec")
            names = {"pypdf._version", "anthropic._client", "opentelemetry.trace"}
            versions = inventory.windows_versions(root, names, lambda name: code)
            packages = [{"name": name, "version": version} for name, version in versions.items()]
            self.assertEqual(inventory.policy(packages), ["pypdf 6.21.2 is below 6.21.4"])
            newer = compile('__version__ = "6.21.4"', "pypdf/_version.py", "exec")
            versions = inventory.windows_versions(root, names, lambda name: newer)
            self.assertEqual(versions, {"pypdf": "6.21.4", "opentelemetry-api": "1.45.2"})
            with self.assertRaisesRegex(ValueError, "opentelemetry.trace"):
                inventory.windows_versions(root, names - {"opentelemetry.trace"}, lambda name: newer)
