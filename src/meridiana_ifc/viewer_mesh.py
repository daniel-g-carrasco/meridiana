"""Prepare an IFC for the read-only viewer in a cancellable child process."""
import sys

from . import ifc_mesh, ifc_scan, inspection


def main(path, target):
    scan = ifc_scan.scan(path, workers=1)
    mesh = ifc_mesh.build(scan)
    if not len(mesh["faces"]):
        raise ValueError("No supported IFC geometry")
    mesh["inspection"] = inspection.encode(scan)
    ifc_mesh.save(target, mesh)


if __name__ == "__main__":
    main(*sys.argv[1:])
