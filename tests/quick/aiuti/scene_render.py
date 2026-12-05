"""Render the Quick 3D viewport to a texture without showing a window."""
import math
from pathlib import Path


BARE_VIEWPORT = b"""import QtQuick
import Meridiana.View3D
Item {
    property Item view: viewport
    Viewport { id: viewport; anchors.fill: parent; sceneBackend: sceneBackendObject; showTools: false }
}"""


class Offscreen:
    """The 3D view of a session drawn into a texture by a QQuickRenderControl and read back."""

    def __init__(self, session, cache: Path, source: bytes, size: tuple[int, int], setup=None):
        from PySide6.QtCore import QSize, QUrl
        from PySide6.QtGui import QRhiColorAttachment, QRhiRenderBuffer, QRhiTexture, QRhiTextureRenderTargetDescription
        from PySide6.QtQml import QQmlComponent, QQmlEngine
        from PySide6.QtQuick import QQuickRenderControl, QQuickRenderTarget, QQuickWindow
        from meridiana.gui.backend.scene_host import QML_ROOT, install
        from meridiana.gui.backend.scene_jobs import SceneLayouts
        from meridiana.gui.backend.tokens import install_theme
        self.control = QQuickRenderControl()
        self.window = QQuickWindow(self.control)
        self.engine = QQmlEngine()
        self.warnings = []
        self.engine.warnings.connect(lambda errors: self.warnings.extend(e.toString() for e in errors))
        self.backend = install(self.engine, session, cache)
        self.layouts = SceneLayouts(session, self.backend)
        self.layouts.begin()
        self.theme = install_theme(self.engine, {'theme': 'light'})
        if setup is not None:
            setup(self.engine, self.backend)
        self.component = QQmlComponent(self.engine)
        self.component.setData(source, QUrl.fromLocalFile(str(QML_ROOT / 'SceneHost.qml')))
        self.root = self.component.create()
        if self.root is None:
            raise RuntimeError('\n'.join(e.toString() for e in self.component.errors()))
        self.root.setParentItem(self.window.contentItem())
        self.view = self.root.property('view')
        self.rhi = self.control.rhi() if self.control.initialize() else None
        if self.rhi is None:
            return
        self.texture = self.rhi.newTexture(QRhiTexture.Format.RGBA8, QSize(*size), 1,
                                           QRhiTexture.Flag.RenderTarget | QRhiTexture.Flag.UsedAsTransferSource)
        self.depth = self.rhi.newRenderBuffer(QRhiRenderBuffer.Type.DepthStencil, QSize(*size), 1)
        self.texture.create()
        self.depth.create()
        self.target = self.rhi.newTextureRenderTarget(
            QRhiTextureRenderTargetDescription(QRhiColorAttachment(self.texture), self.depth))
        self.passes = self.target.newCompatibleRenderPassDescriptor()
        self.target.setRenderPassDescriptor(self.passes)
        self.target.create()
        target = QQuickRenderTarget.fromRhiRenderTarget(self.target)
        target.setDevicePixelRatio(1.0)
        self.window.setRenderTarget(target)
        self.window.resize(*size)
        self.root.setWidth(size[0])
        self.root.setHeight(size[1])

    def grab(self):
        from PySide6.QtGui import QImage, QRhiReadbackDescription, QRhiReadbackResult
        self.control.polishItems()
        self.control.beginFrame()
        self.control.sync()
        self.control.render()
        result = QRhiReadbackResult()
        batch = self.rhi.nextResourceUpdateBatch()
        batch.readBackTexture(QRhiReadbackDescription(self.texture), result)
        self.control.commandBuffer().resourceUpdate(batch)
        self.control.endFrame()
        size = result.pixelSize
        image = QImage(bytes(result.data), size.width(), size.height(), QImage.Format.Format_RGBA8888_Premultiplied)
        return image.mirrored() if self.rhi.isYUpInFramebuffer() else image.copy()

    def close(self):
        """Everything let go in Qt's order, as gui/paper/report_3d.py does: the target and its texture before the
        render control that holds the RHI, the scene and the window before the render control, the engine last."""
        import shiboken6
        from PySide6.QtQuick import QQuickRenderTarget
        self.layouts.close()
        self.backend.close()
        self.window.setRenderTarget(QQuickRenderTarget())
        self.root.setParentItem(None)
        for name in ('target', 'passes', 'depth', 'texture', 'root', 'window', 'control', 'component', 'engine'):
            thing = getattr(self, name, None)
            if thing is not None and shiboken6.isValid(thing):
                shiboken6.delete(thing)


def old_opengl(rhi) -> bool:
    """Whether the RHI is an OpenGL below 3.3 (Qt's offscreen OpenGL without a graphics card, the CI's Linux): Qt
    Quick 3D has no shaders for it and draws the sky alone, no model and no shadow (22/11/2026, Mesa llvmpipe in the
    WSL). Its default surface format cannot be raised there: the application then stops at its start."""
    from PySide6.QtGui import QOpenGLContext, QRhi
    if rhi.backend() != QRhi.Implementation.OpenGLES2:
        return False
    context = QOpenGLContext.currentContext()
    if context is None or context.isOpenGLES():
        return False
    version = context.format().version()
    return tuple(version) < (3, 3)


def _qmul(a, b):
    return [a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3], a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],
            a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1], a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]]


def camera(bearing, elevation, centre, radius, ortho=False, fov=60.0):
    """A camera state as View3D/CameraMath.js makes it: look(bearing, elevation), then fit() of a sphere of
    `radius` about `centre` (Qt axes) for a view as wide as it is tall or wider."""
    def axis(v, deg):
        s = math.sin(math.radians(deg) / 2)
        return [math.cos(math.radians(deg) / 2), v[0] * s, v[1] * s, v[2] * s]
    q = _qmul(axis([0, 1, 0], -bearing), axis([1, 0, 0], elevation))
    forward = _qmul(_qmul(q, [0, 0, 0, -1]), [q[0], -q[1], -q[2], -q[3]])[1:]
    distance = radius / math.sin(math.radians(fov) / 2)
    return {"position": [c - f * distance for c, f in zip(centre, forward, strict=True)], "rotation": q,
            "target": list(centre), "fov": fov, "ortho": ortho}
