"""The kit's TotalsTree (app template, Controls/TotalsTree.qml) loads with Meridiana's theme and opens its levels
with nodes that come from Python (the kit's tests/casa/test_totals_tree_python.py: a list converted from Python is
not an Array for Array.isArray, and nothing opened)."""
import tempfile
import unittest
from pathlib import Path

import _setup
from PySide6.QtCore import Q_ARG, Property, QMetaObject, QObject, QUrl
from PySide6.QtQuick import QQuickView

from meridiana.gui.backend.controls import install_controls

setUpModule = _setup.keep_global_state

NODES = [{'id': 'a', 'text': 'A', 'amount': '12,0 kW', 'children': [
             {'id': 'a1', 'text': 'A1', 'children': [{'id': 'x', 'text': 'x'}]}]},
         {'id': 'b', 'text': 'B', 'children': [{'id': 'b1', 'text': 'B1'}]}]


class Book(QObject):
    nodes = Property('QVariantList', lambda self: NODES, constant=True)


class TotalsTreeTest(unittest.TestCase):
    def test_levels_open_with_python_lists(self):
        app = _setup.quick_app()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        source = Path(temp.name) / 'scene.qml'
        source.write_text('import QtQuick\nimport Meridiana.Controls as M\nM.TotalsTree { width: 400; height: 300 }\n',
                          encoding='utf-8')
        view = QQuickView()
        self.addCleanup(view.close)
        install_controls(view.engine())
        view.setSource(QUrl.fromLocalFile(str(source)))
        self.assertEqual(view.status(), QQuickView.Status.Ready, [e.toString() for e in view.errors()])
        view.show()
        root = view.rootObject()
        book = Book()
        root.setProperty('model', book.nodes)
        _setup.turn_events(app, 20)
        for level, expected in ((0, {'a', 'a1', 'b'}), (1, set()), (2, {'a', 'b'})):
            QMetaObject.invokeMethod(root, 'expandTo', Q_ARG('QVariant', level))
            ids = root.property('expandedIds')
            ids = ids.toVariant() if hasattr(ids, 'toVariant') else ids
            self.assertEqual(set(ids), expected, f'level {level}')


if __name__ == '__main__':
    unittest.main()
