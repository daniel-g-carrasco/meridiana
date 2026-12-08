"""Release a closed native Quick window's graphics before destroying its QML objects."""
from PySide6.QtCore import QEventLoop, QMetaObject, Qt
from PySide6.QtGui import QGuiApplication


def release_closed_scene(window):
    """Let the renderer retire a hidden Windows scene while its QML owner is still alive."""
    if QGuiApplication.platformName() != "windows" or window.isVisible() or not window.isSceneGraphInitialized():
        return
    window.setPersistentSceneGraph(False)
    window.setPersistentGraphics(False)
    # Qt may call render-thread handlers while releasing the scene. Dispatch the native slot
    # from Qt's event loop, then return to the caller's existing ownership/deletion sequence.
    loop = QEventLoop()
    QMetaObject.invokeMethod(window, "releaseResources", Qt.ConnectionType.QueuedConnection)
    QMetaObject.invokeMethod(loop, "quit", Qt.ConnectionType.QueuedConnection)
    loop.exec(QEventLoop.ProcessEventsFlag.ExcludeUserInputEvents)
