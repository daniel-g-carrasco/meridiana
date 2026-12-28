"""GNU gettext set-up. Catalogues live in po/ and are compiled by
tools/compile_po.py (to locale/ in a checkout, to /app/share/locale in the
Flatpak, to share/locale in the Windows build). Source strings are English;
Italian is the first translation.

LANGUAGES is the one list of the languages the program speaks and of what
changes with them outside the catalogues (names, locale, numbers, the manual,
Meridio's phrases, words and voices): the other modules read it, none keeps a
table of its own. A new one: docs/lingue/README.md."""

from __future__ import annotations

import gettext
import os
import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from . import PACKAGE_RESOURCES, REPO_ROOT, TEXTDOMAIN


class Language(NamedTuple):
    name: str           # in the language itself, as the selector lists it
    english: str        # in English, as Meridio's instructions name it
    locale: str         # Qt's and the documents': "it_IT"
    decimal: str = ","  # the decimal mark of number()
    group: str = "."    # the thousands' separator of number()
    # the folder of docs/manuale the manual is read from: Italian at root, translations by language code
    manual: str = "en"
    # Meridio (app/assistant). The short words that tell a text is in this language (languages.detect, R649): the
    # words that carry a sentence and are not words of another («a», «in», «come», «per» are left out)
    words: frozenset = frozenset()
    # the phrases his instructions quote in the language he answers in: a model copies the examples it is given
    phrases: dict = {}
    # the signs the voice says in words (speech.speakable); Italian has its reader of the trade (reading.py)
    says: dict = {}
    # the natural voice (Kokoro): its voices, the default first, and the sentence of its trial; none: the system's
    voices: tuple = ()
    listen: str = ""


