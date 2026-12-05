"""A panel that is not modal never stands over a modal window (the kit's rule, app template tests/casa/test_popup_order.py;
Daniel 27/11/2026 on Quotario: with a revision note open, the export's error window came under the note, which covered
its title): M.Popup closes when a modal window comes after it; one opened over the window stays with it."""
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import Q_ARG, QMetaObject, QObject, QUrl
from PySide6.QtQuick import QQuickView

from meridiana.gui.backend.controls import install_controls

setUpModule = _setup.keep_global_state

SOURCE = '''import QtQuick
import QtQuick.Templates as T
import Meridiana.Controls as M
Item { id: r; width: 900; height: 700
  M.Button { id: owner; text: "Owner"; x: 40; y: 40 }
  M.Popup { id: panel; objectName: "panel"; parent: owner; closePolicy: T.Popup.NoAutoClose
            contentItem: Text { text: "a note" } }
  M.Dialog { id: dialog; objectName: "dialog"; parent: r; title: "Window"; rejectText: "Close"
      M.Button { id: inside; text: "Inside" } }
  M.Popup { id: inner; objectName: "inner"; parent: inside; closePolicy: T.Popup.NoAutoClose
            contentItem: Text { text: "over the window" } }
  M.Dialog { id: second; objectName: "second"; parent: r; title: "Another"; rejectText: "Close" }
  function step(n) {
    if (n === 1) panel.open()
    if (n === 2) dialog.open()
    if (n === 3) inner.open()
    if (n === 4) { dialog.close(); panel.open() }
    if (n === 5) second.open()
  }
}
'''


class PopupUnderVeil(unittest.TestCase):
    def test_a_panel_closes_when_a_modal_window_comes_and_stays_over_its_own(self):
        app = _setup.quick_app()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        source = Path(temp.name) / 'scene.qml'
        source.write_text(SOURCE, encoding='utf-8')
        view = QQuickView()
        self.addCleanup(view.close)
        theme = install_controls(view.engine())
        theme.configure({'reducedMotion': True})
        view.setSource(QUrl.fromLocalFile(str(source)))
        self.assertEqual(view.status(), QQuickView.Status.Ready, [e.toString() for e in view.errors()])
        view.show()
        root = view.rootObject()

        def step(n):
            QMetaObject.invokeMethod(root, 'step', Q_ARG('QVariant', n))
            _setup.turn_events(app, 60)

        def shown(name):
            return root.findChild(QObject, name).property('visible')

        step(1)
        self.assertTrue(shown('panel'))
        step(2)
        self.assertTrue(shown('dialog'))
        self.assertTrue(_setup.wait_for(lambda: not shown('panel'), 2000), 'the panel stayed over the modal window')
        step(3)                                 # opened over the window, its veil already there: it stays
        self.assertTrue(shown('inner'))
        step(4)
        self.assertTrue(_setup.wait_for(lambda: not shown('dialog'), 2000))
        self.assertTrue(shown('panel'))
        step(5)
        self.assertTrue(_setup.wait_for(lambda: not shown('panel'), 2000), 'a second modal window: the panel goes')


if __name__ == '__main__':
    unittest.main()
