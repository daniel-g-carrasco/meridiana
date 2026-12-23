"""R810: the selectable circuits and real, projected module blocks in model space."""

import math
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import _setup  # noqa: F401
from _fixtures import capannone, mixed

from meridiana.app import jobs
from meridiana.app.exchange import dxf_export
from meridiana.app.interface import theme_colors
from meridiana.app.view import plan_wiring, string_routes
from meridiana.core.energy import plant
from meridiana.core.layout import layout


def panel(i, x, y, w=1.1, h=2., rotation=0., shear=0.):
    c, s = math.cos(rotation), math.sin(rotation)
    box = [(-w, -h), (w, -h), (w, h), (-w, h)]
    corners = [(x + (c * (u + shear * v) - s * v) / 2, y + (s * (u + shear * v) + c * v) / 2)
               for u, v in box]
    return layout.PlacedModule(0, i, 0, corners, (x, y), 5., 0., 0.)


def row(n, orders):
    p = capannone()
    sf = p.subfields[0]
    modules = [panel(i, i * 1.2, 0.) for i in range(n)]
    strings = [plant.String(1, 1, [(sf.id, modules[i].key, modules[i].centre) for i in order], index=k)
               for k, order in enumerate(orders, 1)]
    return p, {sf.id: SimpleNamespace(modules=modules)}, plant.Plant(strings=strings)


def modules(doc):
    return [e for e in doc.modelspace().query("INSERT") if e.has_attrib("CHIAVE")]


