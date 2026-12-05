"""Persistent editor values, column labels and minimum sizes for the property form."""
from PySide6.QtCore import QObject, Property, QLocale, Qt, Signal, Slot
from PySide6.QtGui import QFont, QFontMetrics

from meridiana.i18n import number


class PropertyField(QObject):
    """One persistent field. Value updates never destroy the editor or its draft."""
    changed = Signal()
    outlineChanged = Signal()

    # what the form's layout reads of a field (PropertyForm.qml: the label column, the companion beside it): told
    # apart from the value, so that a value changed lays out only its own editor, not every field of its section
    # (R598: 5-26 ms for one note changed, at every layout that comes)
    OUTLINE = ('id', 'label', 'kind', 'inlineWith', 'minimum', 'maximum', 'decimals', 'unit', 'special')

    def __init__(self, data, parent):
        super().__init__(parent)
        self._data = data
        self._outline = self._outline_of(data)

    @classmethod
    def _outline_of(cls, data):
        return {key: data.get(key) for key in cls.OUTLINE if key in data}

    @Property('QVariantMap', notify=changed)
    def data(self):
        return self._data

    @Property('QVariantMap', notify=outlineChanged)
    def outline(self):
        return self._outline

    def update(self, data):
        if self._data != data:
            self._data = data
            outline = self._outline_of(data)
            if outline != self._outline:
                self._outline = outline
                self.outlineChanged.emit()
            self.changed.emit()

    @Slot(QFont, result='QVariantMap')
    def labelHint(self, font):
        """QLabel's plain-text size hint, without constructing a QWidget.

        Qt's QLabelPrivate::sizeForWidth tries 80, 40, then 20 average
        characters for a wrapped label. ui/style.py wraps labels over 28.
        This keeps QFormLayout's label column without guessing a fixed width.
        """
        text, metrics = self._data['label'], QFontMetrics(font)
        wrapped = len(text) > 28
        flags = Qt.TextFlag.TextWordWrap if wrapped else Qt.TextFlag.TextSingleLine
        width = metrics.averageCharWidth() * 80 if wrapped else 2000
        rect = metrics.boundingRect(0, 0, width, 2000, flags, text)
        if wrapped and rect.height() < 4 * metrics.lineSpacing() and rect.width() > width / 2:
            rect = metrics.boundingRect(0, 0, width // 2, 2000, flags, text)
        if wrapped and rect.height() < 2 * metrics.lineSpacing() and rect.width() > width / 4:
            rect = metrics.boundingRect(0, 0, width // 4, 2000, flags, text)
        return dict(width=rect.width(), height=rect.height(), wrapped=wrapped)

    @Slot(QFont, result=int)
    def editorMinimum(self, font):
        """Qt's range-dependent minimum, with Meridiana's control style.

        QAbstractSpinBox measures both range ends, not the current value.
        Its two cursor pixels and our styled frame/buttons add 59 px.
        The eight-character combo includes the icon and styled arrow (60 px).
        Differential tests compare these dimensions with the actual Widgets.
        """
        data, metrics = self._data, QFontMetrics(font)
        if data['kind'] == 'choice':
            return 8 * metrics.horizontalAdvance('X') + 60
        if data['kind'] != 'number':
            return 80
        texts = []
        for value in (data['minimum'], data['maximum']):
            unit = data['unit']
            if unit in ('m', '°'):
                text = number(value, data['decimals']) + ('' if unit == '°' else ' ') + unit
            else:
                text = QLocale().toString(float(value), 'f', data['decimals'])
            texts.append(text[:18] + ' ')
        texts.append(data.get('special', ''))
        return max(metrics.horizontalAdvance(text) for text in texts) + 59
