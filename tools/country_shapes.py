"""Rebuild the offline selector from Natural Earth admin-0, 1:10m, public domain.

Pass the unmodified GeoJSON from https://github.com/nvkelso/natural-earth-vector/
blob/v5.1.2/geojson/ne_10m_admin_0_countries.geojson as the only argument.
Automatic selection deliberately excludes overseas territories with different
time zones or legal regimes. Explicit selection is always possible.
"""
import gzip
import hashlib
import json
from pathlib import Path
import sys


SOURCE_SHA256 = "239eec57ac17f100a11e2536cffc56752c318b50ae765b0918ff7aab4ce8f255"
CODES = dict(pl="POL", it="ITA", at="AUT", be="BEL", ch="CHE", de="DEU", es="ESP",
             fr="FRA", gb="GBR", nl="NLD", pt="PRT")
DEST = Path(__file__).resolve().parents[1] / "src/meridiana/core/rules/country_shapes.json.gz"


def territory(code, geometry):
    if code not in {"pt", "es", "nl", "fr"}:
        return geometry
    # Select complete components, never clip a national border. Exclude the
    # Portuguese archipelagos, Canaries, overseas France and Caribbean NL.
    parts = [polygon for polygon in geometry["coordinates"]
             if polygon[0][0][0] > -10 and polygon[0][0][1] > 35]
    if not parts or geometry["type"] != "MultiPolygon":
        raise ValueError(code)
    return dict(type="MultiPolygon", coordinates=parts)


def rebuild(source):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Expected Natural Earth v5.1.2")
    shapes = {f["properties"]["ADM0_A3"]: f["geometry"] for f in json.loads(raw)["features"]}
    result = {key: territory(key, shapes[code]) for key, code in CODES.items()}
    DEST.write_bytes(gzip.compress(json.dumps(result, separators=(",", ":")).encode(), mtime=0))


if __name__ == "__main__":
    rebuild(Path(sys.argv[1]))
