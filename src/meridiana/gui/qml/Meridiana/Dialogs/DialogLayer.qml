import QtQuick
import Meridiana.Controls as M
import Meridiana.Catalog
import Meridiana.File as F
import QtQuick.Dialogs
import Meridiana.Theme

Item {
    id: root
    anchors.fill: parent
    z: Theme.stack.DIALOG          // R616: over the views (design.Stack); its windows stand in Qt's overlay (R628)
    property var dialogsBackend: filesDialogsBackend
    F.ProjectFilePicker { backend: filesBackend }
    // the assistant's request (Help > Connect an assistant, backend/mcp_link.py): the kit's dialog, No, Yes and the
    // box of its own for «Allow for this session»
    McpReview { review: shell.assistantReview }
    // the assistant's question and messages (ShellController.tell): the sentence, its actions and Close
    M.Dialog {
        objectName: "assistantMessage"
        title: shell.message.title
        visible: title !== ""
        implicitWidth: M.ControlMetrics.dialogSize.message.width
        rejectText: shellTasks.labels.close
        actions: shell.message.actions
        onActionTriggered: (index) => shell.messageAction(index)
        onRejected: shell.closeMessage()
        M.ReadableText {
            objectName: "assistantMessageText"
            width: parent.width
            text: shell.message.message
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
        }
    }
    Connections { target: fileCatalogBackend; function onImportRequested(kind) { productFile.nameFilters = kind === 'modules' ? ['PVsyst (*.pan *.PAN)'] : ['PVsyst (*.ond *.OND)']; productFile.open() } }
    FileDialog { id: productFile; onAccepted: fileCatalogBackend.readProduct(selectedFile.toString()) }
    // R586: the file's windows are the common window (DialogWindow, M.Dialog), centred and modal
    DialogWindow {
        id: dialog
        objectName: "fileDialogOverlay"
        backend: root.dialogsBackend
        visible: filePart.dialogVisible
        onClosed: if (filePart.dialogVisible) { dialogsBackend.cancel(); filePart.dismissDialog() }
    }
    M.Dialog {
        objectName: "fileCatalogDialog"
        implicitWidth: M.ControlMetrics.dialogWidth.page; implicitHeight: M.AppMetrics.dialogSize.fileCatalog.height
        bodyScrolls: false
        title: fileCatalogBackend.texts.title || ""
        visible: filePart.catalogVisible
        rejectText: filesDialogsBackend.labels.cancel
        acceptText: filePart.catalogChoosing ? fileCatalogBackend.texts.choose : ""
        acceptEnabled: filePart.catalogChoosing && fileCatalogBackend.canChoose
        acceptOnReturn: false
        acceptCheck: () => { fileCatalogBackend.choose(); return false }
        onClosed: filePart.closeCatalog()
        Loader {
            active: filePart.catalogVisible
            sourceComponent: CatalogPage {
                backend: fileCatalogBackend
                embedded: filePart.catalogChoosing; windowButtons: true; showChoose: false
            }
        }
    }
    Connections {
        target: filePart
        function onLogoRequested() { logoFile.open() }
        function onExportRequested() { exportReport.open() }
    }
    Connections {
        target: filesActions
        function onExportIfcRequested() { exportIfc.open() }
        function onExportDxfRequested() { exportDxf.open() }
        function onExportPvVariantRequested() { exportPvConfirmation.open() }
        function onImportPvRequested() { importPv.open() }
        function onImportPvPreviewReady() { importPvPreview.open() }
    }
    FileDialog {
        id: exportIfc; title: filesActions.labels.exporting; fileMode: FileDialog.SaveFile
        // R513: the plan as a DXF beside the two IFC
        // r22-ifc: the plant added to the architect's own IFC, fourth
        nameFilters: [filesActions.labels.ifcAll, filesActions.labels.ifcPlant, filesActions.labels.dxfPlan, filesActions.labels.ifcOriginal]; defaultSuffix: "ifc"
        onAccepted: selectedNameFilter.index === 2
            ? dxfOptions.show(selectedFile.toString(), filesActions.dxfFrames(), filesActions.dxfParts, filesActions.labels)
            : filesActions.exportIfc(selectedFile.toString(), ["all", "plant", "", "original"][selectedNameFilter.index])
    }
    FileDialog {
        id: exportDxf; title: filesActions.labels.dxfTitle; fileMode: FileDialog.SaveFile
        nameFilters: [filesActions.labels.dxfPlan]; defaultSuffix: "dxf"
        onAccepted: dxfOptions.show(selectedFile.toString(), filesActions.dxfFrames(), filesActions.dxfParts, filesActions.labels)
    }
    DxfOptions {
        id: dxfOptions
        onChosen: (url, frame, parts) => filesActions.exportDxf(url, frame, parts)
    }
    M.Dialog {
        id: exportPvConfirmation
        objectName: "pvExportConfirmation"
        implicitWidth: M.AppMetrics.dialogSize.dxf.width
        title: filesActions.labels.pvTitle
        acceptText: filesActions.labels.pvChoose
        rejectText: filesActions.labels.cancel
        onAccepted: exportPv.open()
        M.ReadableText {
            width: parent.width
            text: filesActions.labels.pvScope
            wrapMode: Text.Wrap
        }
    }
    FileDialog {
        id: exportPv
        objectName: "pvExportPicker"
        title: filesActions.labels.pvTitle
        fileMode: FileDialog.SaveFile
        options: FileDialog.DontConfirmOverwrite
        nameFilters: [filesActions.labels.pvFilter]
        defaultSuffix: "json"
        onAccepted: filesActions.exportPvVariant(selectedFile.toString())
    }
    FileDialog {
        id: importPv
        objectName: "pvImportPicker"
        title: filesActions.labels.pvImportTitle
        nameFilters: [filesActions.labels.pvFilter]
        onAccepted: filesActions.previewPvImport(selectedFile.toString())
    }
    M.Dialog {
        id: importPvPreview
        objectName: "pvImportPreview"
        z: Theme.stack.ASSISTANT_WINDOW  // Keep the review actions above the floating assistant.
        implicitWidth: M.AppMetrics.dialogSize.dxf.width
        title: filesActions.labels.pvImportReview
        acceptText: filesActions.pvImportCanSave ? filesActions.labels.pvImportSave : ""
        rejectText: filesActions.labels.cancel
        acceptOnReturn: false
        onAccepted: savePvCopy.open()
        onRejected: filesActions.discardPvImport()
        M.ReadableText {
            width: parent.width
            text: filesActions.pvImportPreview
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
        }
    }
    FileDialog {
        id: savePvCopy
        objectName: "pvImportSavePicker"
        title: filesActions.labels.pvImportSave
        fileMode: FileDialog.SaveFile
        options: FileDialog.DontConfirmOverwrite
        nameFilters: [filesActions.labels.pvImportMer]
        defaultSuffix: "mer"
        onAccepted: filesActions.savePvImport(selectedFile.toString())
        onRejected: filesActions.discardPvImport()
    }
    FileDialog {
        id: logoFile; title: filesSettingsBackend.text.logo
        nameFilters: [filesSettingsBackend.text.logoFilter]
        onAccepted: filePart.putReportLogo(selectedFile.toString())
    }
    FileDialog {
        id: exportReport
        title: reportBackend.labels.export
        fileMode: FileDialog.SaveFile
        // R460: the PDF, or the same report editable as ODT (LibreOffice) or DOCX (Word)
        nameFilters: [reportBackend.labels.pdfFilter, reportBackend.labels.odtFilter, reportBackend.labels.docxFilter]
        defaultSuffix: ["pdf", "odt", "docx"][Math.max(0, selectedNameFilter.index)]
        onAccepted: reportBackend.exportReport(selectedFile.toString(), selectedNameFilter.index)
    }
}
