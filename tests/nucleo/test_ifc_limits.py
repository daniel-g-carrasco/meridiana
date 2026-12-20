import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from meridiana_ifc import archive, bcf, ifc_scan


class Limits(unittest.TestCase):
    def test_ambiguous_names_and_bounded_directory(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        path = folder / "test.ifczip"
        with zipfile.ZipFile(path, "w") as out:
            out.writestr("a.ifc", b"one")
            out.writestr("A.IFC", b"two")
        with patch.object(archive, "MAX_MEMBERS", 1), self.assertRaisesRegex(ValueError, "limits"):
            archive.unpack(path, folder, lambda: None)
        with patch.object(archive, "MAX_MEMBERS", 2), self.assertRaisesRegex(ValueError, "Ambiguous"):
            archive.unpack(path, folder, lambda: None)
        self.assertFalse((folder / "model.ifc").exists())

    def test_exact_member_and_directory_limits_preserve_the_validated_order(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        path = folder / "test.ifczip"
        with zipfile.ZipFile(path, "w") as out:
            out.writestr("first.ifc", b"one")
            out.writestr("second.ifc", b"two")
        with zipfile.ZipFile(path) as source:
            size = sum(46 + len(member.filename) for member in source.infolist())
        with patch.object(archive, "MAX_INDEX", size - 1), self.assertRaisesRegex(ValueError, "limits"):
            archive.unpack(path, folder, lambda: None)
        with self.assertRaisesRegex(ValueError, "size limit"):
            archive.unpack(path, folder, lambda: None, limit=2)
        with patch("shutil.disk_usage") as usage, self.assertRaisesRegex(ValueError, "space"):
            usage.return_value.free = archive.ARCHIVE_RESERVE_BYTES + 2
            archive.unpack(path, folder, lambda: None)
        self.assertFalse((folder / "model.ifc").exists())
        with patch.object(archive, "MAX_INDEX", size):
            output = archive.unpack(path, folder, lambda: None, limit=3)
        self.assertEqual(output.read_bytes(), b"one")

    def test_xml_and_step_limits(self):
        with patch.object(bcf, "MAX_XML_DEPTH", 2):
            bcf._xml(b"<a><b/></a>", "a")
            with self.assertRaises(ValueError):
                bcf._xml(b"<a><b><c/></b></a>", "a")
        path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "record.ifc"
        path.write_bytes(b"0123456789")
        with patch.object(ifc_scan, "MAX_RECORD", 9):
            ifc_scan.read_piece(path, 0, 9)
            with self.assertRaises(ValueError):
                ifc_scan.read_piece(path, 0, 10)
