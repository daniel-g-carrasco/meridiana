import QtQuick
import QtQuick.Dialogs

Item {
    id: root
    required property var backend
    Connections {
        target: root.backend
        function onFileDialogRequested(kind, title, start, filters) {
            nativePicker.active = true
            nativePicker.item.operation = kind
            nativePicker.item.title = title
            nativePicker.item.nameFilters = filters
            nativePicker.item.fileMode = kind === "save" ? FileDialog.SaveFile : FileDialog.OpenFile
            nativePicker.item.selectedFile = "file:///" + start.replace(/\\/g, "/")
            nativePicker.item.open()
        }
    }
    Loader {
        id: nativePicker; active: false
        sourceComponent: Component {
            FileDialog {
                property string operation: "open"
                onAccepted: root.backend.fileChosen(operation, selectedFile.toString())
                onRejected: root.backend.cancelFileDialog()
            }
        }
    }
}
