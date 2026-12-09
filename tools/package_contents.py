"""What the Windows bundle must and must not contain, in one place for build.ps1 and the release workflow.

    python tools/package_contents.py dist/Meridiana/_internal

Exit code 0 when every path of MUST is there and none of MUST_NOT is; the size of the folder is printed last.
The packages the bundle is built from are the ones of requirements.txt (`pip install -r requirements.txt` plus the
PyInstaller of the workflow); what is left out on purpose is in build-aux/windows/meridiana.spec.
"""
from __future__ import annotations

import sys
from pathlib import Path

MUST = (
    "PySide6/translations/qtbase_it.qm",
    "PySide6/qml/QtQuick3D/qmldir",
    "PySide6/qml/QtQuick3D/Helpers/qmldir",
    "PySide6/plugins/platforms/qwindows.dll",
    "PySide6/plugins/texttospeech/qtexttospeech_sapi.dll",       # Meridio's voice: found only if the voice module is in
    "PySide6/plugins/multimedia/windowsmediaplugin.dll",
    "share/locale/it/LC_MESSAGES/meridiana.mo",
    "share/fonts/inter/Inter-Regular.ttf",
    "share/icons/phosphor/map-trifold-duotone.svg",
    "share/icons/fv/colmo-duotone.svg",
    "share/manuale/README.md",
    "meridiana/gui/paper/ReportScene.qml",
    "meridiana/gui/qml/Meridiana/Shell/Workbench.qml",
    "meridiana/data/catalog/data/modules_cec.json.gz",
    "meridiana/app/assistant/kokoro_worker.py",
    "onnxruntime/capi/onnxruntime_providers_shared.dll",
    "meridiana/app/report/lo_measure.py",
    "pvlib/data/LinkeTurbidities.h5",
)
MUST_NOT = (
    "PySide6/Qt6WebEngineCore.dll",
    "PySide6/qml/QtWebEngine",
    "PySide6/Qt63DRender.dll",
    "PySide6/Qt6Charts.dll",
    "PySide6/avcodec-*.dll",
    "PySide6/plugins/qmltooling",
    "PySide6/plugins/texttospeech/qtexttospeech_mock.dll",
)


def check(internal: Path) -> list[str]:
    """The problems found, one line each (empty when the bundle holds what it should and nothing it must not)."""
    problems = [f"missing: {internal / name}" for name in MUST if not (internal / name).exists()]
    problems += [f"must not be there: {found}" for name in MUST_NOT for found in sorted(internal.glob(name))]
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    internal = Path(argv[1])
    problems = check(internal)
    for line in problems:
        print(line, file=sys.stderr)
    bundle = internal.parent
    size = sum(path.stat().st_size for path in bundle.rglob("*") if path.is_file())
    print(f"bundle: {size / 2**20:,.0f} MB")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
