#!/usr/bin/env python3
"""The PNG sizes of the app icon, from the scalable one in data/icons/hicolor/scalable/apps (drawn by Qt, as
make_ico.py does):

  data/icons/hicolor/<N>x<N>/apps/<APP_ID>.png   for N in 64, 128, 256
  site/icon.png                                   the 256 one, for the site and the Flatpak page

    python tools/make_icons.py

The scalable SVG is the master: edit it, run this, commit both.

And the window's icons (gui/style/icons.py), from the study's sources:

  data/icons/phosphor/<drawing>-duotone.svg, -light.svg   the drawings of NAMES, copied unchanged from
                                                           @phosphor-icons/core 2.1.1 (assets/duotone, assets/light),
                                                           with its LICENSE
  data/icons/fv/<drawing>-duotone.svg, -light.svg         Meridiana's own signs, from the study's sketches (R02, the
                                                           ridge from R01, the load curve from R07, the
                                                           pitch, the canopy and the four sheets from R08); the light one with the same second
                                                           layer and Phosphor Light's stroke (12 of 256)

    python tools/make_icons.py symbols [STUDY]     STUDY: meridiana-prove/studio-icone (fonte/package, bozzetti*)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_ico import ROOT, SVG, render_png  # noqa: E402

from meridiana import APP_ID  # noqa: E402  (make_ico put src/ on the path)

SIZES = (64, 128, 256)
STUDY = ROOT.parent / "meridiana-prove" / "studio-icone"
LIGHT_STROKE = (b'stroke-width="16"', b'stroke-width="12"')


def symbols(study: Path) -> int:
    """Copy the drawings NAMES asks for, and only them, into data/icons/phosphor and data/icons/fv."""
    from meridiana.gui.style.icons import DRAWINGS, FV
    package = study / "fonte" / "package"
    for folder in ("phosphor", "fv"):
        out = ROOT / "data" / "icons" / folder
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.svg"):
            old.unlink()
    (ROOT / "data" / "icons" / "phosphor" / "LICENSE").write_bytes((package / "LICENSE").read_bytes())
    for drawing in sorted(DRAWINGS - FV):
        for weight in ("duotone", "light"):
            name = f"{drawing}-{weight}.svg"
            (ROOT / "data" / "icons" / "phosphor" / name).write_bytes((package / "assets" / weight / name).read_bytes())
    drawn = [study / f"quotario-e-meridiana_{r}" / "bozzetti" for r in ("R08", "R07")]    # the newest first
    for drawing in sorted(DRAWINGS & FV):
        source = next((d for d in drawn if (d / f"{drawing}-light.svg").exists()), None)
        if source is not None:      # an approved R07/R08: both weights drawn, the Light with its layer
            duotone = (source / f"{drawing}-duotone.svg").read_bytes()
            light = (source / f"{drawing}-light.svg").read_bytes()
        else:
            sketch = study / ("bozzetti" if drawing == "colmo" else "bozzetti-R02") / f"{drawing}-duotone.svg"
            duotone = sketch.read_bytes()
            light = duotone.replace(*LIGHT_STROKE)   # the second layer stays: the Light file reads alone too
        (ROOT / "data" / "icons" / "fv" / f"{drawing}-duotone.svg").write_bytes(duotone)
        (ROOT / "data" / "icons" / "fv" / f"{drawing}-light.svg").write_bytes(light)
    print(f"{len(DRAWINGS - FV)} Phosphor drawings, {len(DRAWINGS & FV)} of Meridiana's own")
    return 0


def main() -> int:
    if sys.argv[1:2] == ["symbols"]:
        return symbols(Path(sys.argv[2]) if len(sys.argv) > 2 else STUDY)
    for size in SIZES:
        png = render_png(SVG, size)
        out = ROOT / "data" / "icons" / "hicolor" / f"{size}x{size}" / "apps" / f"{APP_ID}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(png)
        print(out.relative_to(ROOT))
        if size == 256 and (ROOT / "site").is_dir():
            (ROOT / "site" / "icon.png").write_bytes(png)
            print("site/icon.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
