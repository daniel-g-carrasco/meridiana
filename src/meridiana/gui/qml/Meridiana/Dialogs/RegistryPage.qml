import QtQuick
import QtQuick.Layouts
import Meridiana.Dialogs as D
import Meridiana.Theme
import Meridiana.Controls as M

Item {
    id: root
    property var backend
    property var editingClient: null
    property var editingJob: null
    Component.onCompleted: if (backend) backend.refreshRegistry("")
    property string selectedClient: ""
    property string moving: ""
    property string issue: ""
    function newJob() {
        selectedClient = editingClient ? editingClient.id : ""
        editingJob = null
        jobName.clear()
        jobCode.clear()
        reserved.checked = false
        backend.selectJob("")
    }
    function newClient() {
        editingClient = null
        clientName.clear()
        if (!editingJob) selectedClient = ""
    }
    function refresh() {
        newJob()
        newClient()
        backend.reload()
    }
    Timer {
        interval: root.backend ? root.backend.warningInterval : 0
        repeat: true
        running: root.visible && !!root.backend
        onTriggered: root.issue = root.backend.warnings()
    }
    M.Dialog {
        id: confirm
        property string kind
        property var row
        function ask(type, item) {
            kind = type
            row = item
            open()
        }
        rejectText: root.backend ? root.backend.labels.cancel : ""
        acceptText: root.backend ? root.backend.labels.deleteRecord : ""
        acceptOnReturn: false
        onAccepted: {
            if (root.backend.remove(kind, row.id, row.updated || "")) {
                if (kind === "client") root.newClient()
                if (kind === "job") root.newJob()
            }
        }
        M.ReadableText {
            width: parent.width
            wrapMode: Text.Wrap
            text: root.backend && confirm.row ? root.backend.labels.confirm + "\n" +
                (confirm.row.name || confirm.row.path) : ""
        }
    }
    property bool exportConsent: false
    ColumnLayout {
        anchors.fill: parent
        spacing: Theme.space.M
        RowLayout {
            M.Button {
                text: root.backend ? root.backend.labels.import : ""
                onClicked: files.ask({kind: "open", purpose: "import", filters: files.jsonFilters})
            }
            M.Button {
                text: root.backend ? root.backend.labels.export : ""
                onClicked: {
                    root.exportConsent = false;
                    if (root.backend.hasReservedJobs())
                        warning.open();
                    else
                        files.saveRegistry();
                }
            }
            M.Button {
                visible: !!root.backend && !!root.backend.state.canApplyImport
                text: root.backend ? root.backend.labels.apply : ""
                onClicked: root.backend.applyImport()
            }
            M.Button {
                text: root.backend ? root.backend.labels.reload : ""
                onClicked: root.refresh()
            }
        }
        M.ReadableText {
            Layout.fillWidth: true
            wrapMode: Text.Wrap
            visible: text.length > 0
            text: root.backend ? [root.backend.status, root.issue, ...(root.backend.state.summary || [])].filter(v => !!v).join("\n") : ""
        }
        M.TextField {
            Layout.fillWidth: true
            placeholderText: root.backend ? root.backend.labels.search : ""
            onTextEdited: root.backend.refreshRegistry(text)
        }
        RowLayout {
            Layout.fillHeight: true
            Layout.fillWidth: true
            spacing: Theme.space.XL
            M.ScrollPage {
                Layout.fillHeight: true
                Layout.fillWidth: true
                // three equal columns, whatever their content asks (a ScrollPage reports its content's width)
                Layout.preferredWidth: 1
                Layout.horizontalStretchFactor: 1
                Column {
                    width: parent.width
                    spacing: Theme.space.S
                    Repeater {
                        model: root.backend ? root.backend.state.clients : []
                        delegate: M.Button {
                            required property var modelData
                            width: parent.width
                            text: modelData.name
                            active: !!root.editingClient && root.editingClient.id === modelData.id
                            flat: true
                            onClicked: {
                                root.editingClient = modelData
                                clientName.text = modelData.name
                                if (!root.editingJob) root.selectedClient = modelData.id
                            }
                        }
                    }
                    M.CopyLabel {
                        text: root.backend ? root.backend.labels.clientName : ""
                    }
                    M.TextField {
                        id: clientName
                        width: parent.width
                        objectName: "registry_client_name"
                    }
                    M.Button {
                        objectName: "registry_save_client"
                        text: root.backend ? root.backend.labels.saveClient : ""
                        onClicked: {
                            const row = root.editingClient
                            if (root.backend.saveClient(row ? row.id : "", row ? row.updated : "", clientName.text)) {
                                root.newClient()
                                if (row && !root.editingJob) root.selectedClient = row.id
                            }
                        }
                    }
                    M.Button {
                        text: root.backend ? root.backend.labels.client : ""
                        onClicked: root.newClient()
                    }
                    M.Button {
                        visible: !!root.editingClient
                        text: root.backend ? root.backend.labels.deleteRecord : ""
                        onClicked: confirm.ask("client", root.editingClient)
                    }
                }
            }
            M.ScrollPage {
                Layout.fillHeight: true
                Layout.fillWidth: true
                // three equal columns, whatever their content asks (a ScrollPage reports its content's width)
                Layout.preferredWidth: 1
                Layout.horizontalStretchFactor: 1
                // r23-f5: the lane of the bar is always kept (R100): the middle column is at least as wide as
                // «Commessa riservata» on one line, plus the margin and the lane, so that the box is never cut
                Layout.minimumWidth: reserved.implicitWidth + leftMargin + rightMargin + bar.width + Theme.space.M
                Column {
                    width: parent.width
                    spacing: Theme.space.S
                    Repeater {
                        model: root.backend ? root.backend.state.jobs : []
                        delegate: M.Button {
                            required property var modelData
                            width: parent.width
                            text: modelData.code + "  " + modelData.name
                            flat: true
                            active: root.backend.state.selectedJob === modelData.id
                            onClicked: {
                                root.editingJob = modelData
                                root.selectedClient = modelData.client_id
                                jobCode.text = modelData.code
                                jobName.text = modelData.name
                                reserved.checked = modelData.reserved
                                root.backend.selectJob(modelData.id)
                            }
                        }
                    }
                    M.CopyLabel {
                        text: root.backend ? root.backend.labels.jobCode : ""
                    }
                    M.TextField {
                        id: jobCode
                        objectName: "registry_job_code"
                        width: parent.width
                        maximumLength: 5
                    }
                    M.CopyLabel {
                        text: root.backend ? root.backend.labels.jobName : ""
                    }
                    M.TextField {
                        id: jobName
                        objectName: "registry_job_name"
                        width: parent.width
                    }
                    M.CopyLabel {
                        text: root.backend ? root.backend.labels.clientLabel : ""
                    }
                    M.ComboBox {
                        width: parent.width
                        options: root.backend ? root.backend.state.allClients.map(c => ({
                                    value: c.id,
                                    label: c.name
                                })) : []
                        value: root.selectedClient
                        onChosen: value => root.selectedClient = value
                    }
                    M.CheckBox {
                        id: reserved
                        text: root.backend ? root.backend.labels.reserved : ""
                    }
                    M.Button {
                        objectName: "registry_save_job"
                        text: root.backend ? root.backend.labels.saveJob : ""
                        onClicked: {
                            const row = root.editingJob
                            if (root.backend.saveJob(row ? row.id : "", row ? row.updated : "",
                                                     jobCode.text, jobName.text, root.selectedClient, reserved.checked))
                                root.newJob()
                        }
                    }
                    M.Button {
                        text: root.backend ? root.backend.labels.job : ""
                        onClicked: root.newJob()
                    }
                    M.Button {
                        visible: !!root.editingJob
                        text: root.backend ? root.backend.labels.deleteRecord : ""
                        onClicked: confirm.ask("job", root.editingJob)
                    }
                }
            }
            M.ScrollPage {
                Layout.fillHeight: true
                Layout.fillWidth: true
                // three equal columns, whatever their content asks (a ScrollPage reports its content's width)
                Layout.preferredWidth: 1
                Layout.horizontalStretchFactor: 1
                Column {
                    width: parent.width
                    spacing: Theme.space.M
                    M.ReadableText {
                        width: parent.width
                        wrapMode: Text.WordWrap
                        text: root.backend && root.backend.state.jobDetail ? Object.entries(root.backend.state.jobDetail).filter(p => ["code", "name", "status", "phase"].includes(p[0])).map(p => p[1]).join("\n") : ""
                    }
                    Repeater {
                        model: root.backend ? root.backend.state.folders : []
                        delegate: Column {
                            required property var modelData
                            width: parent.width
                            M.ReadableText { width: parent.width; wrapMode: Text.Wrap; text: modelData.path }
                            M.CheckBox {
                                width: parent.width
                                text: root.backend.labels.manifest
                                checked: modelData.manifest_consent
                                enabled: !root.backend.state.jobDetail.reserved
                                onToggled: root.backend.manifestConsent(modelData.id, checked)
                            }
                            M.Button {
                                text: root.backend.labels.move
                                onClicked: { root.moving = modelData.id; files.ask({kind: "folder", purpose: "folder"}) }
                            }
                            M.Button {
                                text: root.backend.labels.unlink
                                onClicked: confirm.ask("folder", modelData)
                            }
                        }
                    }
                    M.Button {
                        text: root.backend ? root.backend.labels.folder : ""
                        enabled: !!root.backend && !!root.backend.state.selectedJob
                        onClicked: { root.moving = ""; files.ask({kind: "folder", purpose: "folder"}) }
                    }
                    M.CopyLabel { text: root.backend ? root.backend.labels.series : "" }
                    Repeater {
                        model: root.backend ? root.backend.state.projects : []
                        delegate: Column {
                            required property var modelData
                            width: parent.width
                            M.ReadableText { width: parent.width; wrapMode: Text.Wrap; text: modelData.title + "\n" + modelData.path }
                            M.Button {
                                text: root.backend.labels.unlink
                                onClicked: confirm.ask("project", modelData)
                            }
                        }
                    }
                    M.Button {
                        text: root.backend ? root.backend.labels.project : ""
                        enabled: !!root.backend && !!root.backend.state.selectedJob
                        onClicked: files.ask({kind: "open", purpose: "project"})
                    }
                }
            }
        }
    }
    D.SystemFileDialog {
        id: files
        readonly property var jsonFilters: ["JSON (*.json)"]
        function saveRegistry() {
            ask({kind: "save", purpose: "export", filters: jsonFilters, suffix: "json"})
        }
        onAccepted: (purpose, chosen) => {
            const url = chosen.toString()
            if (purpose === "import") root.backend.importRegistry(url)
            else if (purpose === "export") root.backend.exportRegistry(url, root.exportConsent)
            else if (purpose === "project") root.backend.linkProject(url)
            else if (purpose === "folder") {
                if (root.moving) root.backend.moveLink(root.moving, url)
                else root.backend.linkFolder(url)
            }
        }
    }
    // R21-F2: the warning before an export with reserved texts is a window (M.Dialog), its two buttons in its bar
    M.Dialog {
        id: warning
        rejectText: root.backend ? root.backend.labels.cancel : ""
        acceptText: root.backend ? root.backend.labels.confirmExport : ""
        onAccepted: { root.exportConsent = true; files.saveRegistry() }
        M.ReadableText {
            text: root.backend ? root.backend.labels.reservedExport : ""
            wrapMode: Text.WordWrap
        }
    }
}
