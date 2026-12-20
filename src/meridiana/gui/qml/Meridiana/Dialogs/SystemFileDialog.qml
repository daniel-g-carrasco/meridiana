import QtQuick
import QtQuick.Dialogs
// The system's selector of a file or of a folder, the only one of the kit and of the app: a new one for every
// request, never one used again. Qt's selector through the portal (a Flatpak, QXdgDesktopPortalFileDialog in Qt 6.12)
// keeps what the requests before gave it: it adds every name to the earlier ones and proposes the first, it writes
// the answer's spaces again as %20 at every turn, and once it has saved it asks the portal to save for ever
// (Quotario 04/12/2026: the exports after the first were offered the first one's name, Excel and PDF named «.csv»).
//
// ask({purpose, kind, title, folder, name, filters, suffix}), every field but `kind` may be left out:
//   purpose  the word given back with the answer (which export, which field)
//   kind     "open" a file to read, "save" a file to write, "folder"
//   folder   where the selector begins, a URL
//   name     a save: the file proposed, a URL with its folder, never the folder alone (the portal would propose the
//            folder's own name and ask to replace it); an open: a file that is there, to show it chosen
//   filters  the name filters of a file, as FileDialog takes them
//   suffix   the extension added to a name written without one
// A host that has paths makes the URLs with fileUrl().
Item {
    id: root
    visible: false
    signal accepted(string purpose, url chosen)
    signal rejected(string purpose)
    function ask(request) {
        chooser.active = false          // the selector of the request before goes
        chooser.sourceComponent = request.kind === "folder" ? folderSelector : fileSelector
        chooser.active = true
        const dialog = chooser.item
        const name = request.name || ""
        // the portal is told the folder only by currentFolder: a name alone would open wherever the person was last
        const folder = request.folder || name.slice(0, name.lastIndexOf("/") + 1)
        dialog.purpose = request.purpose || ""
        if (request.title) dialog.title = request.title
        if (folder !== "") dialog.currentFolder = folder
        if (request.kind !== "folder") {
            dialog.fileMode = request.kind === "save" ? FileDialog.SaveFile : FileDialog.OpenFile
            dialog.nameFilters = request.filters || []
            if (request.suffix) dialog.defaultSuffix = request.suffix
            if (name !== "") dialog.selectedFile = name
        }
        dialog.open()
    }
    // a path as the URL the selector takes: "/tmp/x", "C:\x" and a network share's "\\server\x" alike, with the
    // characters a URL reads as something else (#, ?, %) written so that they stay in the name
    function fileUrl(path) {
        const forward = String(path).replace(/\\/g, "/")
        if (forward === "") return ""
        const written = encodeURI(forward).replace(/#/g, "%23").replace(/\?/g, "%3F")
        return forward.startsWith("//") ? "file:" + written : "file://" + (forward.startsWith("/") ? "" : "/") + written
    }
    Loader { id: chooser; active: false }
    Component {
        id: fileSelector
        FileDialog {
            objectName: "systemFileDialog"
            property string purpose: ""
            onAccepted: root.accepted(purpose, selectedFile)
            onRejected: root.rejected(purpose)
        }
    }
    Component {
        id: folderSelector
        FolderDialog {
            objectName: "systemFileDialog"
            property string purpose: ""
            onAccepted: root.accepted(purpose, selectedFolder)
            onRejected: root.rejected(purpose)
        }
    }
}
