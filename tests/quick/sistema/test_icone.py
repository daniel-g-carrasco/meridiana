"""The window's icons (gui/style/icons.py; Daniel 22/11/2026, study meridiana-prove/studio-icone): Phosphor Duotone and
Meridiana's photovoltaic signs on the same grid, one list of names, the second layer in the theme's colour.

- every name of NAMES is a Duotone drawing shipped, with its Light weight, and only those drawings are shipped;
- every choice of the Icons group (stroke, its colour, the second colour) draws every icon;
- the window asks only for names of the list (the QML, the bars, the File page's tiles, the project's tree);
- no bar has the same icon on two different commands (Daniel, piano.md: «una prova che vieti la stessa icona su due
  comandi della stessa barra»);
- nothing of Lucide is left.

    python -m unittest quick.sistema.test_icone
"""
import re
import unittest

import _setup
from PySide6.QtGui import QColor

from meridiana.app.interface import phases, theme_colors
from meridiana.gui.style import icons

setUpModule = _setup.keep_global_state

ROOT = _setup.ROOT
SRC = ROOT / "src" / "meridiana"
DATA = ROOT / "data" / "icons"
# a quoted icon name in an expression, not one compared with (`=== "cards" ?`) or an argument (`startsWith("error")`)
QUOTED = re.compile(r'(?<![=!]=\s)(?<![=!]==\s)(?<!\()"([a-z0-9_-]+)"(?!\s*[?=!])')
# a drawing of the provider's own (`"symbol:" + level`): its words are no icon names
DRAWN = re.compile(r'"(symbol|control|mark|sign|field|progress):"\s*\+')


def sign(name):
    """What the user sees of a name: its drawing, and whether it is mirrored."""
    return icons.NAMES[name], name in icons.MIRRORED


def qml_names():
    """(file, name) of every literal icon name in the QML: after `iconName:` or in the `name:` of an Icon."""
    found = []
    for path in sorted((SRC / "gui" / "qml").rglob("*.qml")):
        text = path.read_text(encoding="utf-8")
        expressions = re.findall(r"\biconName\s*:\s*([^;\n]+)", text)
        expressions += re.findall(r"\bIcon\s*\{[^{}]*?\bname\s*:\s*([^;\n}]+)", text)
        for expression in expressions:
            if not DRAWN.search(expression):
                found += [(path.name, n) for n in QUOTED.findall(expression)]
    return found


class Shipped(unittest.TestCase):
    def test_every_name_is_a_duotone_drawing_shipped_with_its_light_weight(self):
        for name, art in sorted(icons.NAMES.items()):
            with self.subTest(name=name):
                text = icons.file(art).read_text(encoding="utf-8")
                self.assertTrue(text.startswith("<svg") and 'viewBox="0 0 256 256"' in text)
                self.assertIn('fill="currentColor"', text)
                self.assertEqual(text.count('opacity="0.2"'), 1, "one second layer, as in Phosphor Duotone")
                light = icons.file(art, "light").read_text(encoding="utf-8")
                if art in icons.FV:     # Meridiana's own Light carries the Duotone's layer, so it reads alone too
                    layer = re.search(r'<[^<>]*opacity="0\.2"[^<>]*/>', text).group(0)
                    self.assertEqual(light.count('opacity="0.2"'), 1)
                    self.assertIn(layer, light)
                else:                   # Phosphor's Light goes over the Duotone's layer: none of its own
                    self.assertNotIn("opacity", light)
                self.assertEqual(icons.drawing(name, "light").count(b'opacity="0.2"'), 1, "one layer, never two")
        with self.assertRaises(KeyError):
            icons.drawing("mouse-pointer-2")

    def test_only_the_drawings_of_the_list_and_the_licence_are_shipped(self):
        weights = ("duotone", "light")
        self.assertEqual({p.name for p in (DATA / "phosphor").iterdir()},
                         {f"{d}-{w}.svg" for d in icons.DRAWINGS - icons.FV for w in weights} | {"LICENSE"})
        self.assertEqual({p.name for p in (DATA / "fv").iterdir()}, {f"{d}-{w}.svg" for d in icons.FV for w in weights})
        self.assertLessEqual(icons.FV, icons.DRAWINGS, "every photovoltaic sign has a name")
        self.assertIn("Copyright (c) 2023 Phosphor Icons", (DATA / "phosphor" / "LICENSE").read_text(encoding="utf-8"))
        self.assertEqual(sorted(p.name for p in DATA.iterdir()), ["fv", "hicolor", "phosphor"])
        attributions = (ROOT / "ATTRIBUTIONS.md").read_text(encoding="utf-8")
        self.assertIn("`@phosphor-icons/core` 2.1.1", attributions)
        self.assertIn("`data/icons/phosphor/LICENSE`", attributions)

    def test_the_ridge_is_r01_s_with_its_dots(self):
        # Daniel 22/11/2026: «il colmo è più bello nella versione R01, con i pallini sopra il colmo più visibili»
        self.assertEqual(icons.file("colmo").read_text(encoding="utf-8").count("<circle"), 2)

    def test_nothing_of_lucide_is_left(self):
        self.assertNotIn("lucide", (ROOT / "ATTRIBUTIONS.md").read_text(encoding="utf-8").lower())
        for path in [*SRC.rglob("*.py"), *SRC.rglob("*.qml")]:
            code = [line for line in path.read_text(encoding="utf-8").splitlines()
                    if not line.lstrip().startswith(("//", "#"))]
            self.assertNotIn("lucide", "\n".join(code).lower(), path.name)


