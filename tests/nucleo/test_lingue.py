"""A language of the program is whole or it is not listed: its catalogue, its glossary, Meridio's phrases and its
numbers (docs/lingue/README.md)."""
import unittest

from PySide6.QtCore import QTranslator

import _setup  # noqa: F401
from meridiana import i18n
from meridiana.app.assistant import languages, persona, speech

OTHERS = [code for code in i18n.LANGUAGES if code not in ("en", "it")]
# the Italian rules stay Italian in every language: the word each says it with, and where it must be
ITALIAN = {"de": "italien", "fr": "italien", "es": "italian", "pt": "italian", "nl": "italiaan", "pl": "włosk"}
NATIONAL = ("Fire brigade", "3. Fire safety", "Activity subject to fire-brigade control: guidelines DCPREV 14030/2025",
            "Activity not subject to fire-brigade control")


class LanguagesTest(unittest.TestCase):
    def setUp(self):
        kept = i18n._translation
        self.addCleanup(setattr, i18n, "_translation", kept)

    def test_every_language_loads_its_catalogue_and_writes_its_numbers(self):
        for code, language in i18n.LANGUAGES.items():
            with self.subTest(code):
                i18n.setup(code)
                self.assertEqual(i18n.language(), code, "run tools/compile_po.py")
                self.assertEqual(i18n.current(), language)
                self.assertEqual(i18n.number(12345.5, 1, grouping=True),
                                 f"12{language.group}345{language.decimal}5")

    def test_report_cover_uses_the_peak_power_symbol_of_each_language(self):
        from types import SimpleNamespace
        from meridiana.app.report.compose import _what

        simulation = SimpleNamespace(p_stc_kw=15, energy_kwh=23000, pr=0.8)
        for code in i18n.LANGUAGES:
            with self.subTest(code):
                i18n.setup(code)
                cover = _what(SimpleNamespace(subfields=[]), {"sim": simulation}, None)
                expected = "kWc" if code == "fr" else "kWp"
                self.assertIn(f"{i18n.number(15, 2)} {expected}", cover)

    def test_power_field_accepts_french_peak_units(self):
        from meridiana.app.interface.quantity import parse

        for code in i18n.LANGUAGES:
            with self.subTest(code):
                i18n.setup(code)
                self.assertEqual(parse("1 kWc + 500 Wc", "power", "kWp"), 1.5)
                self.assertEqual(parse("2 kWp", "power", "kWc"), 2.0)

    def test_unit_symbols_match_in_python_and_qml(self):
        symbols = ("kWp", "Wp", "DC", "AC", "DC/AC")
        forms = {
            "it": symbols,
            "en": symbols,
            "de": symbols,
            "fr": ("kWc", "Wc", "CC", "CA", "CC/CA"),
            "es": ("kWp", "Wp", "CC", "CA", "CC/CA"),
            "pt": ("kWp", "Wp", "CC", "CA", "CC/CA"),
            "nl": symbols,
            "pl": symbols,
        }
        self.assertEqual(set(forms), set(i18n.LANGUAGES))
        for code, labels in forms.items():
            with self.subTest(code):
                i18n.setup(code)
                translator = QTranslator()
                self.assertTrue(translator.load(str(i18n.qt_catalogue())))
                for symbol, label in zip(symbols, labels, strict=True):
                    self.assertEqual(i18n.unit_label(symbol), label)
                    translated = translator.translate("", symbol, "unit")
                    self.assertEqual((translated or symbol) if code == "en" else translated, label)
                self.assertIn(labels[2], i18n._("DC energy, kWh"))
                self.assertIn(labels[3], i18n._("AC rating, kW"))
                self.assertEqual(i18n.unit_label("kWh/kWp"), f"kWh/{labels[0]}")
                self.assertEqual(i18n.unit_label("€/kWp/a"), f"€/{labels[0]}/a")

    def test_the_qml_takes_the_french_plural(self):
        """French says the singular for 0 too: Qt's rule in the .qm answers as gettext does."""
        i18n.setup("fr")
        translator = QTranslator()
        self.assertTrue(translator.load(str(_setup.ROOT / "locale" / "fr" / "LC_MESSAGES" / "meridiana.qm")),
                        "run tools/compile_po.py")
        for n, shown in ((0, "{n} module"), (1, "{n} module"), (2, "{n} modules")):
            with self.subTest(n):
                self.assertEqual(i18n.ngettext("{n} module", "{n} modules", n), shown)
                self.assertEqual(translator.translate("", "{n} module", "{n} modules", n), shown)

    def test_the_qml_takes_the_polish_plural(self):
        """Gettext and Qt select the same three Polish forms, including the teens."""
        i18n.setup("pl")
        translator = QTranslator()
        self.assertTrue(translator.load(str(_setup.ROOT / "locale" / "pl" / "LC_MESSAGES" / "meridiana.qm")),
                        "run tools/compile_po.py")
        for n, form in ((0, "modułów"), (1, "moduł"), (2, "moduły"), (4, "moduły"), (5, "modułów"),
                        (12, "modułów"), (14, "modułów"), (21, "modułów"), (22, "moduły"), (112, "modułów")):
            with self.subTest(n):
                shown = "{n} " + form
                self.assertEqual(i18n.ngettext("{n} module", "{n} modules", n), shown)
                self.assertEqual(translator.translate("", "{n} module", "{n} modules", n), shown)

    def test_meridio_has_what_each_language_needs(self):
        english = i18n.LANGUAGES["en"]
        for code, language in i18n.LANGUAGES.items():
            with self.subTest(code):
                self.assertEqual(set(language.phrases), set(english.phrases))
                self.assertTrue(language.words)
                if code != "it":            # Italian has its reader of the trade (reading.py)
                    self.assertEqual(set(language.says), set(english.says))
                self.assertIn(language.english, persona.system(lang=code))
                self.assertEqual(bool(language.voices), bool(language.listen))

    def test_meridio_tells_each_language_from_its_words(self):
        samples = {"it": "il progetto non lo dice e questo è quello che deve essere",
                   "en": "the project does not say and this is what it must be",
                   "de": "das Projekt sagt es nicht und das ist was es sein muss",
                   "fr": "le projet ne le dit pas et c'est ce qui doit être dans votre plan",
                   "es": "el proyecto no lo dice y es lo que debe ser para usted",
                   "pt": "o projeto não diz isto, mas pode fazê-lo porque é uma opção",
                   "nl": "het project vermeldt dit niet, maar u kunt het in uw instellingen aanpassen",
                   "pl": "w projekcie nie podano tych danych, ponieważ można je jeszcze uzupełnić"}
        self.assertEqual(set(samples), set(i18n.LANGUAGES))
        for code, text in samples.items():
            with self.subTest(code):
                self.assertEqual(languages.detect(text), code)

    def test_the_voice_says_the_signs_in_the_language(self):
        self.assertIn("mindestens", speech.speakable("U ≥ 5 V", "de"))
        self.assertIn("at least", speech.speakable("U ≥ 5 V", "xx"))     # one it does not list: English
        self.assertEqual(speech.default_voice("de"), speech.default_voice("en"))
        self.assertEqual(speech.voice_for("it", "im_nicola"), "im_nicola")
        self.assertEqual(speech.voice_for("de", "im_nicola"), speech.default_voice("en"))

    def test_the_italian_fire_rules_are_said_italian(self):
        for code in OTHERS:
            i18n.setup(code)
            for message in NATIONAL:
                with self.subTest(code, message=message):
                    self.assertIn(ITALIAN[code], i18n._(message).lower())

    def test_every_other_language_has_its_glossary(self):
        for code in OTHERS:
            with self.subTest(code):
                self.assertTrue((_setup.ROOT / "docs" / "lingue" / f"{code}.md").is_file())


if __name__ == "__main__":
    unittest.main()
