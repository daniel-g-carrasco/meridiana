"""R810: the paper register round-trips independently of drawing units and of the size of the site."""

import io
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import _setup  # noqa: F401
from _fixtures import capannone

from meridiana.app.exchange import dxf_export, dxf_tables
from meridiana.core.energy.plant import String, Unit
from meridiana.core.model.model import SubField
from meridiana.i18n import _, number

SIDE = (989, 317, 180, 499)
MORE = (30, 30, 924, 750)


def example(parts=dxf_export.PARTS, models=1, runs=2, length=5, frame="local"):
    project = capannone("Roof West")
    project.resources["drawing_reference"] = {"unit": "mm", "origin": [220000, 110000]}
    project.subfields.clear()
    results, strings, units = {}, [], []
    for i in range(models):
        key = f"M{i:03}"
        project.modules[key] = dict(manufacturer="Test", model=f"Solar{i:03}", power_kw=0.4 + i * .01,
                                    length=2, width=1.2)
        project.subfields.append(SubField(id=key, module=key, name=key, ring=[]))
        results[key] = SimpleNamespace(modules=[])
    for i in range(runs):
        refs = []
        for j in range(length):
            key = f"M{(i + j) % models:03}"
            x, y = 10000 * i, 2 * j
            m = SimpleNamespace(key=f"{i}_{j}", corners=[(x, y), (x + 1, y), (x + 1, y + 2), (x, y + 2)])
            results[key].modules.append(m)
            refs.append((key, m.key, (x, y)))
        strings.append(String(i // 4 + 1, i % 4 + 1, refs, index=1))
        if i % 4 == 0:
            units.append(Unit(i // 4 + 1, i, SimpleNamespace(mppt_count=5), f"Drive{i:04}"))
    w = dxf_export.Writer(project, results, SimpleNamespace(strings=strings, units=units), frame=frame, parts=parts)
    w.setup()
    return w


def values(layout):
    return [a.dxf.text for ref in layout.query("INSERT") for a in ref.attribs]


@unittest.skipUnless(dxf_export.available(), "ezdxf is not installed")
class Paper(unittest.TestCase):
    def assert_fits(self, layout, area):
        from ezdxf import bbox
        x, y, w, h = area
        box = bbox.extents(layout.query("INSERT"))
        self.assertTrue(box.has_data)
        self.assertGreaterEqual(box.extmin.x, x - .01)
        self.assertGreaterEqual(box.extmin.y, y - .01)
        self.assertLessEqual(box.extmax.x, x + w + .01)
        self.assertLessEqual(box.extmax.y, y + h + .01)
        # Compare actual glyph bounds to the rulings in the saved block, including wrapped lines.
        for ref in layout.query("INSERT"):
            block = layout.doc.blocks.get(ref.dxf.name)
            grid = list(block.query("LWPOLYLINE"))
            if not grid:
                continue
            corners = list(grid[-1].vertices_in_wcs())
            top = max(p.y for p in corners)
            vertical = {p.x for p in corners}
            horizontal = {p.y for p in corners}
            for line in block.query("LINE"):
                a, b = line.dxf.start, line.dxf.end
                if a.y == b.y and a.x == 0:
                    horizontal.add(a.y)
                if a.x == b.x and a.y == top:
                    vertical.add(a.x)
            for cell in ref.attribs:
                bounds = bbox.extents([cell])
                lo, hi = bounds.extmin - ref.dxf.insert, bounds.extmax - ref.dxf.insert
                if lo.y < top:
                    self.assertFalse(any(lo.x < at < hi.x for at in vertical), cell.dxf.text)
                self.assertFalse(any(lo.y < at < hi.y for at in horizontal), cell.dxf.text)

    def test_native_blocks_palette_and_actual_optimizer_count(self):
        import ezdxf
        w = example(models=2)
        symbol = w.doc.blocks.new("FV_OTTIMIZZATORE")
        symbol.add_lwpolyline([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], close=True)
        for tag in ("STRINGA", "MODELLO"):
            symbol.add_attdef(tag, dxfattribs={"flags": 1})
        for i in range(3):
            w.msp.add_blockref(symbol.name, (i, 0)).add_auto_attribs({"STRINGA": "1.1.1", "MODELLO": "OptTest"})
        layer = w.doc.layers.add("TEST-01")
        layer.rgb = (205, 239, 52)
        with patch.object(type(w), "string_layers", property(lambda _: {"1.1.1": layer.dxf.name}), create=True):
            tables = dxf_tables.Tables(w)
        self.assertEqual(tables.extra_pages, 0)
        for i in (1, 2):
            tables.sidebar(w.doc.layouts.new(f"Plan{i}"), i, *SIDE)
        buf = io.StringIO()
        w.doc.write(buf)
        buf.seek(0)
        doc = ezdxf.read(buf)
        audit = doc.audit()
        self.assertFalse(audit.errors or audit.fixes)
        a, b = [doc.layouts.get(f"Plan{i}") for i in (1, 2)]
        self.assert_fits(a, SIDE)
        refs = list(a.query("INSERT"))
        self.assertEqual([r.dxf.name for r in refs], [r.dxf.name for r in b.query("INSERT")])
        self.assertTrue(all(r.attribs for r in refs))
        self.assertTrue(all(r.dxf.layer.startswith("TAV-") for r in refs))
        for ref in refs:
            self.assertEqual({e.dxf.tag for e in doc.blocks.get(ref.dxf.name).query("ATTDEF")},
                             {e.dxf.tag for e in ref.attribs})
        cells = values(a)
        for word in ("Roof West", "1.1.1", "1.2.1", "OptTest", "Drive0000", number(2.02, 2), "3", _("free")):
            self.assertIn(word, cells)
        entities = [e for r in refs for e in doc.blocks.get(r.dxf.name)]
        self.assertTrue(any(e.dxftype() == "INSERT" and e.dxf.name == symbol.name for e in entities))
        swatch = next(e for e in entities if e.dxftype() == "HATCH" and e.dxf.layer == "TEST-01")
        self.assertEqual(swatch.dxf.color, 256)
        self.assertIsNone(swatch.rgb)
        doc.layers.get("TEST-01").rgb = (45, 80, 105)
        self.assertEqual(doc.layers.get(swatch.dxf.layer).rgb, (45, 80, 105))
        label = next(t for r in refs for t in r.attribs if t.dxf.text == "1.1.1")
        label.dxf.text = "edited"
        self.assertIn("1.1.1", values(b))
        self.assertTrue(label.dxf.style.startswith("MD-Registro"))

    def test_inverters_without_wires_still_describe_every_input(self):
        w = example(parts=("sheet", "inverters"))
        tables = dxf_tables.Tables(w)
        sheet = w.doc.layout()
        tables.sidebar(sheet, 1, *SIDE)
        cells = values(sheet)
        self.assertIn("1.1.1", " ".join(cells))
        self.assertIn("1.2.1", " ".join(cells))
        self.assertIn(_("free"), cells)
        self.assertNotIn(_("String register"), cells)

    def test_lost_modules_keep_their_input_and_invalid_ports_are_not_drawn_as_connected(self):
        for wires in (True, False):
            with self.subTest(wires=wires):
                w = example(parts=("sheet", "inverters") + (("strings",) if wires else ()))
                empty, invalid = w.plant.strings
                empty.lost = empty.keys
                empty.modules.clear()
                invalid.mppt = 99
                tables = dxf_tables.Tables(w)
                sheet = w.doc.layout()
                tables.sidebar(sheet, 1, *SIDE)
                cells = values(sheet)
                self.assertIn(empty.label, " ".join(cells))
                self.assertIn(_("no module left in it"), " ".join(cells))
                if wires:
                    self.assertIn(invalid.label, cells)
                    self.assertIn(_("Not connected"), " ".join(cells))
                    self.assertNotIn("99", cells)
                    self.assertNotIn("1, 2, 3, 4, 5", cells)
                else:
                    self.assertEqual(cells.count(_("free")), 4)

    def test_only_requested_parts(self):
        for parts in (("sheet",), ("modules", "sheet"), ("inverters",), ("strings", "sheet"), ("buildings",)):
            with self.subTest(parts=parts):
                w = example(parts=parts)
                tables = dxf_tables.Tables(w)
                layout = w.doc.layouts.new("Paper")
                tables.sidebar(layout, 1, *SIDE)
                cells = values(layout)
                self.assertEqual("Solar000" in " ".join(cells), "modules" in parts)
                self.assertEqual("Drive0000" in cells, "inverters" in parts)
                self.assertEqual("1.1.1" in cells, "strings" in parts)
                self.assertEqual(_("MPPT") in cells, "inverters" in parts and "strings" in parts)
                self.assertNotIn(_("Power optimizer"), cells)
                if parts == ("buildings",):
                    self.assertFalse(list(layout.query("INSERT")))

    def test_every_row_once_across_multiple_pages_with_unbroken_names(self):
        w = example(models=36, runs=264, frame="imported")
        w.p.name = "W" * 700 + "EndOfTitle"
        w.plant.units[-1].name = "M" * 9000 + "EndOfDrive"
        tables = dxf_tables.Tables(w)
        self.assertGreaterEqual(tables.extra_pages, 2)
        side = w.doc.layouts.new("Plan")
        tables.sidebar(side, 1, *SIDE)
        self.assert_fits(side, SIDE)
        words = values(side)
        for i in range(1, tables.extra_pages + 1):
            layout = w.doc.layouts.new(f"Register{i}")
            tables.continuation(layout, i, *MORE)
            self.assert_fits(layout, MORE)
            words.extend(values(layout))
        for string in w.plant.strings:
            self.assertEqual(words.count(string.label), 1, string.label)
        text = "".join(words)
        for i in range(36):
            self.assertIn(f"Solar{i:03}", text)
        self.assertIn("EndOfTitle", text)
        self.assertIn("EndOfDrive", text)
        self.assertGreaterEqual(text.count("M"), 9000)

    def test_sixteen_strings_stay_on_the_plan_with_the_key(self):
        w = example(runs=16)
        w.counts.update({"FV-EDIFICI": 3, "FV-OSTACOLI": 5})
        for unit in w.plant.units:
            unit.name = "Drive A"
            unit.spec.mppt_count = 4
            unit.mlpe = SimpleNamespace(per=1, family=SimpleNamespace(function="optimizer"),
                                        optimizer=SimpleNamespace(name="Solo"))
        w.strings()
        tables = dxf_tables.Tables(w)
        side = w.doc.layouts.new("Plan")
        tables.sidebar(side, 1, *SIDE)
        self.assert_fits(side, SIDE)
        self.assertIn(_("Legend"), values(side))
        self.assertIn(_("PV modules"), values(side))
        for i, s in enumerate(w.plant.strings, 1):
            self.assertIn(f"S{i:02d}", values(side))
            self.assertIn(s.label, values(side))
        self.assertEqual(tables.extra_pages, 0)

    def test_fixed_voltage_and_uneven_optimizers_from_the_writer(self):
        w = example(runs=2, length=4)
        u = w.plant.units[0]
        u.fixed = SimpleNamespace(units=2)
        u.choice = SimpleNamespace(per=2, optimizer=SimpleNamespace(name="PairModel"))
        w.plant.strings[0].optimizer_group_sizes = [2, 1, 1]
        w.strings()
        tables = dxf_tables.Tables(w)
        layout = w.doc.layouts.new("Plan")
        tables.sidebar(layout, 1, *SIDE)
        self.assert_fits(layout, SIDE)
        self.assertIn("PairModel", values(layout))
        self.assertIn("5", values(layout))
        self.assertIn(_("Input"), values(layout))
        self.assertNotIn(_("MPPT"), values(layout))
        self.assertIn("3", values(layout))

    def test_long_string_utm_and_unassigned_input(self):
        w = example(runs=1, length=1200, frame="utm")
        s = w.plant.strings[0]
        s.inverter = s.mppt = 0
        tables = dxf_tables.Tables(w)
        layout = w.doc.layouts.new("Plan")
        tables.sidebar(layout, 1, *SIDE)
        self.assert_fits(layout, SIDE)
        self.assertIn(s.label, values(layout))
        self.assertIn("1200", values(layout))
        self.assertIn(number(480, 2), values(layout))
