"""No surface is multisampled with more than four samples (07/12/2026).

Resolving an 8 sample surface crashed Intel's Direct3D 11 driver (igd10um64xe.dll 32.0.101.7092, Iris Xe): Meridiana
closed by itself, with no message, while its window drew its first frame. Meridio's layer was the 8 sample one;
the report's 3D asked for as many (docs/revisioni/meridiana-chiusure-20261207_R01.md).
"""
import re
import unittest

import _setup

from meridiana.app.interface.view_colours import Annotation

GUI = _setup.ROOT / "src" / "meridiana" / "gui"


class MultisamplingTest(unittest.TestCase):
    def test_the_programs_sample_count_is_at_most_four(self):
        self.assertLessEqual(Annotation.SAMPLES, 4)

    def test_every_surface_takes_it(self):
        wrong = []
        for file in sorted(GUI.rglob("*.qml")):
            for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
                code = line.split("//")[0]
                samples = re.search(r"(?:^|[{;])\s*(?:layer\.)?samples\s*:\s*([^;{}]+)", code)
                if ((samples and samples.group(1).strip() != "Theme.annotation.SAMPLES")
                        or "SceneEnvironment.VeryHigh" in code):
                    wrong.append(f"{file.relative_to(GUI).as_posix()}:{number}: {line.strip()}")
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
