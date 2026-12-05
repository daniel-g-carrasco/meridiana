"""R778 (Daniel 28/11/2026): a pitch's slope arrow stays inside its outline, and where a readable one does not fit
it is not drawn. One rule (roofs.slope_arrow) for the plan and the DXF."""

import unittest

import _setup  # noqa: F401
from shapely.geometry import LineString, Polygon

from meridiana.core.geometry import roofs

SMALL_TRIANGLE = [(0.0, 0.0), (1.2, 0.0), (0.3, 0.9)]
THIN_TRIANGLE = [(0.0, 0.0), (6.0, 0.0), (0.0, 0.8)]
# an L whose corners' average (3.67, 3.67) falls outside it
L_SHAPE = [(0.0, 0.0), (9.0, 0.0), (9.0, 2.0), (2.0, 2.0), (2.0, 9.0), (0.0, 9.0)]
# a C, open to the East: a slope down to the East crosses the opening
C_SHAPE = [(0.0, 0.0), (6.0, 0.0), (6.0, 1.5), (1.5, 1.5), (1.5, 4.5), (6.0, 4.5), (6.0, 6.0), (0.0, 6.0)]


def lines(arrow):
    return [LineString([arrow.tail, arrow.tip]), LineString(arrow.head)]


class SlopeArrowTest(unittest.TestCase):
    def assert_inside(self, ring, arrow):
        poly = Polygon(ring)
        for line in lines(arrow):
            self.assertTrue(poly.contains(line), f"{line.wkt} leaves {poly.wkt}")
            self.assertGreater(poly.exterior.distance(line), 0.0)

    def test_the_arrow_stays_inside_small_triangular_and_concave_outlines(self):
        for ring in (SMALL_TRIANGLE, THIN_TRIANGLE, L_SHAPE, C_SHAPE):
            for azimuth in range(-180, 180, 15):
                with self.subTest(ring=ring, azimuth=azimuth):
                    arrow = roofs.slope_arrow(ring, float(azimuth), longest=1.0)
                    self.assertIsNotNone(arrow)
                    self.assertLessEqual(arrow.length, 1.0 + 1e-9)
                    self.assert_inside(ring, arrow)

    def test_it_points_down_the_slope(self):
        arrow = roofs.slope_arrow(L_SHAPE, 0.0, longest=1.0)           # azimuth 0: facing South, down to -y
        self.assertAlmostEqual(arrow.tip[0], arrow.tail[0], places=9)
        self.assertLess(arrow.tip[1], arrow.tail[1])
        self.assertAlmostEqual(arrow.length, 1.0)

    def test_where_no_readable_arrow_fits_there_is_none(self):
        self.assertIsNone(roofs.slope_arrow(SMALL_TRIANGLE, 0.0, longest=1.0, shortest=0.9))
        self.assertIsNone(roofs.slope_arrow([(0, 0), (1e-4, 0), (0, 1e-4)], 0.0, longest=1.0))
        self.assertIsNone(roofs.slope_arrow([(0, 0), (1, 0)], 0.0, longest=1.0))


if __name__ == "__main__":
    unittest.main()