# English (the sources) and one language per po/<code>.po, in the selector's order
LANGUAGES = {
    "it": Language(
        "Italiano", "Italian", "it_IT", manual="",
        words=frozenset("il lo la gli le un una uno di da del della dei delle dello degli al alla ai alle che non è "
                        "sono per con anche più questo questa questi quello quella nel nella nei sul sulla ma se ed "
                        "tra fra dove quando perché ogni deve essere ho hai ha abbiamo hanno puoi può già ancora "
                        "molto poi cosa qui sei mio tuo suo".split()),
        phrases={"unknown": "non lo so", "missing": "il progetto non lo dice",
                 "default": "è il valore di serie di Meridiana, non un dato tuo",
                 "masculine": "sono contento, non contenta", "familiar": 'with "tu"',
                 "take_me": '"portami", "mostrami"'},
        # Sara since R492 (Daniel 06/11/2026: Nicola «troppo profonda e scura», «più da bambino»; he chose Sara one
        # semitone up and 1.15 times as fast, the settings' defaults)
        voices=("if_sara", "im_nicola"),
        listen="Ciao, sono Meridio. Il tuo impianto da 45 kWp produce circa 58.000 kWh all'anno."),
    "en": Language(
        "English", "English", "en_GB", ".", ",",
        words=frozenset("the of and is are was were that this these those with for not be by from which when where "
                        "each must should can could would will have has had you your it its there their what why "
                        "how do does than then also only".split()),
        phrases={"unknown": "I don't know", "missing": "the project does not say",
                 "default": "that is Meridiana's default, not a figure of yours", "masculine": "he, not she",
                 "familiar": "informally", "take_me": '"take me to", "show me"'},
        says={"→": ", ", "≥": " at least ", "≤": " at most ", "×": " by ", "±": " plus or minus "},
        voices=("am_michael", "af_heart"),
        listen="Hello, I am Meridio. Your 45 kWp plant makes about 58,000 kWh a year."),
    "de": Language(
        "Deutsch", "German", "de_DE",
        manual="de",
        words=frozenset("der die das den dem des ein eine einen einem und ist sind nicht mit für von auf wird "
                        "werden auch oder bei nach über wenn wie aber noch nur kann muss soll ich sie wir ihr "
                        "dein".split()),
        phrases={"unknown": "ich weiß es nicht", "missing": "das Projekt sagt es nicht",
                 "default": "das ist der Vorgabewert von Meridiana, keine Angabe von Ihnen",
                 "masculine": "er, nicht sie", "familiar": 'with "Sie"', "take_me": '"bring mich zu", "zeig mir"'},
        says={"→": ", ", "≥": " mindestens ", "≤": " höchstens ", "×": " mal ", "±": " plus minus "}),
    # a no-break space for the thousands: the narrow one of fr_FR is missing from some of the program's fonts
    "fr": Language(
        "Français", "French", "fr_FR", ",", "\u00a0",
        manual="fr",
        words=frozenset("les est une et dans pour avec sur que qui pas sont cette ces vous votre nous elle ils aux "
                        "du mais aussi être avoir doit peut quand comment pourquoi je mon ton leur très".split()),
        phrases={"unknown": "je ne sais pas", "missing": "le projet ne le dit pas",
                 "default": "c'est la valeur par défaut de Meridiana, pas un chiffre de vous",
                 "masculine": "il, pas elle", "familiar": 'with "vous"', "take_me": '"emmène-moi à", "montre-moi"'},
        says={"→": ", ", "≥": " au moins ", "≤": " au plus ", "×": " fois ", "±": " plus ou moins "}),
    "es": Language(
        "Español", "Spanish", "es_ES",
        manual="es",
        words=frozenset("el los las unos y es son que para por su sus pero como más este esta estos estas cuando "
                        "donde porque cada debe puede tiene hay muy ya también según usted qué cómo está "
                        "están".split()),
        phrases={"unknown": "no lo sé", "missing": "el proyecto no lo dice",
                 "default": "es el valor predeterminado de Meridiana, no un dato suyo",
                 "masculine": "encantado, no encantada", "familiar": 'with "usted"',
                 "take_me": '"llévame a", "muéstrame"'},
        says={"→": ", ", "≥": " como mínimo ", "≤": " como máximo ", "×": " por ", "±": " más o menos "}),
    "pt": Language(
        "Português (Portugal)", "Portuguese", "pt_PT", ",", "\u00a0",
        manual="pt",
        words=frozenset("uma umas num numa noutro noutra não isto isso essa aquele portanto através porque pelo "
                        "pela pelos pelas são têm está estão haverá pode podem faz fazer fazê-lo só cada "
                        "seu sua aqui onde como já ainda também ali cá connosco consigo convosco".split()),
        phrases={"unknown": "não sei",
                 "missing": "o projeto não o indica",
                 "default": "é o valor predefinido do Meridiana, não um dado do seu projeto",
                 "masculine": "obrigado, não obrigada",
                 "familiar": "with neutral polite phrasing",
                 "take_me": '"leve-me a", "mostre-me"'},
        says={"→": ", ", "≥": " pelo menos ", "≤": " no máximo ", "×": " vezes ", "±": " mais ou menos "}),
    "nl": Language(
        "Nederlands", "Dutch", "nl_NL",
        manual="nl",
        words=frozenset("het een niet geen wordt worden zijn deze die dit daar hier welke hoeveel waarom omdat "
                        "als maar ook nog alleen hebben heeft kan kunnen moet moeten u uw jij jouw je ik zij wij "
                        "van voor bij naar over onder tussen zonder volgens daarmee wijst".split()),
        phrases={"unknown": "ik weet het niet",
                 "missing": "in het project staat het niet",
                 "default": "dat is de standaardwaarde van Meridiana, geen gegeven uit uw project",
                 "masculine": "hij, niet zij",
                 "familiar": "with \"u\"",
                 "take_me": "\"breng me naar\", \"laat me zien\""},
        says={"→": ", ", "≥": " minstens ", "≤": " hoogstens ", "×": " maal ", "±": " plus of min "}),
    "pl": Language(
        "Polski", "Polish", "pl_PL", ",", "\u00a0",
        manual="pl",
        words=frozenset("jest są było będzie nie się to tego tych dla oraz lub albo ale który która które gdy "
                        "kiedy gdzie przez przy pod nad między bez może mogą musi muszą czy już jeszcze właśnie "
                        "każdy każdych także też tylko tutaj tam przed potem ponieważ zatem użytkownik".split()),
        phrases={"unknown": "nie wiem",
                 "missing": "w projekcie nie podano tej informacji",
                 "default": "to domyślna wartość Meridiana, a nie dana z projektu",
                 "masculine": "jestem gotowy, nie gotowa",
                 "familiar": "politely, using \"proszę\" and impersonal constructions",
                 "take_me": "\"przejdź do\", \"pokaż mi\""},
        says={"→": ", ", "≥": " co najmniej ", "≤": " co najwyżej ", "×": " razy ", "±": " plus minus "}),
}


def entry(code: str) -> Language:
    """The entry of LANGUAGES of `code`, English's for one it does not list."""
    return LANGUAGES.get(code, LANGUAGES["en"])

_translation: gettext.NullTranslations = gettext.NullTranslations()


def _locale_dirs():
    yield PACKAGE_RESOURCES / "locale"       # installed wheel
    yield REPO_ROOT / "locale"                # source checkout
    if getattr(sys, "frozen", False):          # the Windows build
        yield Path(getattr(sys, "_MEIPASS", "")) / "share" / "locale"
    for prefix in ("/app", "/usr/local", "/usr"):
        yield Path(prefix) / "share" / "locale"


def _system_languages() -> list[str]:
    """Windows sets none of the variables: the language of its interface
    ("it_IT"), as GTK reads it for its own strings."""
    if os.name != "nt":
        return []
    try:
        import ctypes
        import locale
        name = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())
    except (AttributeError, OSError):
        return []
    return [name] if name else []


