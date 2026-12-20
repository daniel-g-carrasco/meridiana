"""Read actual STEP pairs. The expected changes are independent of STEP numbering."""
import tempfile
import unittest
from pathlib import Path

import _setup  # noqa: F401

from meridiana_ifc.revisions import compare


def revision(ids, *, mm=False, origin=0, moved=None, resized=None, finish=None, rotated=None,
             renumber=0, faces=None, missing=False, map_east=None):
    k = 1000 if mm else 1
    prefix = ".MILLI." if mm else "$"
    text = f"""ISO-10303-21;
HEADER;
FILE_DESCRIPTION((''),'2;1');
FILE_NAME('sample','2026-01-01T00:00:00',(''),(''),'','','');
FILE_SCHEMA(('IFC4'));
ENDSEC;
DATA;
#1=IFCCARTESIANPOINT((0.,0.,0.));
#2=IFCAXIS2PLACEMENT3D(#1,$,$);
#3=IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-5,#2,$);
#4=IFCSIUNIT(*,.LENGTHUNIT.,{prefix},.METRE.);
#5=IFCUNITASSIGNMENT((#4));
#6=IFCPROJECT('0000000000000000000000',$,'Project',$,$,$,$,(#3),#5);
#7=IFCDIRECTION((0.,0.,1.));
#8=IFCDIRECTION((0.,1.,0.));
"""
    if map_east is not None:
        text += f"""#9=IFCPROJECTEDCRS('Grid',$,$,$,$,$,#4);
#10=IFCMAPCONVERSION(#3,#9,{map_east*k}.,0.,0.,$,$,$);
"""
    if missing:
        text += "#12=IFCPOLYLOOP((#31,#32,#33,#34));\n"
    for i, key in enumerate(ids, 1):
        n = i * 100 + renumber
        guid = f"'{key:022}'" if key else "$"
        east = (origin + 5 * key + (3 if key == moved else 0)) * k
        width = (4 if key == resized else 2) * k
        length = (9 if key == finish else 7) * k
        axis = "#8" if rotated == key else "$"
        text += f"""#{n}=IFCCARTESIANPOINT(({east}.,0.,0.));
#{n+1}=IFCAXIS2PLACEMENT3D(#{n},$,{axis});
#{n+2}=IFCLOCALPLACEMENT($,#{n+1});
#{n+3}=IFCRECTANGLEPROFILEDEF(.AREA.,$,$,{width}.,{k}.);
"""
        if faces:
            text += f"""#{n+4}=IFCTRIANGULATEDFACESET(#{n+5},$,.F.,({faces}),$);
#{n+5}=IFCCARTESIANPOINTLIST3D(((0.,0.,0.),(2.,0.,0.),(2.,2.,0.),(0.,2.,0.),(1.,1.,0.)));
"""
        else:
            text += f"#{n+4}=IFCEXTRUDEDAREASOLID(#{n+3},#2,#7,{k}.);\n"
        text += f"""#{n+6}=IFCSHAPEREPRESENTATION(#3,'Body',$,(#{n+4}));
#{n+7}=IFCPRODUCTDEFINITIONSHAPE($,$,(#{n+6}));
#{n+8}=IFCBUILDINGELEMENTPROXY({guid},$,'Block {key}',$,$,#{n+2},#{n+7},$,.NOTDEFINED.);
#{n+9}=IFCPROPERTYSINGLEVALUE('Length',$,IFCLENGTHMEASURE({length}.),$);
#{n+10}=IFCPROPERTYSET('{n+10:022}',$,'Sample',$,(#{n+9}));
#{n+11}=IFCRELDEFINESBYPROPERTIES('{n+11:022}',$,$,$,(#{n+8}),#{n+10});
"""
    return text + "ENDSEC;\nEND-ISO-10303-21;\n"


class Revisions(unittest.TestCase):
    def pair(self, a, b):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder, name + ".ifc") for name in ("before", "after")]
            for path, text in zip(paths, (a, b), strict=True):
                path.write_text(text, encoding="ascii")
            report = compare(*paths)
            self.assertTrue(all(report.counts))
            return report

    def test_known_pair(self):
        report = self.pair(revision(range(1, 7)), revision(range(2, 8), moved=2, resized=3, finish=4,
                                                         rotated=5, origin=800000, mm=True, renumber=40))
        self.assertEqual(report.offset, (800000, 0, 0))
        self.assertCountEqual([(int(c.guid), c.kind) for c in report.changes], [
            (1, "removed"), (7, "added"), (2, "moved"), (3, "geometry"), (4, "properties"), (5, "moved")])
        self.assertIn("Sample.Length", [c.detail for c in report.changes])

    def test_diagonal_reversal_and_fan(self):
        first = revision([1], faces="(1,2,3),(3,4,1)")
        for faces in ("(2,1,4),(2,4,3)", "(2,3,5),(3,4,5),(4,1,5),(1,2,5)"):
            result = self.pair(first, revision([1], faces=faces))
            self.assertFalse(result.incomplete)
            self.assertEqual(result.changes, [])

    def test_map_translation_units_and_step_renumbering(self):
        result = self.pair(revision([1], map_east=800000),
                           revision([1], origin=1000, map_east=799000, renumber=50, mm=True))
        self.assertFalse(result.incomplete)
        self.assertEqual(result.changes, [])

    def test_concurrent_changes(self):
        report = self.pair(revision([1]), revision([1], moved=1, resized=1, finish=1))
        self.assertCountEqual([c.kind for c in report.changes], ["geometry", "properties", "moved"])

    def test_unmatched_step_numbers_never_break_ties(self):
        report = self.pair(revision([1, 1, 0]), revision([0, 1], moved=1))
        self.assertEqual([c.kind for c in report.changes], ["ambiguous"] * 5)
        self.assertTrue(all(bool(c.before) != bool(c.after) for c in report.changes))

    def test_unsupported_body_prevents_false_removal_but_preserves_known_moves(self):
        after = revision([1, 2], moved=1).replace("(#204)", "(#299)")
        result = self.pair(revision([1, 2]), after)
        self.assertEqual(result.omitted, (0, 1))
        self.assertCountEqual([c.kind for c in result.changes], ["ambiguous", "moved"])

    def test_partial_file(self):
        report = self.pair(revision([1], missing=True), revision([1, 2]))
        self.assertTrue(report.incomplete)
        self.assertEqual(report.changes, [])
