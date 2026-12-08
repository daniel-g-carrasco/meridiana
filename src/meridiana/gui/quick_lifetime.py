"""Configure and retire the native Quick scene graph."""
import os

from PySide6.QtCore import QCoreApplication, QEvent


def configure_warp_render_loop(platform):
    """Keep D3D11 WARP rendering on the GUI thread unless the caller chose its own loop."""
    if (platform == "windows" and os.environ.get("QSG_RHI_PREFER_SOFTWARE_RENDERER") == "1"
            and os.environ.get("QSG_RHI_BACKEND", "").lower() in ("", "d3d11")):
        # Qt can wait for the renderer with the GIL held. In turn, destroying a
        # QSG layer can enter a PySide virtual callback and wait for that GIL.
        os.environ.setdefault("QSG_RENDER_LOOP", "basic")


def delete_qt_owner(owner):
    """Deliver this owner's deferred deletion now, without dispatching other queued events."""
    owner.deleteLater()
    QCoreApplication.sendPostedEvents(owner, QEvent.Type.DeferredDelete)
