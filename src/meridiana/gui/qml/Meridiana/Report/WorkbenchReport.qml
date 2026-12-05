import QtQuick

ReportPage {
    backend: reportBackend
    // The workbench already insets its phase pages by the same padding as the 2D and 3D views.
    contentMargin: 0
    showCommands: false; showInspector: false; showContents: false
}