class Colours(unittest.TestCase):
    def setUp(self):
        _setup.qt_or_skip()

    def test_every_choice_of_the_icons_group_draws_every_icon(self):
        from PySide6.QtCore import QByteArray
        from PySide6.QtSvg import QSvgRenderer
        t = theme_colors.derive(theme_colors.seed_for("indigo"), False, "meridiana").tokens
        one = {art: name for name, art in icons.NAMES.items()}
        for art, name in sorted(one.items()):
            for weight in ("regular", "light"):
                for ink in theme_colors.ICON_INKS:
                    for choice in theme_colors.ICON_DUO:
                        color = QColor(theme_colors.icon_ink(ink, choice, False, t["text"]))
                        duo = QColor(theme_colors.qt_hex(theme_colors.icon_duo(choice, False)))
                        text = icons.svg(name, color, duo, weight)
                        with self.subTest(drawing=art, weight=weight, ink=ink, choice=choice):
                            self.assertEqual(text.count(b'opacity="0.3"'), 1, "one second layer")
                            self.assertNotIn(b"currentColor", text)
                            self.assertTrue(QSvgRenderer(QByteArray(text)).isValid())
            self.assertNotEqual(icons.drawing(name, "light"), icons.drawing(name), art)

    def test_the_second_layer_takes_the_theme_s_colour(self):
        for choice in theme_colors.ICON_DUO:
            for dark in (False, True):
                duo = QColor(theme_colors.qt_hex(theme_colors.icon_duo(choice, dark)))
                text = icons.svg("settings", QColor("#123456"), duo).decode()
                self.assertIn(f'fill="{theme_colors.ICON_DUO[choice]["dark" if dark else "light"]}" opacity="0.3"', text)
                self.assertNotIn("currentColor", text)
                self.assertIn("#123456", text)

    def test_the_theme_hands_the_choices_to_every_icon(self):
        from meridiana.gui.backend.tokens import ThemeTokens
        theme = ThemeTokens()
        self.assertEqual(theme.icon["STROKE"], "light")           # Thin, Soft, Neutral: the defaults (Daniel 22/11/2026)
        self.assertEqual(theme.colors["icon_ink"].lower(), theme_colors.ICON_INK["neutral"]["light"])
        theme.configure({"icon_stroke": "auto", "icon_ink": "full", "icon_duo": "warm"})
        self.assertEqual((theme.icon["STROKE"], theme.icon["LIGHT_FROM"]), ("auto", icons.LIGHT_FROM))
        self.assertEqual(theme.colors["icon_ink"], theme.colors["text"])
        self.assertEqual(QColor(theme.colors["icon_duo"]).name(), theme_colors.ICON_DUO["warm"]["light"])
        with self.assertRaises(ValueError):
            theme.configure({"iconDuo": "blue"})


class WhatTheWindowAsks(unittest.TestCase):
    def test_the_window_asks_only_for_names_of_the_list(self):
        from meridiana.gui.backend.plan import VIEW_ICONS, VIEW_TOOLS
        asked = qml_names()
        asked += [("phases.py", t.icon or t.command) for p in phases.phases() for t in p.tools(every=True)]
        asked += [("plan.py", VIEW_ICONS.get(k, k)) for group in VIEW_TOOLS for k in group]
        files = (SRC / "gui" / "backend" / "files.py").read_text(encoding="utf-8")
        asked += [("files.py", n) for n in re.findall(r"\btile\('[a-z_]+', '([a-z0-9_-]+)'", files)]
        tree = (SRC / "gui" / "backend" / "project_tree.py").read_text(encoding="utf-8")
        asked += [("project_tree.py", n) for n in re.findall(r'\badd\("[a-z]+", [^,]+, [^,]+, "([a-z0-9_-]+)"', tree)]
        self.assertGreater(len(asked), 150)
        self.assertEqual([f"{where}: {name}" for where, name in asked if name not in icons.NAMES], [])

    def test_no_bar_has_one_icon_on_two_commands(self):
        from meridiana.gui.backend.plan import VIEW_ICONS, VIEW_TOOLS
        bars = {f"phase {p.id}": {t.command: t.icon or t.command for t in p.tools(every=True)}
                for p in phases.phases()}
        bars["the plan's view bar"] = {k: VIEW_ICONS.get(k, k) for group in VIEW_TOOLS for k in group}
        for name in ("View3D/SceneToolbar.qml", "View3D/SunBar.qml"):
            text = (SRC / "gui" / "qml" / "Meridiana" / name).read_text(encoding="utf-8")
            bars[name] = {n: n for e in re.findall(r"\biconName\s*:\s*([^;\n]+)", text) for n in QUOTED.findall(e)}
        # the kit's bar (the three panels' buttons) and the window's own in it (help, Meridio, the padlock of an assistant
        # trusted for the session, backend/mcp_link.py)
        shell = SRC / "gui" / "qml" / "Meridiana" / "Shell"
        status = (shell.parents[1] / "Casa/Shell/StatusBar.qml").read_text(encoding="utf-8") + (shell / "Workbench.qml").read_text(encoding="utf-8")
        bars["the status bar"] = {n: n for n in re.findall(r'(?:StatusButton|PanelButton) \{[^}]*?iconName: "([a-z0-9_-]+)"', status)}
        self.assertEqual(len(bars["the status bar"]), 6)
        for bar, commands in bars.items():
            seen = {}
            for command, name in commands.items():
                with self.subTest(bar=bar, command=command):
                    self.assertNotIn(sign(name), seen, f"{command} and {seen.get(sign(name))}")
                    seen[sign(name)] = command


if __name__ == "__main__":
    unittest.main()
