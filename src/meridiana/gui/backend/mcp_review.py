# SPDX-License-Identifier: GPL-3.0-or-later
"""The operator's answer to an assistant's request: No, Yes, Allow for this session.

The kit's gui/casa/mcp_review.py: Meridiana has no gui/casa, its copy is here. The dialog is
Meridiana.Dialogs.McpReview inside the DialogLayer and the window never waits for it: the request is a Pending the
session awaits while the window goes on. The kit's window of its own (`main()`, for an MCP process without the app's
window) is not here: Meridiana's saved projects ask in the client's form (app/mcp/consent.py)."""
from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot

ANSWERS = ('no', 'yes', 'session')


def labels(_):
    """The common review_text labels, in the kit's language (_: the kit's translator)."""
    return {'before': _('Before'), 'after': _('After'), 'totals': _('Totals'), 'destination': _('Destination'),
            'path': _('Where'), 'more': _('{n} more rows'), 'kinds': {
                'group': _('Apply these changes?'), 'undo': _('Undo the last change?'),
                'redo': _('Redo the change?'), 'file': _('Create this new file?'),
                'network': _('Download from the source?'),
                'consent': _('Allow the assistant to read this document?')}}


def review_texts(review, _, app=''):
    """What the dialog shows for a common Review."""
    from meridiana.app.mcp_review import review_text

    return {'title': _('Assistant'), 'window': f'{app} · MCP' if app else 'MCP',
            'body': review_text(review, labels(_)), 'yes': _('Yes'), 'no': _('No'),
            'session': _('Allow for this session') if review.session else '',
            'note': _('No answer within {n} seconds is No.').format(n=review.seconds)}


class WindowReview(QObject):
    """The window's confirmation: a Confirm for the common Session. One request at a time; the
    session refuses a second one (busy). No answer by the review's time, a revoke or the window
    closing are No."""
    changed = Signal()

    def __init__(self, translate, parent=None):
        super().__init__(parent)
        self.translate = translate
        self._texts, self._pending = {}, None
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(lambda: self.answer('no'))

    shown = Property(bool, lambda self: self._pending is not None, notify=changed)
    texts = Property('QVariantMap', lambda self: dict(self._texts), notify=changed)

    def __call__(self, review):
        from meridiana.app.mcp_link import Pending
        self.answer('no')                      # never two at once: the older is refused
        self._pending = Pending()
        self._texts = review_texts(review, self.translate)
        self._timer.start(review.seconds * 1000)
        self.changed.emit()
        return self._pending

    @Slot(str)
    def answer(self, value):
        pending, self._pending = self._pending, None
        if pending is None:
            return
        self._timer.stop()
        self.changed.emit()
        pending.resolve(value if value in ANSWERS else 'no')
