import QtQuick
import Meridiana.Controls as M

M.Dialog {
    id: root
    required property var backend
    visible: root.backend.confirmation.action !== undefined
    title: root.backend.confirmation.title || ""
    rejectText: root.backend.labels.cancel
    acceptText: root.backend.confirmation.action === "module" ? root.backend.labels.again : root.backend.labels.accept
    actions: root.backend.confirmation.action === "module" ? [{text: root.backend.labels.adapt}] : []
    onActionTriggered: root.backend.confirm("adapt")
    onAccepted: root.backend.confirm(root.backend.confirmation.action === "module" ? "again" : "accept")
    onClosed: if (root.backend.confirmation.action !== undefined) root.backend.confirm("cancel")
    M.ReadableText { text: root.backend.confirmation.text || ""; wrapMode: Text.Wrap }
}
