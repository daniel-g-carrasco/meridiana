"""Schedule cache eviction on the window thread when the retained value is a Qt image."""
from PySide6.QtCore import QCoreApplication, QTimer


def post_to_window(call):
    app = QCoreApplication.instance()
    if app is None:
        call()
    else:
        QTimer.singleShot(0, app, call)
