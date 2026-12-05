"""Same-user IPC and local review for an explicitly enabled Quick window."""
import hmac
import json

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtNetwork import QLocalServer

from meridiana.app.mcp.live import LiveSession
from meridiana.app.mcp.live_wire import TOKEN, channel, frame
from meridiana.app.mcp_contracts import REQUEST_LIMIT, RESPONSE_LIMIT, AccessError, failure
from meridiana.app.platform import log
from meridiana.i18n import _

CONNECTION_LIMIT = 8


class SessionBridge(QObject):
    changed = Signal()

    def __init__(self, host, profile, allowlist, token, *, editing=False):
        super().__init__(host.engine)
        self.live = LiveSession(host.parts.controllers["assistant"].host, profile, allowlist, editing=editing)
        self.token = token
        self.sockets = set()
        self.server = QLocalServer(self)
        self.server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        self.server.setMaxPendingConnections(CONNECTION_LIMIT)
        self.server.newConnection.connect(self._connect)
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._tick)
        if not self.server.listen(channel(profile, allowlist, token)):
            raise OSError(self.server.errorString())

    def close(self):
        self.timer.stop()
        self.live.confirm(False)
        self.server.close()
        for socket in tuple(self.sockets):
            socket.abort()

    def _connect(self):
        while self.server.hasPendingConnections():
            socket = self.server.nextPendingConnection()
            if len(self.sockets) >= CONNECTION_LIMIT:
                socket.abort()
                socket.deleteLater()
                continue
            self.sockets.add(socket)
            socket.setReadBufferSize(REQUEST_LIMIT + 1)
            socket.disconnected.connect(lambda s=socket: self._drop(s))
            socket.readyRead.connect(lambda s=socket: self._receive(s))
            timer = QTimer(socket)
            timer.setSingleShot(True)
            timer.timeout.connect(socket.abort)
            timer.start(5000)
            self._receive(socket)

    def _drop(self, socket):
        self.sockets.discard(socket)
        socket.deleteLater()

    def _dispatch(self, value):
        if not isinstance(value, dict) or set(value) != {"token", "client", "tool", "arguments"}:
            raise AccessError("invalid_arguments")
        token, client, tool, arguments = (value[key] for key in ("token", "client", "tool", "arguments"))
        if not isinstance(token, str) or TOKEN.fullmatch(token) is None or not hmac.compare_digest(token, self.token):
            raise AccessError("permission_denied")
        if not isinstance(client, str) or TOKEN.fullmatch(client) is None or not isinstance(tool, str) or not isinstance(arguments, dict):
            raise AccessError("invalid_arguments")
        if tool == "validate":
            if set(arguments) != {"project_handle", "revision"} or not all(isinstance(x, str) for x in arguments.values()):
                raise AccessError("invalid_arguments")
            self.live.validate_emission(client, arguments)
            return {}
        return self.live.dispatch(client, tool, arguments)

    def _receive(self, socket):
        if socket.bytesAvailable() > REQUEST_LIMIT:
            socket.abort()
            return
        if not socket.canReadLine():
            return
        review = self.live.review
        try:
            answer = self._dispatch(json.loads(bytes(socket.readLine(REQUEST_LIMIT + 1))))
            raw = frame(answer)
            if len(raw) > RESPONSE_LIMIT:
                raise AccessError("result_too_large")
        except AccessError as error:
            raw = frame(failure(error.code))
        except (ValueError, RecursionError):
            raw = frame(failure("invalid_arguments"))
        except Exception as error:  # exceptions at the IPC boundary never expose the request or document
            log.complain("MCP live request", error)
            raw = frame(failure("internal_error"))
        socket.write(raw)
        socket.disconnectFromServer()
        if review != self.live.review:
            self._refresh()

    def _tick(self):
        review = self.live.review
        self.live.review_details()
        if review != self.live.review:
            self._refresh()

    def _refresh(self):
        if self.live.review is not None and not self.timer.isActive():
            self.timer.start()
        elif self.live.review is None:
            self.timer.stop()
        self.changed.emit()

    def review(self):
        details = self.live.review_details()
        if details is None:
            return {}
        if details["type"] == "reserved":
            return {"title": _("Allow MCP access to the reserved project?"),
                    "text": _("An MCP client may send reserved project data to external services, including cloud services."),
                    "accept": _("Allow")}
        def value(row, key):
            return json.dumps(row[key], ensure_ascii=True) if row.get(key + "_present", True) else _("No value")
        lines = [" / ".join(map(str, row["path"])) + "\n" +
                 value(row, "before") + " → " + value(row, "after") for row in details["rows"]]
        return {"title": _("Confirm MCP change"), "text": details["title"] + "\n\n" + "\n\n".join(lines),
                "accept": _("Apply")}

    def confirm(self, accepted):
        self.live.confirm(accepted)
        self._refresh()