@unittest.skipUnless(dxf_export.available(), "ezdxf is not installed")
class ElectricalModel(unittest.TestCase):
    def drawing(self, p, results, circuit=None, frame="local", parts=("modules", "strings")):
        import ezdxf
        writer = dxf_export.Writer(p, results, circuit, frame, parts)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "model.dxf"
            writer.write(path)
            doc = ezdxf.readfile(path)
        audit = doc.audit()
        self.assertFalse(audit.errors or audit.fixes)
        return writer, doc

    def check_corners(self, writer, doc):
        expected = {(writer.names.subfield(sf), m.key): m.corners for sf in writer.p.subfields
                    for m in writer.results[sf.id].modules}
        self.assertEqual(len(modules(doc)), len(expected))
        for ref in modules(doc):
            self.assertEqual({a.dxf.tag for a in ref.attribs}, set(dxf_export.MODULE_TAGS))
            self.assertTrue(all(a.is_invisible and a.dxf.layer == ref.dxf.layer for a in ref.attribs))
            self.assertTrue(ref.get_attrib_text("MODELLO") and ref.get_attrib_text("POTENZA_W"))
            corners = expected.pop((ref.get_attrib_text("SOTTOCAMPO"), ref.get_attrib_text("CHIAVE")))
            frame, = [e for e in ref.virtual_entities() if e.dxftype() == "LWPOLYLINE" and e.closed]
            got = [writer.frame.back(v.x, v.y) for v in frame.vertices_in_wcs()]
            self.assertEqual(len(got), 4)
            for q in corners:
                self.assertLess(min(math.dist(q, v) for v in got), .001)
        self.assertFalse(expected)

    def test_many_makers_same_size_and_repeated_model_with_other_dimensions(self):
        p = capannone()
        template = p.subfields.pop()
        results = {}
        for i in range(40):
            # Two records per maker, punctuation that collides in CAD names.
            sf = replace(template, id=f"s{i}", name=f"Roof {i}", module=f"p{i}")
            p.subfields.append(sf)
            w, h = 1.1 + (i % 2) * .1, 2. + (i % 2) * .3
            p.modules[sf.module] = dict(manufacturer=f"Maker{i//4}" + ("/" if i % 4 < 2 else "?"),
                                        model="Test: 40*0", width=w, length=h, power_kw=.4 + i / 1000)
            x, y = 10000 * i, -200 * i
            results[sf.id] = SimpleNamespace(modules=[panel(0, x, y, w, h, i),
                                                      panel(1, x + 5, y, h * .82, w, -i)])
        p.resources["drawing_reference"] = dict(unit="mm", origin=[430000000, 5050000000], turn=-68.72)
        writer, doc = self.drawing(p, results, frame="imported", parts=("modules",))
        self.check_corners(writer, doc)
        by_model = {}
        for ref in modules(doc):
            by_model.setdefault(ref.get_attrib_text("MODELLO"), set()).add(ref.dxf.name)
        self.assertEqual(len(by_model), 20)
        self.assertEqual(len({ref.dxf.name for ref in modules(doc)}), 20)
        self.assertTrue(all(len(names) == 1 for names in by_model.values()))

    def test_native_model_schedules_and_schemes_with_many_products(self):
        p = capannone()
        template = p.subfields.pop()
        results, units, strings = {}, [], []
        for i in range(36):
            sf = replace(template, id=f"s{i}", name=f"Roof {i}", module=f"p{i}")
            p.subfields.append(sf)
            p.modules[sf.module] = dict(manufacturer=f"Maker{i:02}", model="Sun", width=1.1, length=2,
                                        power_kw=.4 + i/1000)
            spec = SimpleNamespace(manufacturer=f"Maker{i:02}", model=f"Grid{i:02}", mppt_count=2)
            units.append(plant.Unit(i+1, i, spec, f"Drive{i:02}"))
            x = (i % 3) * 13.5
            y = (i // 3) * 2.45
            panels = [panel(j, x+j*1.2, y) for j in range(10)]
            results[sf.id] = SimpleNamespace(modules=panels)
            strings.append(plant.String(i+1, 1, [(sf.id, m.key, m.centre) for m in panels], index=1))
        writer, doc = self.drawing(p, results, plant.Plant(strings=strings, units=units), parts=dxf_export.PARTS)
        self.check_corners(writer, doc)
        self.assertEqual(len({ref.dxf.name for ref in modules(doc)}), 36)
        self.assertEqual(len(doc.groups), 36)
        self.assertIn("FV-C01", doc.layouts)
        self.assertIn("FV-D01", doc.layouts)
        entries = " ".join(a.dxf.text for sheet in doc.layouts if sheet.name.startswith("FV-C")
                           for ref in sheet.query("INSERT") for a in ref.attribs)
        for i in range(36):
            self.assertIn(f"Maker{i:02} Sun", entries)
            self.assertIn(f"Grid{i:02}", entries)
            self.assertIn(f"S{i+1:02}", entries)
        drawn = [e.dxf.layer for sheet in doc.layouts if sheet.name.startswith(("FV-B", "FV-D"))
                 for e in sheet.query("INSERT") if e.dxf.name == "MD_SCHEMA_MODULO"]
        self.assertCountEqual(drawn, list(writer.string_layers.values())*10)

    def test_projection_of_oblique_rows_keeps_the_block_and_the_attributes(self):
        p, results, _ = row(1, [])
        result, = results.values()
        result.modules.extend(panel(i, i * 6., 4., 1., 1.6, i * .73, shear)
                              for i, shear in enumerate([.35, -.27, .0015, .41], 1))
        writer, doc = self.drawing(p, results, frame="utm")
        self.check_corners(writer, doc)
        base = modules(doc)[0].dxf.name
        for ref in modules(doc)[1:]:
            self.assertTrue(ref.dxf.name.startswith("*U"))
            self.assertEqual(ref.block().block.dxf.description, base)

    def test_east_west_layout_on_a_turned_pitch_reuses_its_projections(self):
        p = capannone()
        sf = p.subfields[0]
        result = layout.compute(sf.ring, surface=layout.Surface(tilt=28., azimuth=-38.),
                                params=layout.Params(mounting="east_west", tilt=12., edge=.5))
        self.assertGreater(result.count, 40)
        run = plant.String(1, 3, [(sf.id, m.key, m.centre) for m in result.modules], index=2)
        writer, doc = self.drawing(p, {sf.id: result}, plant.Plant(strings=[run]))
        self.assertTrue(all(ref.get_attrib_text("STRINGA") == run.label for ref in modules(doc)))
        self.check_corners(writer, doc)
        self.assertEqual(len(writer.blocks), 1)
        self.assertTrue(modules(doc)[0].dxf.name.startswith("FV_MODULO_"))
        self.assertLessEqual(len({ref.dxf.name for ref in modules(doc)}), 2)

    def test_real_layout_on_several_roofs_and_rotated_ifc_frame(self):
        p = mixed()
        b = p.buildings[0]
        p.resources["ifc_reference"] = dict(file="test.ifc", theta=32., origin=[1700., 3811.], shift=[0., 0.],
                                            anchor=dict(building=b.id, footprint=b.footprint))
        results, _, _laid = jobs.layout_of(p)
        built = plant.build(p, results, check=False)
        writer, doc = self.drawing(p, results, built, frame="imported")
        self.check_corners(writer, doc)
        self.assertGreater(len(modules(doc)), 20)
        self.assertEqual(len(writer.string_layers), writer.strings_drawn)
        self.assertTrue(writer.strings_drawn)

    def test_dense_sector_keeps_every_circuit_on_the_diagram_and_in_the_register(self):
        p, results, built = row(26, [[i] for i in range(26)])
        writer, doc = self.drawing(p, results, built, parts=("sheet", "strings", "modules"))
        self.assertIn("FV-D01", doc.layouts)
        marked = [e.dxf.text for e in doc.layout("FV-B01").query("TEXT")
                  if e.dxf.layer.startswith("FV-S") and e.dxf.insert.y < 500]
        self.assertCountEqual(marked, [layer[3:] for layer in writer.string_layers.values()])
        layers = [e.dxf.layer for sheet in doc.layouts if sheet.name.startswith(("FV-B", "FV-D"))
                  for e in sheet.query("INSERT") if e.dxf.name == "MD_SCHEMA_MODULO"]
        self.assertCountEqual(layers, writer.string_layers.values())
        cells = [a.dxf.text for sheet in doc.layouts if sheet.name.startswith(("FV-A", "FV-C"))
                 for ref in sheet.query("INSERT") for a in ref.attribs]
        for s in built.strings:
            self.assertIn(writer.string_layers[s.label][3:], cells)
            self.assertIn(s.label, cells)

    def test_long_string_jumps_and_neighbour_use_the_plan_tints_and_select_as_a_whole(self):
        p, results, built = row(305, [[0, 2, *range(4, 304)], [1, 3]])
        writer, doc = self.drawing(p, results, built)
        tints = theme_colors.string_tints(theme_colors.PRESETS["indigo"])
        colours = string_routes.string_colours(p, results, [dict(modules=s.keys) for s in built.strings], tints)
        self.assertNotEqual(*colours)
        groups = dict(doc.groups)
        self.assertEqual(len(groups), 2)
        for s, colour in zip(built.strings, colours, strict=True):
            layer = writer.string_layers[s.label]
            self.assertEqual(doc.layers.get(layer).dxf.true_color, int(colour[1:], 16))
            group = groups["STRINGA_" + s.label.replace(".", "-")]
            on_layer = [e for e in doc.modelspace() if e.dxf.layer == layer]
            self.assertEqual(set(group), set(on_layer))
            self.assertTrue(all(e.dxf.color == 256 for e in on_layer))
            self.assertEqual(len([e for e in modules(doc) if e in on_layer]), len(s.modules))
            self.assertEqual(sum(e.dxf.name == "MORSETTO" for e in group if e.dxftype() == "INSERT"), len(s.modules))
            marks = [e for e in group if e.dxftype() == "INSERT" and e.dxf.name.startswith("FV_SIGLA_")]
            self.assertEqual(len(marks), 1)
            self.assertTrue(all(e.dxf.layer == "FV-STRINGHE-NOMI" for e in marks[0].block()))
            self.assertIn(s.label, [e.dxf.text for e in marks[0].virtual_entities() if e.dxftype() == "TEXT"])
            self.assertTrue(any(e.dxf.linetype == "DASHED" for e in group))
        self.assertEqual(sum(e.dxf.layer == "FV-MODULI" for e in modules(doc)), 1)
        block = modules(doc)[0].block()
        self.assertTrue(all(e.dxf.layer == "0" for e in block))
        self.assertTrue(any(e.dxf.color == 0 for e in block.query("LINE LWPOLYLINE")))

    def test_paths_terminal_radius_and_face_change_in_rotated_imports(self):
        p, results, built = row(9, [[0, 1, 3, 5, 6, 8]])
        sf = p.subfields[0]
        other = replace(sf, id="s20", name="Far", building=None)
        p.subfields.append(other)
        near = results[sf.id]
        far = near.modules[5:]
        near.modules = near.modules[:5]
        results[other.id] = SimpleNamespace(modules=far)
        for m in far:
            m.corners = [(x + 600., y + 450.) for x, y in m.corners]
            m.centre = (m.centre[0] + 600., m.centre[1] + 450.)
        s, = built.strings
        s.modules[3:] = [(other.id, m.key, m.centre) for m in (far[0], far[1], far[3])]
        for unit in ("cm", "mm"):
            p.resources["drawing_reference"] = dict(unit=unit, origin=[58000., -36000.], turn=113.)
            writer, doc = self.drawing(p, results, built, frame="imported")
            self.check_corners(writer, doc)
            layer = writer.string_layers[s.label]
            path = [e for e in doc.modelspace().query("LWPOLYLINE") if e.dxf.layer == layer and e.rgb is None]
            self.assertEqual(sum(e.closed for e in path), 1)
            points = [writer.frame.back(*q) for e in path if not e.closed for q in e.get_points("xy")]
            at = 0
            for _, _, centre in s.modules:
                while at < len(points) and math.dist(centre, points[at]) >= .001:
                    at += 1
                self.assertLess(at, len(points))
            marks = doc.modelspace().query('INSERT[name=="MORSETTO"]')
            self.assertEqual(len(marks), len(s.modules))
            for mark, (_, _, centre) in zip(marks, s.modules, strict=True):
                circle, = [e for e in mark.virtual_entities() if e.dxftype() == "CIRCLE"]
                c = circle.dxf.center
                self.assertLess(math.dist(centre, writer.frame.back(c.x, c.y)), .001)
                self.assertAlmostEqual(circle.dxf.radius, writer.u(.1))
            for pole in ("FV_POSITIVO", "FV_NEGATIVO"):
                self.assertEqual(len(doc.modelspace().query(f'INSERT[name=="{pole}"]')), 1)

    def test_options_are_independent_even_for_one_module_and_an_unconnected_string(self):
        p, results, built = row(3, [[0], [1, 2]])
        built.strings[0].inverter = 0
        for part in ("modules", "strings"):
            writer, doc = self.drawing(p, results, built, parts=(part,))
            self.assertEqual(len(writer.string_layers), 2)
            self.assertEqual(len(modules(doc)), 3 if part == "modules" else 0)
            self.assertEqual(writer.strings_drawn, 2 if part == "strings" else 0)
            self.assertEqual(len(doc.modelspace().query('INSERT[name=="MORSETTO"]')), 3 if part == "strings" else 0)
            self.assertEqual(len(dict(doc.groups)), 2)

    def test_manual_string_keeps_the_plan_colour_when_its_first_module_was_lost(self):
        p, results, built = row(4, [range(4)])
        s, = built.strings
        s.run = 0
        runs = [dict(modules=["s1/missing", *s.keys])]
        p.energy["strings"] = {"runs": runs}
        writer, doc = self.drawing(p, results, built)
        tints = theme_colors.string_tints(theme_colors.PRESETS["indigo"])
        colour, = string_routes.string_colours(p, results, runs, tints)
        self.assertEqual(doc.layers.get(writer.string_layers[s.label]).dxf.true_color, int(colour[1:], 16))

    def test_plan_routes_and_dxf_share_neighbours_after_removal_and_filtering(self):
        # The two first keys have the same default tint. Only module 7 makes them neighbours.
        p, results, built = row(10, [[3, 7], [8, 9]])
        a, b = built.strings
        a.run, b.run = 1, 2
        a.optimized = (a.keys[0],)
        p.energy["strings"] = {"runs": [{"modules": []}, *plant.runs_of(built)]}
        options = dict(tool="", chosen=-1, optimizers={}, partial={1: list(a.optimized)})
        editor = plan_wiring.Strings(p, results, {}, options)
        scene = plan_wiring.WiringScene()
        for removed in (False, True):
            with self.subTest(removed=removed):
                if removed:
                    p.subfields[0].removed = [a.modules[1][1]]
                plan = scene.build(editor, .03)
                expected = plan["colours"]
                self.assertEqual(expected[1] == expected[2], removed)
                self.assertEqual(next(label["colour"] for label in plan["names"] if label["run"] == b.run),
                                 expected[b.run])
                routes, _faces = string_routes.routes(p, results)
                self.assertEqual([r.colour for r in routes], expected)
                # A filtered export retains the assignment made for the full plan.
                for strings in ([a, b], [b]):
                    writer, doc = self.drawing(p, results, plant.Plant(strings=strings), parts=("strings",))
                    for s in strings:
                        layer = doc.layers.get(writer.string_layers[s.label])
                        self.assertEqual(layer.dxf.true_color, int(expected[s.run][1:], 16))

    def test_custom_palette_and_missing_first_key_survive_partial_manual_runs(self):
        p, results, built = row(10, [[4, 5], [8, 9]])
        a, b = built.strings
        a.run, b.run = 1, 2
        runs = [{"modules": []}, *plant.runs_of(built)]
        runs[1]["modules"].insert(0, "s1/0:3")
        p.energy["strings"] = {"runs": runs}
        results["s1"].modules.pop(3)
        editor = plan_wiring.Strings(p, results, {}, dict(tool="", chosen=-1, optimizers={}, partial={}))
        custom = ["#123456", "#234567", "#345678", "#456789"]
        palette = theme_colors.string_tints(theme_colors.PRESETS["indigo"])
        for tints in (custom, None):
            plan = plan_wiring.WiringScene().build(editor, .03, tints=tints)
            routes, _faces = string_routes.routes(p, results, tints=tints)
            self.assertEqual([r.colour for r in routes], plan["colours"])
            self.assertEqual(plan["colours"], [custom[0], custom[1], custom[1]] if tints else
                             [palette[0], palette[5], palette[5]])
        scene = plan_wiring.WiringScene()
        self.assertEqual(scene.build(editor, .03)["colours"], scene.build(editor, .12)["colours"])
        editor.draft = [tuple(a.keys[0].split("/", 1))]
        editor.draft_target = (1, 1, a.run)
        self.assertEqual(scene.build(editor, .03, tints=custom)["draftColour"], custom[1])
        writer, doc = self.drawing(p, results, built)
        for s in built.strings:
            self.assertEqual(doc.layers.get(writer.string_layers[s.label]).dxf.true_color,
                             int(plan["colours"][s.run][1:], 16))
        # A proposed string has no persisted run. It starts at the first key actually proposed.
        a.run = -1
        writer, doc = self.drawing(p, results, plant.Plant(strings=[a], auto=True))
        self.assertEqual(doc.layers.get(writer.string_layers[a.label]).dxf.true_color, int(palette[6][1:], 16))

    def test_sheet_key_does_not_cover_single_panel_optimizers(self):
        from ezdxf import bbox
        p, results, built = row(9, [range(9)])
        unit = plant.Unit(1, 0, SimpleNamespace(mppt_count=2), "Test")
        unit.mlpe = SimpleNamespace(per=1, optimizer=SimpleNamespace(name="Solo"),
                                    family=SimpleNamespace(function="optimizer"))
        built.units = [unit]
        writer, doc = self.drawing(p, results, built, parts=("sheet", "strings", "modules"))
        sheet = doc.layout("FV-B01")
        vp = min(sheet.query("VIEWPORT[id!=1]"), key=lambda v: v.dxf.center.y)
        tag, = [e for e in sheet.query("SOLID") if e.dxf.layer == "FV-S01"]
        tag_box = bbox.extents([tag])
        for opt in doc.modelspace().query('INSERT[name=="FV_OTTIMIZZATORE"]'):
            centre = vp.get_transformation_matrix().transform(opt.dxf.insert)
            half = opt.dxf.xscale * vp.get_scale() * .5
            self.assertTrue(abs(centre.y-tag_box.center.y) > half+tag_box.size.y/2 or
                            abs(centre.x-tag_box.center.x) > half+tag_box.size.x/2)

    def test_three_digit_key_leaves_the_optimizer_clear_at_one_to_one_hundred(self):
        from ezdxf import bbox
        from meridiana.app.exchange import dxf_paper, dxf_wiring
        p, results, built = row(1, [[0]])
        writer = dxf_export.Writer(p, results, built)
        writer.setup()
        doc = writer.doc
        dxf_paper.setup(doc)
        doc.layers.add("FV-S100")
        sheet = dxf_paper.page(doc, "FV-B001", True)
        view = dxf_paper.viewport(sheet, (10, 10, 200, 200), (0., 0.), 100, 1)
        device = dxf_wiring.optimizer(writer, "FV-S100", "1.1.1", ([0], (0., .56, 0., 1., 1.1/3), "Opt"))
        dxf_paper.circuit_tag(sheet, view, panel(0, 0., 0.).corners, "S100", "FV-S100", [device])
        tag, = sheet.query("SOLID")
        box = bbox.extents([tag])
        centre = view.get_transformation_matrix().transform(device.dxf.insert)
        self.assertTrue(abs(centre.y-box.center.y) > 11/6 + box.size.y/2 or
                        abs(centre.x-box.center.x) > 11/6 + box.size.x/2)
        self.assertEqual(sheet.query("TEXT").first.dxf.text, "S100")

    def test_only_the_local_sector_is_named_alongside_its_count(self):
        p, results, _ = row(60, [])
        writer, doc = self.drawing(p, results, parts=("modules", "sheet"))
        sectors = [s for s in doc.layouts if s.name.startswith("FV-B")]
        self.assertEqual(len(sectors), 2)
        for sheet in sectors:
            cells = [a.dxf.text for ref in sheet.query("INSERT") for a in ref.attribs]
            self.assertIn(sheet.name[3:], cells)
            self.assertIn("30", cells)
            self.assertNotIn("B01, B02", cells)

    def test_optimizer_pairs_singles_and_partial_coverage(self):
        p, results, built = row(8, [range(5), range(5, 8)])
        a, b = built.strings
        a.optimizer_group_sizes = [2, 1, 2]
        b.inverter = 2
        b.optimized = (b.keys[-1],)
        choice = SimpleNamespace(per=2, optimizer=SimpleNamespace(name="Test Duo"),
                                 family=SimpleNamespace(function="optimizer"))
        built.units = [SimpleNamespace(number=1, optimized=True, choice=choice),
                       SimpleNamespace(number=2, optimized=False, mlpe=choice)]
        writer, doc = self.drawing(p, results, built)
        refs = doc.modelspace().query('INSERT[name=="FV_OTTIMIZZATORE"]')
        self.assertEqual(len(refs), 4)
        self.assertEqual([r.get_attrib_text("STRINGA") for r in refs], [a.label] * 3 + [b.label])
        self.assertTrue(all(r.get_attrib_text("MODELLO") == "Test Duo" for r in refs))
        self.assertAlmostEqual(refs[-1].dxf.insert.x, 7 * 1.2)
        self.assertTrue(all(r.dxf.layer == writer.string_layers[r.get_attrib_text("STRINGA")] for r in refs))
        plugs = doc.modelspace().query('INSERT[name=="MORSETTO"]')
        self.assertEqual(len(plugs), 8)
        for ref in plugs:
            ring, = [e for e in ref.virtual_entities() if e.dxftype() == "CIRCLE"]
            self.assertAlmostEqual(ring.dxf.radius, .1)
            self.assertTrue(all(ref.dxf.insert.distance(opt.dxf.insert) > ring.dxf.radius + .2 for opt in refs))
