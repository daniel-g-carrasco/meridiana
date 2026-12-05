import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

Column {
    id: root
    required property var backend
    spacing: Theme.space.S
    function fold(text) { return text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "") }
    function matching(clients, query) {
        const terms = fold(query.trim()).split(/\s+/)
        return clients.map(client => ({
            name: client.name,
            jobs: client.jobs.map(job => ({
                name: job.name, code: job.code,
                files: job.files.filter(file => {
                    const text = fold([client.name, job.code, job.name, file.name, file.revision, file.address].join(" "))
                    return terms.every(term => text.includes(term))
                })
            })).filter(job => job.files.length)
        })).filter(client => client.jobs.length)
    }
    readonly property var clients: matching(backend.catalogue, search.text)
    Item { width: 1; height: Theme.space.M }
    M.CopyLabel { text: root.backend.words.registry; textStyle: "label" }
    M.TextField {
        id: search
        objectName: "fileCatalogueSearch"
        width: parent.width
        placeholderText: root.backend.words.projectSearch
        Accessible.name: placeholderText
    }
    M.EmptyState {
        width: parent.width; visible: !root.clients.length
        iconName: "folder-open"; title: root.backend.words.noProjects
    }
    Repeater {
        model: root.clients
        delegate: Column {
            id: client
            required property var modelData
            width: root.width
            spacing: Theme.space.XS
            M.CopyLabel { width: parent.width; text: client.modelData.name; textStyle: "strong"; elide: Text.ElideMiddle }
            Repeater {
                model: client.modelData.jobs
                delegate: Column {
                    id: job
                    required property var modelData
                    x: Theme.space.M; width: parent.width - x
                    M.CopyLabel {
                        width: parent.width
                        text: job.modelData.code + " " + job.modelData.name
                        textStyle: "secondary"; elide: Text.ElideMiddle
                    }
                    Repeater {
                        model: job.modelData.files
                        delegate: M.Button {
                            id: project
                            required property var modelData
                            objectName: "fileCatalogueProject:" + modelData.name
                            width: parent.width; flat: true; leftPadding: Theme.space.M
                            text: [modelData.name, modelData.revision].filter(Boolean).join(" · ")
                            tip: modelData.path
                            contentItem: M.ListRowContent { title: project.text; iconName: "file-text" }
                            onClicked: root.backend.openChosen(modelData.path)
                        }
                    }
                }
            }
        }
    }
}
