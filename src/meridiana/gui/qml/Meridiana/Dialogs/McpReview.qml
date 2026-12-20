import QtQuick
import QtQuick.Layouts
import Meridiana.Controls as M

// The assistant's request (gui/casa/mcp_review.py, WindowReview): Meridiana's mcpReview window of the DialogLayer
// with the answers of the common review. No is the button with the focus: Return, Esc, the close and the time
// running out refuse. Yes is the action at the left. «Allow for this session» is a box of its own, empty each time,
// ticked on purpose before Yes (review B3 of 11/12/2026: a click meant for Yes gave the trust). The text is plain:
// the document's values are quoted and their control characters shown (review_text).
M.Dialog {
    id: root
    property var review: null
    readonly property var texts: review ? review.texts : ({})
    objectName: "mcpReview"
    title: texts.title || ""
    subtitle: texts.note || ""
    visible: review !== null && review.shown
    onVisibleChanged: trust.checked = false
    implicitWidth: M.ControlMetrics.dialogSize.message.width
    acceptText: texts.no || ""
    rejectText: ""
    actions: [{text: texts.yes || ""}]
    onActionTriggered: review.answer(trust.visible && trust.checked ? "session" : "yes")
    onAccepted: if (review) review.answer("no")
    onRejected: if (review) review.answer("no")
    ColumnLayout {
        spacing: M.ControlMetrics.dialogGap
        M.ReadableText {
            objectName: "mcpReviewText"
            Layout.fillWidth: true
            text: root.texts.body || ""
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
        }
        M.CheckBox {
            id: trust
            objectName: "mcpTrust"
            visible: (root.texts.session || "") !== ""
            text: root.texts.session || ""
        }
    }
}