def setup(language: str = "") -> None:
    """Load the catalogue for the desktop language, or for `language` (a
    preference: a code of LANGUAGES), if we have one."""
    global _translation
    languages = [language] if language else []
    if not languages:
        for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
            value = os.environ.get(var)
            if value:
                languages = [part.split(".")[0] for part in value.split(":") if part]
                break
        else:
            languages = _system_languages()
    _translation = gettext.NullTranslations()
    for directory in _locale_dirs():
        if gettext.find(TEXTDOMAIN, str(directory), languages=languages or None):
            _translation = gettext.translation(TEXTDOMAIN, str(directory), languages=languages or None)
            break
    for listener in tuple(_listeners):
        listener()


_listeners: list = []


def on_change(listener) -> None:
    """`listener()` after every setup(): the window's QML catalogue follows the language (gui/application.py)."""
    if listener not in _listeners:
        _listeners.append(listener)


def translation_for(language: str) -> gettext.NullTranslations:
    """The catalogue of one language, whatever the desktop language is
    (English has no catalogue: the source strings are returned)."""
    for directory in _locale_dirs():
        if gettext.find(TEXTDOMAIN, str(directory), languages=[language]):
            return gettext.translation(TEXTDOMAIN, str(directory), languages=[language])
    return gettext.NullTranslations()


def qt_catalogue() -> Path | None:
    """The QML's catalogue of the language loaded now: the .qm tools/compile_po.py makes beside the .mo, read by
    Qt's own translator (gui/translator.py); English has one of its plurals alone."""
    for directory in _locale_dirs():
        path = directory / language() / "LC_MESSAGES" / f"{TEXTDOMAIN}.qm"
        if path.is_file():
            return path
    return None


def catalogue() -> gettext.NullTranslations:
    """The catalogue loaded now (setup replaces it), for a bridge that needs its pgettext and ngettext: the QML's."""
    return _translation


def _(message: str) -> str:
    return _translation.gettext(message)


def N_(message: str) -> str:
    return message


def ngettext(singular: str, plural: str, n: int) -> str:
    return _translation.ngettext(singular, plural, n)


def pgettext(context: str, message: str) -> str:
    return _translation.pgettext(context, message)


def npgettext(context: str, singular: str, plural: str, n: int) -> str:
    return _translation.npgettext(context, singular, plural, n)


def language() -> str:
    """The language of the window: the one of the catalogue loaded, English without one."""
    return (_translation.info().get("language") or "en").split("_")[0]


WINDOW_LANGUAGE = "MERIDIANA_WINDOW_LANGUAGE"


def share_with_children() -> None:
    """The language of this window given to the processes it starts (the computation, the tasks), through the
    environment they inherit: their messages speak it too."""
    os.environ[WINDOW_LANGUAGE] = language()


def setup_as_window(default: str = "it") -> None:
    """In a process started by the Qt Quick window: the window's language (share_with_children), else `default`
    (a worker started by a test or a tool on its own)."""
    setup(os.environ.get(WINDOW_LANGUAGE) or default)


def current() -> Language:
    """The entry of LANGUAGES of the window's language, English's for one it does not list."""
    return entry(language())


def number(value: float, decimals: int | None = 2, sign: bool = False, grouping: bool = False) -> str:
    """A measure as the language of the window writes it: 3,58 in Italian, 3.58 in English; with grouping
    12.345,6 and 12,345.6. The spin boxes follow the same language (app.py sets Qt's default locale).
    `decimals` None: as many as the value has, up to six figures (Python's «g»: 450, 13,5, 0,045), for a value read
    from a file and said back as it was written. Every number in a text for the user comes through here (r35-segni,
    Daniel 14/11/2026: «centralizziamo»; guard numeri_a_mano in tests/quick/sistema/test_riordino.py)."""
    shape = "g" if decimals is None else f".{decimals}f"
    text = f"{value:{'+' if sign else ''}{',' if grouping else ''}{shape}}"
    here = current()
    return text.translate(str.maketrans({",": here.group, ".": here.decimal}))


# Symbols whose written form depends on the language. The other SI symbols and
# the separators in compound units (kWh/kWp, €/kWp/a) keep their spelling.
_UNIT_SYMBOLS = ("DC/AC", "DC", "AC", "kWp", "Wp")
_UNIT_PATTERN = re.compile(r"\b(?:" + "|".join(map(re.escape, _UNIT_SYMBOLS)) + r")\b")


@lru_cache(maxsize=8)
def _unit_labels(translation: gettext.NullTranslations) -> dict[str, str]:
    return {part: translation.pgettext("unit", part) for part in _UNIT_SYMBOLS}


def unit_label(symbol: str) -> str:
    """The display spelling of a unit or compound unit, from the shared Python and QML catalogue."""
    labels = _unit_labels(_translation)
    return _UNIT_PATTERN.sub(lambda match: labels[match[0]], symbol)


@lru_cache
def unit_spellings(symbol: str) -> frozenset[str]:
    """The canonical symbol and its written forms, accepted when pasting or typing quantities."""
    return frozenset([symbol, *(translation_for(code).pgettext("unit", symbol) for code in LANGUAGES)])


def count(n: int) -> str:
    """A number as the locale writes it (1.200 in Italian, 1,200 in
    English), for the texts that show counts."""
    try:
        return f"{n:n}"
    except ValueError:
        return str(n)
