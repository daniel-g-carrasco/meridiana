import QtQuick

FilePage {
    anchors.fill: parent
    ownProjectPicker: false  // The dialog layer serves the workbench even before its first File visit.
    backend: filesBackend
    settingsBackend: filesSettingsBackend
    dialogsBackend: filesDialogsBackend
    onClosed: filePart.closeFile()
    onVisibleChanged: if (visible) enter()
    Component.onCompleted: if (visible) enter()
}
