"""R812: viewing a suggested minimum must not make it a permanent site setting."""
import unittest
from types import SimpleNamespace

import _setup
import pandas as pd
from PySide6.QtCore import Qt
from quick.aiuti.differential import connected_fixture
from quick.gestures import item, key, pump
from quick.impianto.panel_fixture import PanelFixture

setUpModule = _setup.keep_global_state


class SiteMinimum(unittest.TestCase):
    def setUp(self):
        project = connected_fixture()
        project.regulatory_profile = 'de'
        self.panel = PanelFixture(project)
        self.addCleanup(self.panel.close)
        self.session = self.panel.session
        self.field = item(self.panel.window, 'plant-minimum')
        self.auto = item(self.panel.window, 'plant-minimum-auto')

    def weather(self, cold):
        hourly = pd.DataFrame({'temp_air': [cold, 15.], 'p_dc': [0., 10.]})
        sim = SimpleNamespace(arrays=[{'t_cell_max': 52.}], hourly=hourly)
        self.session.energy_done(self.session.energy_asked(), {'sim': sim})
        self.panel.settle()
        self.assertEqual(self.panel.backend.state.t_cell_max, 52.)

    def restore_auto(self):
        self.assertFalse(self.auto.property('checked'))
        self.auto.forceActiveFocus()
        key(self.panel.app, self.panel.window, Qt.Key.Key_Space)
        self.panel.settle()
        self.assertNotIn('t_min', self.session.project.energy)
        self.assertTrue(self.auto.property('checked'))

    def test_return_and_focus_loss_keep_the_weather_reading_automatic(self):
        self.assertEqual(self.field.property('text'), '–')
        self.weather(-3.54)
        before = self.session.undo.index
        self.field.forceActiveFocus()
        key(self.panel.app, self.panel.window, Qt.Key.Key_Return)
        self.panel.root.forceActiveFocus()
        pump()
        self.assertNotIn('t_min', self.session.project.energy)
        self.assertEqual(self.session.undo.index, before)
        self.assertTrue(self.auto.property('checked'))
        self.assertEqual(self.panel.backend.state.t_min, -3.54)
        self.assertEqual(self.field.property('value'), -3.54)
        self.weather(-8.)
        self.assertEqual(self.field.property('value'), -8.)

    def test_explicit_zero_and_return_to_automatic(self):
        self.weather(0.)  # A deliberate entry may match the suggestion.
        self.field.forceActiveFocus()
        self.field.selectAll()
        key(self.panel.app, self.panel.window, Qt.Key.Key_0, '0')
        key(self.panel.app, self.panel.window, Qt.Key.Key_Return)
        self.panel.settle()
        self.assertEqual(self.session.project.energy['t_min'], 0.)
        self.weather(-7.)
        self.assertEqual(self.field.property('value'), 0.)
        self.restore_auto()
        self.assertEqual(self.field.property('value'), -7.)
        self.session.undo.undo()
        self.panel.settle()
        self.assertEqual(self.field.property('value'), 0.)

    def test_step_and_reset_without_weather(self):
        self.field.forceActiveFocus()
        key(self.panel.app, self.panel.window, Qt.Key.Key_Up)
        self.panel.settle()
        self.assertEqual(self.session.project.energy['t_min'],
                         self.field.property('minimum') + self.field.property('stepSize'))
        self.restore_auto()
        self.assertEqual(self.field.property('text'), '–')
