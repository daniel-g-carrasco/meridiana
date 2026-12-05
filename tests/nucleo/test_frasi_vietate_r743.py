"""R743 (Daniel 22/11/2026: «devi piantarla di inserire testi ridondanti che sembrano che stia parlando tu a me,
questo è un programma»): the sentences taken away do not come back, in the code nor in the catalogues. The census
is in docs/revisioni/r48-indice.md."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GONE = ["as the PDF will have them", "Numbers up to date.", "the numbers answer for the plant as it is now",
        "{date}: it answers for the project"]


class Gone(unittest.TestCase):
    def test_the_sentences_taken_away_are_nowhere(self):
        files = [*ROOT.glob("src/meridiana/**/*.py"), *ROOT.glob("src/meridiana/**/*.qml"), *ROOT.glob("po/*.po")]
        found = [(str(f.relative_to(ROOT)), s) for f in files for s in GONE
                 if s in f.read_text(encoding="utf-8", errors="replace")]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
