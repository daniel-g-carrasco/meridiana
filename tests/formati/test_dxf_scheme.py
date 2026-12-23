"""R810. Paper connections must follow the actual, ordered circuits in the model."""

import io
import unittest
from collections import Counter
from types import SimpleNamespace

import _setup  # noqa: F401
from formati.test_dxf_wiring import row

from meridiana.app.exchange import dxf_export, dxf_paper, dxf_scheme, dxf_wiring
from meridiana.core.energy import plant
from meridiana.i18n import _

AREA = (481, 530, 464, 242)


def drawing(lengths, inputs=True):
    orders, start = [], 0
    for length in lengths:
        orders.append(range(start, start + length))
        start += length
    p, results, built = row(start, orders)
    built.units = [plant.Unit(1, 0, SimpleNamespace(mppt_count=3), "Drive")]
    return dxf_export.Writer(p, results, built, parts=("strings", "inverters") if inputs else ("strings",))


def plot(w, keys=None, area=AREA):
    w.setup()
    w.strings()
    dxf_paper.setup(w.doc)
    sheet = w.doc.layouts.new("B")
    if keys is None:
        keys = [s.label for s in w.plant.strings]
    dxf_scheme.draw(w, sheet, keys, area)
    return sheet


def words(sheet, layer=None):
    return [e.dxf.text for e in sheet.query("TEXT") if layer is None or e.dxf.layer == layer]


def symbols(sheet, layer):
    return Counter(e.dxf.name for e in sheet.query("INSERT") if e.dxf.layer == layer)


