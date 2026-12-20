"""IFC inspection keeps local record numbers within their source, instance and revision."""
import re
import tempfile
import unittest
from pathlib import Path

import numpy as np

from meridiana_ifc import ifc_scan, inspection

SAMPLE = Path(__file__).resolve().parents[1] / 'data/ifc/engine-synthetic.ifc'


def floors(path, east=10000, lower=37):
    raw = SAMPLE.read_text(encoding='utf-8').split('#50=IFCLOCALPLACEMENT')[0]
    raw = raw.replace('(10000.,20000.', f'({east}.,20000.').replace("'Steel grating'", "'Lower slab'")
    raw = raw.replace('2000.,1000.);', '4000.,3000.);')
    raw = raw.replace('(#37),#23', '(#37,#137),#23')
    raw += """#130=IFCCARTESIANPOINT((2000.,4000.,2500.));
#131=IFCAXIS2PLACEMENT3D(#130,#6,#7);
#132=IFCLOCALPLACEMENT(#22,#131);
#137=IFCSLAB('0000000000000000000016',$,'Upper slab',$,$,#132,#36,$,.FLOOR.);
#150=IFCPROPERTYSINGLEVALUE('Code',$,IFCLABEL('L-04'),$);
#151=IFCPROPERTYSET('0000000000000000000020',$,'Pset_Test',$,(#150));
#152=IFCRELDEFINESBYPROPERTIES('0000000000000000000021',$,$,$,(#37),#151);
#153=IFCQUANTITYLENGTH('Height',$,$,500.,$);
#154=IFCELEMENTQUANTITY('0000000000000000000022',$,'Qto_Test',$,$,(#153));
#155=IFCRELDEFINESBYPROPERTIES('0000000000000000000023',$,$,$,(#37),#154);
ENDSEC;
END-ISO-10303-21;
"""
    path.write_text(re.sub(r'#37\b', f'#{lower}', raw), encoding='utf-8')


class Inspection(unittest.TestCase):
    def test_streamed_properties_are_resolved_once_after_the_archive_is_gone(self):
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.ifc"
            floors(path)
            scan = ifc_scan.scan(path, workers=1)
            eager = inspection.catalogue(scan)
            expected = list(inspection.values(eager, eager["objects"]["37"]))
            with patch.object(inspection, "_member", wraps=inspection._member) as member:
                data = inspection.catalogue(scan, deferred=True)
                member.assert_not_called()
        with patch.object(inspection, "_member", wraps=inspection._member) as member:
            self.assertEqual(list(inspection.values(data, data["objects"]["137"])), [])
            member.assert_not_called()
            for _ in range(2):
                self.assertEqual(list(inspection.values(data, data["objects"]["37"])), expected)
            self.assertEqual(member.call_count, 2)

    def test_source_instance_revision(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = [Path(folder) / name for name in ('a.ifc', 'b.ifc')]
            floors(a)
            floors(b, east=22000)
            def read(path):
                return inspection.catalogue(ifc_scan.scan(path, workers=1))
            original = read(a)
            ref = inspection.reference(original, 'first', 37)
            self.assertIsNone(inspection.resolve(ref, read(b), 'first'))
            self.assertIsNone(inspection.resolve(ref, original, 'second'))
            self.assertEqual(inspection.resolve(ref, original, 'first'), 37)
            revision_file = Path(folder) / 'a_R01.ifc'
            floors(revision_file, lower=337)
            replacement = read(revision_file)
            self.assertIsNone(inspection.resolve(ref, replacement, 'first'))
            revised = inspection.bind_revision(original, replacement)
            self.assertEqual(inspection.resolve(ref, revised, 'first'), 337)
            self.assertIsNone(inspection.resolve({**ref, 'globalId': ''}, revised, 'first'))
            self.assertEqual(revised['sets']['151'][1]['Code'], 'L-04')
            self.assertEqual(revised['sets']['154'][1]['Height'], 500.)
            obj = revised['objects']['337']
            self.assertEqual((obj['building'], obj['storey']), ('Hall', 'Upper'))
            self.assertEqual(list(inspection.values(revised, obj))[-1],
                             ('Qto_Test · Height', '500.0 mm', '#154 · #153 · mm #1'))

    def test_hidden_nearest_owner_in_one_batch_and_translated_copies(self):
        from meridiana_ifc.stream import Instances

        vertices = np.array([[0, 4, 0], [2, 4, 0], [0, 4, 2], [0, 1, 0], [2, 1, 0], [0, 1, 2]])
        piece = inspection.PieceIndex(vertices, np.array([[0, 1, 2], [3, 4, 5]]),
                                      np.array([[137, 0, 1], [37, 1, 1]]))
        ray = np.array([.4, 5., .6]), np.array([0., -1., 0.]), 0., 10.
        self.assertEqual(piece.cast(*ray, hidden={137}), (4., 37))
        self.assertIsNone(piece.cast(*ray, hidden={37, 137}))
        instances = Instances(piece, np.array([1, 2]), np.array([[0., 0., 0.], [0., -2., 0.]]))
        self.assertEqual(instances.cast(*ray, hidden={1}), (3., 2))

    def test_two_imports_survive_project_reopening(self):
        from meridiana.app.exchange import ifc_cache, ifc_import, ifc_worker
        from meridiana.core.model.model import Project
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            project = Project()
            for i in range(2):
                path = root / f'{i}.ifc'
                floors(path, east=10000 + 12000*i)
                result = ifc_worker.read(str(path), 'direct', lambda *_: None, None, str(root/'cache'))
                plan = ifc_import.plan(result, project, source_name=path.name, at=(12.*i, 0.))
                self.assertTrue(ifc_import.apply(project, plan))
            project.save(root/'two.mer')
            reopened, _ = Project.load(root/'two.mer')
            refs = [*reopened.resources['ifc_previous_contexts'], reopened.resources['ifc_reference']]
            self.assertEqual([ref['file'] for ref in refs], ['0.ifc', '1.ifc'])
            self.assertEqual(len({ref['anchor']['building'] for ref in refs}), 2)
            self.assertEqual(len(ifc_cache.groups_in_use(reopened, root/'cache')), 2)

    def test_front_clipped_in_same_draw_call(self):
        vertices = np.array([[0, 4, 0], [2, 4, 0], [0, 4, 2], [0, 1, 0], [2, 1, 0], [0, 1, 2]])
        idx = inspection.PieceIndex(vertices, np.array([[0, 1, 2], [3, 4, 5]]),
                                    np.array([[137, 0, 1], [37, 1, 1]]))
        o, d = np.array([.4, 5., .6]), np.array([0., -1., 0.])
        self.assertEqual(idx.cast(o, d, 0., 10.), (1., 137))
        self.assertEqual(idx.cast(o, d, 2., 10.), (4., 37))
        self.assertIsNone(idx.cast(o, d, 2., 3.))
