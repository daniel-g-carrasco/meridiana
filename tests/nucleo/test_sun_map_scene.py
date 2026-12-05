import tempfile
import unittest
from pathlib import Path

import numpy as np

from meridiana.app.view import sun_map_scene
from meridiana.app.work.job import Context
from meridiana.core.energy.irradiance_map import LOSS_CLASSES


class SunMapInstances(unittest.TestCase):
    def test_recolours_only_matched_instance_rows(self):
        table = np.zeros((4, 20), dtype=np.float32)
        table[:, :12] = np.arange(48).reshape(4, 12)
        colours = [(0.1 * index, 0.2, 0.3) for index in range(6)]
        names = [("a", "1"), ("b", "1"), ("a", "2"), ("a", "3")]
        arrays = [dict(subfield="a", keys=["2", "3", "1"], loss=[40., np.nan, 2.])]
        with tempfile.TemporaryDirectory() as folder:
            request = dict(table=table, keys=names, arrays=arrays, quantity="loss",
                           edges=LOSS_CLASSES, colours=colours, folder=Path(folder))
            ctx = Context(1, (0, 1), {}, lambda _msg: None)
            file = Path(sun_map_scene.run(request, ctx))
            result = np.frombuffer(file.read_bytes(), dtype="<f4", offset=20).reshape(4, 20)
            np.testing.assert_array_equal(result[:, :12], table[:, :12])
            np.testing.assert_allclose(result[[0, 2], 12:15], [colours[1], colours[5]])
            np.testing.assert_array_equal(result[[1, 3], 12:15], 0)
            np.testing.assert_array_equal(table[:, 12:15], 0)
            self.assertEqual(sun_map_scene.run({**request, "arrays": []}, ctx), "")


class Legend(unittest.TestCase):
    """R774 (Daniel 28/11/2026): the loss the map shows is the obstacles' (the light after the rows between the
    modules), and the legend says so, as the report does."""

    def test_the_legend_names_the_obstacles(self):
        from meridiana import i18n
        from meridiana.app.session import ProjectSession
        from meridiana.app.sun_map import SunMap
        from meridiana.core.model import model
        before = i18n._translation
        self.addCleanup(lambda: setattr(i18n, "_translation", before))
        i18n.setup("it")
        with tempfile.TemporaryDirectory() as folder:
            sun = SunMap(None, ProjectSession(model.Project()), Path(folder))
            self.assertEqual(sun.legend()["title"], "Perdita per ostacoli")