@unittest.skipUnless(dxf_export.available(), "ezdxf is not installed")
class Connections(unittest.TestCase):
    def assert_fits(self, sheet, area=AREA):
        from ezdxf import bbox
        x, y, w, h = area
        box = bbox.extents(sheet.query("INSERT TEXT LWPOLYLINE LINE SOLID"))
        self.assertTrue(box.has_data)
        self.assertGreaterEqual(box.extmin.x, x)
        self.assertGreaterEqual(box.extmin.y, y)
        self.assertLessEqual(box.extmax.x, x + w)
        self.assertLessEqual(box.extmax.y, y + h)
        texts = []
        for e in sheet.query("TEXT"):
            current = bbox.extents([e])
            self.assertFalse(any(current.has_intersection(other) for other in texts), e.dxf.text)
            texts.append(current)
            self.assertIn(e.dxf.style, dxf_paper.FACES)
            self.assertGreaterEqual(e.dxf.height, 3.5)

    def test_selected_rows_follow_keys_and_reuse_model_symbols(self):
        import ezdxf
        w = drawing([25, 4, 18])
        first, skip, last = w.plant.strings
        last.mppt = 2
        plot(w, [last.label, first.label])
        buf = io.StringIO()
        w.doc.write(buf)
        buf.seek(0)
        doc = ezdxf.read(buf)
        audit = doc.audit()
        self.assertFalse(audit.errors or audit.fixes)
        sheet = doc.layouts.get("B")
        self.assert_fits(sheet)
        self.assertNotIn(skip.label, words(sheet))
        heights = []
        for s in (last, first):
            layer = w.string_layers[s.label]
            counts = symbols(sheet, layer)
            self.assertEqual(counts[dxf_scheme.PANEL], len(s.modules))
            self.assertEqual(counts[dxf_wiring.TERMINAL], 2)
            for name in dxf_wiring.POLES:
                self.assertEqual(counts[name], 1)
            texts = words(sheet, layer)
            self.assertIn(layer.removeprefix("FV-"), texts)
            self.assertIn(str(len(s.modules)), texts)
            self.assertIn(plant.input_name(w.plant.units[0], s.mppt), texts)
            heights.append(next(e.dxf.insert.y for e in sheet.query("TEXT") if e.dxf.text == s.label))
            wires = [e for e in sheet.query("LWPOLYLINE") if e.dxf.layer == layer]
            self.assertTrue(any(e.dxf.color == 256 and e.rgb is None for e in wires))
            self.assertTrue(any(e.rgb is not None and e.dxf.lineweight >= 35 for e in wires))
        self.assertGreater(*heights)

    def test_fixed_voltage_pairs_singletons_and_partial_devices(self):
        w = drawing([7, 9])
        fixed = w.plant.units[0]
        fixed.fixed = SimpleNamespace(units=2)
        fixed.choice = SimpleNamespace(per=2, optimizer=SimpleNamespace(name="Pair"))
        partial = SimpleNamespace(per=1, family=SimpleNamespace(function="optimizer"),
                                  optimizer=SimpleNamespace(name="Solo"))
        w.plant.units.append(plant.Unit(2, 1, fixed.spec, "Other", mlpe=partial))
        a, b = w.plant.strings
        a.optimizer_group_sizes = [2, 1, 2, 2]
        b.inverter = 2
        b.optimized = (b.keys[1], b.keys[6])
        sheet = plot(w)
        self.assert_fits(sheet)
        for s, n in ((a, 4), (b, 2)):
            layer = w.string_layers[s.label]
            self.assertEqual(symbols(sheet, layer)[dxf_wiring.OPTIMIZER], n)
            self.assertEqual(symbols(sheet, layer)[dxf_scheme.PANEL], len(s.modules))
            self.assertIn(str(n), words(sheet, layer))
            self.assertIn(plant.input_name(w.plant.unit(s.inverter), 1), words(sheet, layer))
        self.assertNotIn("MPPT", " ".join(words(sheet, w.string_layers[a.label])))

    def test_twelve_rows_break_only_between_whole_pairs_and_keep_counts(self):
        w = drawing([300] + [20] * 11)
        unit = w.plant.units[0]
        unit.fixed = SimpleNamespace(units=1)
        unit.choice = SimpleNamespace(per=2, optimizer=SimpleNamespace(name="Pair"))
        area = (17, 29, *AREA[2:])
        sheet = plot(w, area=area)
        self.assert_fits(sheet, area)
        for s in w.plant.strings:
            layer = w.string_layers[s.label]
            counts = symbols(sheet, layer)
            self.assertEqual(counts[dxf_scheme.PANEL], counts[dxf_wiring.OPTIMIZER] * 2)
            self.assertIn(str(len(s.modules)), words(sheet, layer))
            self.assertIn(str(len(s.modules) // 2), words(sheet, layer))
            frame, = [e for e in sheet.query("LWPOLYLINE") if e.dxf.layer == layer and e.closed]
            bottom = min(v.y for v in frame.vertices_in_wcs())
            negative, = [e for e in sheet.query("INSERT") if e.dxf.layer == layer and e.dxf.name == dxf_wiring.POLES[1]]
            self.assertGreater(negative.dxf.insert.y - negative.dxf.yscale - bottom, .65)
            if len(s.modules) == 300:
                self.assertGreater(counts[dxf_scheme.PANEL], 10)
                self.assertLess(counts[dxf_scheme.PANEL], 300)
                self.assertIn("...", words(sheet, layer))
            else:
                self.assertEqual(counts[dxf_scheme.PANEL], 20)
        self.assertNotIn("MPPT", " ".join(words(sheet)))

    def test_no_invented_inputs_or_disclosed_assignments(self):
        for inputs in (False, True):
            w = drawing([1, 3, 5], inputs)
            a, b, c = w.plant.strings
            b.inverter = b.mppt = 0
            c.mppt = 99
            sheet = plot(w)
            self.assert_fits(sheet)
            for s in (b, c):
                text = words(sheet, w.string_layers[s.label])
                self.assertNotIn("MPPT", " ".join(text))
                if inputs:
                    self.assertIn(_("Not connected"), text)
            if not inputs:
                self.assertNotIn(a.label, words(sheet))
                self.assertNotIn(_("Inverter"), words(sheet))
                self.assertNotIn("MPPT", " ".join(words(sheet)))
        sheet = plot(drawing([1]), [])
        self.assertFalse(words(sheet))
