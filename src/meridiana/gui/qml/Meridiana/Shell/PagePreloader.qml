import QtQuick
import QtQuick.Window
import "../Controls" as M

// A shell supplies its loaders, foreground readiness and interaction. Qt owns compiled components.
Loader {
    id: preloader
    objectName: "pagePreloader"
    active: false
    onLoaded: item.next()
    sourceComponent: QtObject {
        id: warmup
        property var loading: null
        property Component compiled: null
        property bool creating: false
        property Timer stall: Timer { interval: preloader.stallInterval; onTriggered: warmup.finish(true) }
        property M.Later inspectLater: M.Later { onTriggered: warmup.inspect() }
        property Connections compileStatus: Connections {
            target: warmup.compiled
            function onStatusChanged() { warmup.inspectLater.ask() }
        }

        function eligible(loader) {
            return loader && loader.preloadAllowed && String(loader.preloadSource) !== ""
                && !loader.shown && !loader.visited && !loader.preloaded && !loader.preloadFailed
        }

        function pause() {
            if (loading.shown && creating && !loading.contentReady) return
            stall.stop()
            // Qt has no per-Loader pause with a shared controller. Keep the
            // compiled source and retry only the hidden, unfinished Loader.
            if (!preloader.incubation.pausePreload() && creating && !loading.item) creating = false
        }

        function inspect() {
            if (!loading) return
            if (loading.status === Loader.Error || compiled.status === Component.Error) finish(true)
            else if (loading.contentReady || (loading.shown && !creating)) finish(false)
            else if (loading.shown || (preloader.idle && !preloadDelay.running))
                resume()
        }

        function resume() {
            if (!loading.shown && !eligible(loading)) { finish(true); return }
            if (compiled.status !== Component.Ready) return
            if (!preloader.incubation.resumePreload()) { finish(true); return }
            if (!creating) {
                // Compile separately. A gesture that arrives during compilation cannot
                // turn the subsequent object creation into a synchronous load.
                loading.preloadComponent = compiled
                if (loading.prepareGeometry) loading.prepareGeometry()
                creating = true
            }
            if (!stall.running) stall.start()
        }

        function next() {
            if (!preloader.idle) return
            if (loading) { inspect(); return }
            for (const loader of preloader.candidates()) {
                if (!eligible(loader)) continue
                if (!preloader.incubation.preparePreload()) return
                // Let QML own the compiled component. Returning it through a
                // PySide slot can crash while Qt wraps the returned QObject.
                const component = Qt.createComponent(loader.preloadSource, Component.Asynchronous, warmup)
                if (!component) { loader.preloadFailed = true; continue }
                loading = loader
                compiled = component
                inspectLater.ask()
                return
            }
        }

        function finish(failed) {
            if (!loading) return
            if (failed) loading.preloadFailed = true
            else if (creating) loading.preloaded = true
            const loader = loading
            stall.stop()
            preloader.incubation.pausePreload()
            creating = false
            loading = null
            compiled = null
            if (failed && !loader.shown) loader.preloadComponent = null
            if (preloader.idle && !preloadDelay.running) preloader.schedule(preloader.betweenPages)
        }
    }

    required property Window hostWindow
    required property var incubation
    required property var candidates
    required property bool preparationEnabled
    required property bool available
    required property var foregroundReady
    property int quietInterval: 1500
    property int betweenPages: 350
    property int stallInterval: 3000
    readonly property bool idle: presented && preparationEnabled && available && !inputHeld
        && hostWindow.visible && hostWindow.visibility !== Window.Minimized
    property bool presented: false
    property bool inputHeld: false
    onIdleChanged: defer()

    function schedule(interval) {
        preloadDelay.interval = interval
        preloadDelay.restart()
    }

    function defer() {
        preloadDelay.stop()
        if (item?.loading) item.pause()
        if (idle) schedule(quietInterval)
    }

    function interaction(held) {
        inputHeld = held
        defer()
    }

    function refresh() {
        if (item?.loading) item.inspectLater.ask()
        else if (idle && !preloadDelay.running) schedule(quietInterval)
    }

    function inspect(loader) {
        if (item?.loading === loader) item.inspectLater.ask()
    }

    function preparing(loader) {
        return item?.loading === loader && item.creating
    }

    Timer {
        id: preloadDelay
        onTriggered: {
            if (!preloader.idle) return
            if (!preloader.foregroundReady()) { preloader.schedule(preloader.quietInterval); return }
            if (preloader.item) preloader.item.next()
            else preloader.active = true
        }
    }

    M.Later { id: presentedLater; onTriggered: preloader.presented = true }
    Connections {
        target: preloader.hostWindow
        enabled: preloader.preparationEnabled && !preloader.presented
        function onFrameSwapped() { if (preloader.hostWindow.visible) presentedLater.ask() }
    }
}
