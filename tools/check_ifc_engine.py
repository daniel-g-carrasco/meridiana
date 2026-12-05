"""Smoke test for a consumer with only meridiana_ifc and its dependencies installed."""

import argparse
import importlib.util
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


def check(path: Path, parallel: bool) -> None:
    from meridiana_ifc import build_mesh, load_mesh, mesh_piece, open_ifc, save_mesh

    for name in ("meridiana", "PySide6", "pvlib", "ifcopenshell"):
        assert importlib.util.find_spec(name) is None, name

    seen = []

    def progress(fraction, phase):
        seen.append((fraction, phase))

    # Force small pieces so the tiny fixture exercises the real Windows spawn path.
    with patch("meridiana_ifc.ifc_scan.SMALL_FILE", 0), patch("meridiana_ifc.ifc_scan.PIECE", 400):
        scan = open_ifc(path, workers=2 if parallel else 1, progress=progress)
    assert scan.workers == (2 if parallel else 1)
    assert seen[0] == (0.0, "scan") and seen[-1] == (1.0, "solids")
    assert [f for f, _ in seen] == sorted(f for f, _ in seen)

    assert (scan.schema, scan.unit_m) == ("IFC4", 0.001)
    assert {element.id for element in scan.elements} == {37, 55}
    slab, terrain = sorted(scan.elements, key=lambda element: element.id)
    assert (slab.guid, slab.cls, slab.name) == ("0000000000000000000006", "IFCSLAB", "Steel grating")
    assert (terrain.guid, terrain.cls) == ("0000000000000000000008", "IFCGEOGRAPHICELEMENT")
    assert slab.grating and terrain.terrain
    assert (slab.building, slab.storey_id, slab.storey, slab.storey_z, slab.group) == (13, 23, "Upper", 3.0, 37)
    assert terrain.building is None and terrain.storey_id is None
    assert scan.buildings == {13: "Hall"}
    assert scan.storeys == {23: ("Upper", 3.0)}
    assert scan.levels == {23: 4.0}
    assert open_ifc(path, cancelled=lambda: True).elements == []

    triangles = scan.triangles(37)
    assert triangles.shape == (12, 3, 3)
    np.testing.assert_allclose(np.unique(triangles.reshape(-1, 3), axis=0),
                               list(product((11.5, 12.5), (23.0, 25.0), (4.5, 5.0))))
    terrain_triangles = scan.triangles(55)
    np.testing.assert_allclose(terrain_triangles, [[[0, 0, 1], [40, 0, 1], [0, 40, 1]]])

    with TemporaryDirectory() as folder:
        archive = Path(folder) / "slab.npz"
        save_mesh(archive, build_mesh(scan, only={37}))
        mesh = load_mesh(archive)
        assert mesh["gratings"].tolist() == [37]
        vertices, faces, colour = mesh_piece(mesh, 0)
        np.testing.assert_allclose(vertices[faces] + mesh["centre"], triangles)
        np.testing.assert_allclose(colour, (0.25, 0.5, 0.75, 0.5))
        assert len(mesh_piece(mesh, 0, skip=[37])[1]) == 0
    print(f"OK: {scan.schema}, {scan.workers} worker(s), 2 elements, 13 triangles in metres")


def check_opening(path: Path) -> None:
    from meridiana_ifc import open_ifc

    scan = open_ifc(path)
    assert scan.schema == "IFC2X3"
    wall = next(element for element in scan.elements if element.name == "Muro con finestra")
    a, b, c = scan.triangles(wall.id).transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1).sum() / 2
    np.testing.assert_allclose(area, 26.0, rtol=0.01)
    print("OK: IFC2X3, wall with an opening, 26 m² of faces")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--cuts", type=Path, help="synthetic IFC2X3 with the wall opening")
    parser.add_argument("--parallel", action="store_true")
    args = parser.parse_args()
    check(args.file, args.parallel)
    if args.cuts:
        check_opening(args.cuts)
