"""Read the issued A0 layouts as a CAD program would, including the actual viewport transforms."""

import math
import tempfile
import unittest
from pathlib import Path

import _setup  # noqa: F401
from _fixtures import capannone, mixed

from meridiana.app import jobs
from meridiana.app.exchange import dxf_export


@unittest.skipUnless(dxf_export.available(), "ezdxf")
class Sheets(unittest.TestCase):
    def drawing(self, project, **options):
        import ezdxf
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "fv.dxf"
        summary = dxf_export.export_project(project, path, **options)
        doc = ezdxf.readfile(path)
        audit = doc.audit()
        self.assertFalse(audit.errors or audit.fixes)
        self.assertEqual(len(doc.layouts) - 1, len(summary["sheets"]))
        return doc, summary

    def test_paper_is_a0_projected_column_and_true_plot_scale(self):
        doc, summary = self.drawing(mixed())
        self.assertGreaterEqual(len(summary["sheets"]), 2)
        self.assertEqual(doc.layouts.active_layout().name, summary["sheets"][0])
        self.assertEqual(doc.header["$TILEMODE"], 0)
        self.assertFalse(doc.layers.get("NP-FINESTRE").dxf.plot)
        self.assertFalse(doc.modelspace().query('*[layer ? "TAV-.*"]'))
        for name in summary["sheets"]:
            sheet = doc.layout(name)
            page = sheet.dxf_layout.dxf
            self.assertEqual((page.paper_width, page.paper_height), (1189, 841))
            self.assertEqual(sheet.query('VIEWPORT[id==1]').first.dxf.layer, "0")
            box = sheet.query('INSERT[name=="MD_CARTIGLIO_A4"]').first
            self.assertIsNotNone(box)
            outline = {(round(x, 3), round(y, 3)) for p in box.virtual_entities()
                       for x, y in p.get_points("xy")}
            self.assertEqual(outline, {(974, 5), (1184, 5), (1184, 302), (974, 302)})
            lines = [tuple(e.get_points("xy")) for e in doc.blocks.get("MD_RIPARTIZIONI")]
            self.assertIn(((974, 302), (974, 831)), lines)
            for view in sheet.query('VIEWPORT[id!=1]'):
                self.assertEqual(view.dxf.layer, "NP-FINESTRE")
                self.assertTrue(view.dxf.flags & 16384)
                scale = 1000 / view.get_scale()
                self.assertAlmostEqual(scale, round(scale), places=5)
                self.assertIn(round(scale), (10, 20, 25, 50, 100, 200, 250, 500))
                self.assertLess(view.dxf.center.x + view.dxf.width / 2, 974)
                self.assertGreater(view.dxf.center.y - view.dxf.height / 2, 10)
                self.assertTrue(any(f"1:{round(scale)}" in t.dxf.text for t in sheet.query("TEXT")))
        leaders = [e for n in summary["sheets"] for e in doc.layout(n).query("MULTILEADER")]
        self.assertTrue(leaders)
        self.assertTrue(all(doc.entitydb[e.dxf.style_handle].dxf.name.startswith("MD-") for e in leaders))
        first = doc.layout(summary["sheets"][0])
        self.assertTrue(first.query("DIMENSION"))
        self.assertTrue(all(e.dxf.dimstyle.startswith("MD-") for e in first.query("DIMENSION")))

    def test_scattered_fields_no_empty_map_tiles_and_no_cropped_modules(self):
        p = mixed()
        for b in p.buildings[1:]:
            b.footprint = [[x + 1700, y + 2300] for x, y in b.footprint]
        p.subfields[1].ring = [[x + 1700, y + 2300] for x, y in p.subfields[1].ring]
        doc, summary = self.drawing(p)
        modules = [m for r in jobs.layout_of(p)[0].values() for m in r.modules]
        self.assertGreater(max(m.centre[0] for m in modules), 1700)
        sectors = [doc.layout(n).query('VIEWPORT[id!=1]') for n in summary["sheets"] if n.startswith("FV-B")]
        self.assertTrue(2 <= len(sectors) <= 6)
        covered = set()
        for views in sectors:
            vp = max(views, key=lambda v: v.get_scale())
            self.assertLessEqual(1000 / vp.get_scale(), 100.001)
            centre = vp.dxf.view_center_point
            size = vp.dxf.width / vp.get_scale(), vp.dxf.view_height
            seen = {i for i, m in enumerate(modules)
                    if all(abs(q[k] - centre[k]) <= size[k] / 2 for k in (0, 1) for q in m.corners)}
            self.assertTrue(seen)
            covered |= seen
        self.assertEqual(len(covered), len(modules))

    def test_last_subfield_removed_keeps_the_manual_assignment(self):
        from meridiana.i18n import _
        p = mixed()
        p.energy["strings"] = {"auto": False, "runs": [{"inverter": 1, "mppt": 1, "modules": ["s0/lost"]}]}
        p.subfields.clear()
        for parts in (("sheet", "inverters"), ("sheet", "inverters", "strings")):
            doc, result = self.drawing(p, parts=parts)
            self.assertEqual(result["modules"], 0)
            cells = " ".join(a.dxf.text for ref in doc.layout("FV-A").query("INSERT") for a in ref.attribs)
            self.assertIn("1.1.1", cells)
            self.assertIn(_("no module left in it"), cells)

    def test_real_scale_and_dimensions_for_every_model_unit(self):
        p = capannone()
        for unit, k in (("mm", 1000), ("cm", 100), ("m", 1)):
            with self.subTest(unit=unit):
                p.resources["drawing_reference"] = {"unit": unit, "origin": [2345000, -69000], "turn": 0.0}
                doc, out = self.drawing(p, frame="imported", parts=("buildings", "dimensions", "sheet"))
                sheet = doc.layout(out["sheets"][0])
                vp = sheet.query("VIEWPORT[id!=1]").first
                self.assertAlmostEqual(1000 / (vp.get_scale() * k), out["scale"])
                dims = [q.get_measurement() * q.override().get("dimlfac") for q in sheet.query("DIMENSION")]
                self.assertTrue(any(math.isclose(v, 40, abs_tol=.001) for v in dims), dims)

    def test_free_model_has_no_frame_or_title_block(self):
        p = mixed()
        import ezdxf
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "free.dxf"
            dxf_export.export_project(p, path, parts=tuple(t for t in dxf_export.PARTS if t != "sheet"))
            doc = ezdxf.readfile(path)
            self.assertEqual(doc.header["$TILEMODE"], 1)
            self.assertNotIn("MD_CARTIGLIO_A4", doc.blocks)
            self.assertFalse(doc.layout().query("VIEWPORT[id!=1]"))
            self.assertTrue(doc.modelspace().query("DIMENSION"))
            self.assertTrue(doc.modelspace().query('*[layer=="FV-INVERTER"]'))

    def test_solar_edge_anchor_and_drawing_after_a_failed_save(self):
        from meridiana.data import catalog
        project = capannone()
        record = next(r for r in catalog.search("inverters", manufacturer="SolarEdge", limit=None)
                      if r["model"] == "SE50K")
        project.energy["inverters"] = [{"record": record, "count": 1, "name": ""}]
        project.energy["strings"] = {"auto": True}
        doc, summary = self.drawing(project)
        a = doc.layout(summary["sheets"][0])
        details = [view for view in a.query("VIEWPORT[id!=1]") if view.dxf.width < 200]
        self.assertTrue(details)
        self.assertTrue(all(view.is_frozen("FV-STRINGHE-NOMI") for view in details))
        self.assertGreaterEqual(len(a.query("MULTILEADER")), 6)
        self.assertTrue(any("Parziale" in d.dxf.dimstyle for d in a.query("DIMENSION")))
        self.assertTrue(any("Totale" in d.dxf.dimstyle for d in doc.layout("FV-B01").query("DIMENSION")))
        self.assertIn("MD-Rinvio", {doc.entitydb[e.dxf.style_handle].dxf.name for e in a.query("MULTILEADER")})
        self.assertTrue(doc.modelspace().query('INSERT[name=="FV_OTTIMIZZATORE"]'))
        self.assertFalse(any("MPPT" in t.dxf.text for name in summary["sheets"] for t in doc.layout(name).query("TEXT")))

        def cancel(_fraction, step):
            if step.startswith("FV-B"):
                raise dxf_export.Interrupted()

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "existing.dxf"
            target.write_bytes(b"previous")
            with self.assertRaises(dxf_export.Interrupted):
                dxf_export.export_project(project, target, progress=cancel)
            self.assertEqual(target.read_bytes(), b"previous")
            self.assertEqual(list(target.parent.iterdir()), [target])

    def test_adaptive_split_stays_on_whole_panels_for_large_and_narrow_fields(self):
        from meridiana.app.exchange.dxf_pages import Bounds, Panel, SECTOR, sectors
        for unit in (1, 100, 1000):
            for cols, rows in ((1, 1), (2, 300), (4096, 1), (96, 48)):
                with self.subTest(unit=unit, cols=cols, rows=rows):
                    panels = []
                    for i in range(cols*rows):
                        x, y = (500000 + (i % cols)*1.2)*unit, (4100000 + (i // cols)*2.1)*unit
                        panels.append(Panel("s1", str(i), Bounds((x, y), (x+1.1*unit, y+1.9*unit)), "1.1.1"))
                    pages = list(sectors(panels, unit))
                    self.assertCountEqual([p.key for view in pages for p in view.panels], [p.key for p in panels])
                    for view in pages:
                        self.assertTrue(view.panels)
                        self.assertIn(view.ratio, (25, 50, 100))
                        for extent, width in zip(view.bounds.size, SECTOR[2:], strict=True):
                            self.assertLessEqual(extent*1000/(unit*view.ratio), width)
