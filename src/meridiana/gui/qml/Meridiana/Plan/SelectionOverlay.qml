import QtQuick
import Meridiana.Theme
import Meridiana.Controls as Controls
import "Selection.js" as Selection
Item {
    id: root
    property var modules: []
    property var moduleSource: null
    property var _moduleRegion: null
    function invalidateModules() {
        _moduleRegion = null
        _under = null
        _lastTaken = null
        _maskKey = ""
        requestPaint()
    }
    Connections {
        target: root.moduleSource
        function onModulesChanged() { root.invalidateModules() }
    }
    onModuleSourceChanged: invalidateModules()
    function modulesIn(bounds) {
        if (!moduleSource) return moduleIndex
        const region = _moduleRegion
        if (region && bounds[0] >= region.box[0] && bounds[1] >= region.box[1]
                && bounds[2] <= region.box[2] && bounds[3] <= region.box[3]) return region.index
        const margin = Math.max(12 / viewScale, (bounds[2]-bounds[0])/8, (bounds[3]-bounds[1])/8)
        const box = [bounds[0]-margin, bounds[1]-margin, bounds[2]+margin, bounds[3]+margin]
        const index = Selection.buildIndex(moduleSource.moduleCandidates(box[0], box[1], box[2], box[3]))
        _moduleRegion = {box: box, index: index}
        _lastTaken = null
        _maskKey = ""
        return index
    }
    property var objects: []
    property var selectable: []      // the phase's rule, from the editor (PlanController.clickKinds)
    property var anchor: ({oid:"",ring:[]})
    readonly property bool takesModules: selectable.indexOf("module")>=0
    property var selectionState: ({swept:[]})
    property bool live: true
    property bool drawHover: true
    property bool sweeping: false
    property bool removing: false
    property bool modified: false
    property string kind: "window"
    property var ring: []
    property point pointer: Qt.point(0,0)
    property real viewScale: 1
    property real offsetX: 0
    property real offsetY: 0
    property real viewRotation: 0
    property var colours: ({halo:Theme.colors.overlay.halo,sweep_window:Theme.colors.overlay.sweep_window,sweep_crossing:Theme.colors.overlay.sweep_crossing,sweep_remove:Theme.colors.overlay.remove})
    property var hoverColours: Theme.colors.hot
    readonly property var moduleIndex: Selection.buildIndex(modules)
    readonly property var objectIndex: Selection.buildIndex(objects.filter(function(row){
        return selectable.indexOf(row.kind)>=0
    }))
    property var chosen: []
    property var hovered: null
    property string action: ""
    property real queryMilliseconds: 0
    property int queryCount: 0
    property int paintCount: 0
    property real paintMilliseconds: 0
    property string _maskKey: ""
    property var _lastTaken: null
    property var _lastHit: null
    property bool _wasSweeping: false
    readonly property color highlightColour: removing && sweeping || action==="remove" ? colours.sweep_remove :
        sweeping ? hoverColours.module : hovered ? hoverColours[hovered.record.kind] : hoverColours.module
    readonly property int candidateCount: chosen.length
    // R617: what is under the pointer on the one scale of the highlights (design.Highlight): HOVER over a HALO
    readonly property real hoverWidth: Theme.highlight.HOVER
    readonly property real haloWidth: Theme.highlight.HOVER + Theme.highlight.HALO
    readonly property var hoveredOutline: !live || sweeping || !hovered ? [] : [
        {points:hovered.record.points,closed:true,fill:"transparent",stroke:highlightColour.toString(),width:hoverWidth,dashed:true}]
    readonly property var hoveredRidges: {
        if (!live || sweeping || !hovered || ["building","pitch"].indexOf(hovered.record.kind)<0) return []
        var oid=hovered.record.oid.split(":")[0]
        return objects.filter(o=>o.kind==="ridge" && o.oid===oid).map(o=>({
            points:o.points,closed:false,fill:"transparent",stroke:hoverColours[hovered.record.kind],width:haloWidth}))
    }
    function scene(p) {
        var a=-viewRotation*Math.PI/180,c=Math.cos(a),s=Math.sin(a),x=(p.x-offsetX)/viewScale,y=(p.y-offsetY)/viewScale
        return [x*c-y*s,x*s+y*c]
    }
    function requestPaint() { update.restart() }
    function projectedBox(b) {
        var a=viewRotation*Math.PI/180,c=Math.cos(a)*viewScale,s=Math.sin(a)*viewScale
        var xs=[b[0]*c-b[1]*s,b[2]*c-b[1]*s,b[2]*c-b[3]*s,b[0]*c-b[3]*s]
        var ys=[b[0]*s+b[1]*c,b[2]*s+b[1]*c,b[2]*s+b[3]*c,b[0]*s+b[3]*c]
        return [Math.min.apply(null,xs)+offsetX,Math.min.apply(null,ys)+offsetY,
                Math.max.apply(null,xs)+offsetX,Math.max.apply(null,ys)+offsetY]
    }
    // What is under a point of the scene. Searched again only when the point, the lists or (off a module) the reach
    // in metres change: a zoom about the pointer keeps the same point under it, and every frame of it searched all
    // the modules again and drew the outline and the tooltip of what it found anew (profiled 05/12/2026).
    property var _under: null
    property int searchCount: 0
    function under(p) {
        var reach=6/viewScale, was=_under
        var index=takesModules ? modulesIn([p[0]-reach,p[1]-reach,p[0]+reach,p[1]+reach]) : null
        if(was && was.modules===index && was.objects===objectIndex && was.takes===takesModules
                && Math.hypot(p[0]-was.p[0],p[1]-was.p[1])*viewScale<0.01 && (was.inside || was.reach===reach))
            return was.hit
        var hit=null, inside=false, at=takesModules ? Selection.hit(index,p,reach) : -1
        if(at>=0) { hit=index[at]; inside=hit.points.length>=3 && Selection.locate(p,hit.points)>=0 }
        else { at=Selection.hit(objectIndex,p,0); if(at>=0) hit=objectIndex[at] }
        _under={modules:index,objects:objectIndex,takes:takesModules,p:p,reach:reach,hit:hit,inside:inside}
        searchCount++
        return hit
    }
    // The plan held and moved by the pointer (a pan): what is under the pointer goes with it. Nothing is searched
    // until it is let go: the pointer is told a step before the camera follows it, so each step searched twice, a
    // step off the module and on it again.
    property bool held: false
    // taken: the step that took it moved the pointer before the plan, and its search would find the module beside
    onHeldChanged: if(held && !sweeping) update.stop(); else requestPaint()
    function follow() { if(!held || sweeping) requestPaint() }
    function refresh() {
        var then=Date.now(), out=[], hit=null, sign="", taken=[]
        if(live && sweeping) {
            var area=ring.map(scene)
            var index=takesModules && area.length ? modulesIn(Selection.box(area)) : objectIndex
            taken=Selection.chosen(index,area,kind)
            if(taken===_lastTaken) out=chosen
            else for(var i=0;i<taken.length;i++) out.push(index[taken[i]])
            sign=removing ? "remove" : "add"
        } else if(live) {
            var p=scene(pointer)
            hit=under(p)
            // Inside what is selected a click stays on it (R427): light only what that click would take.
            if(hit && anchor.ring.length && Selection.locate(p,anchor.ring)>=0 &&
                    (hit.record.kind!=="module" || hit.record.oid!==anchor.oid)) hit=null
            if(hit && hit.record.kind==="module" && modified && selectionState.swept.length) {
                var found=selectionState.swept.some(function(m){return m[0]===hit.record.oid && m[1]===hit.record.key})
                sign=found && removing ? "remove" : "add"      // R529: Shift only adds, Ctrl toggles
            }
        }
        var key=[live,takesModules,sweeping,viewScale,offsetX,offsetY,viewRotation,width,height].join("|")
        var dirty=Qt.rect(0,0,width,height)
        if(key===_maskKey) {
            if(sweeping && _lastTaken) {
                var change=taken===_lastTaken ? null : Selection.changedBounds(index,_lastTaken,taken)
                if(change) { var b=projectedBox(change); dirty=Qt.rect(b[0]-4,b[1]-4,b[2]-b[0]+8,b[3]-b[1]+8) }
                else dirty=null
            } else if(hit===_lastHit) dirty=null
        }
        if(out!==chosen) chosen=out
        _lastTaken=taken; _lastHit=hit; hovered=hit; action=sign
        queryMilliseconds=Date.now()-then; queryCount++
        _maskKey=key
        // Hover has native paths. Do not clear and upload two full-size empty
        // textures at every pan/zoom. One final clear removes a completed sweep.
        var hasSweep=live && sweeping
        if(hasSweep || _wasSweeping) {
            if(dirty) canvas.markDirty(Qt.rect(dirty.x*canvas.rasterScale,dirty.y*canvas.rasterScale,
                                               dirty.width*canvas.rasterScale,dirty.height*canvas.rasterScale))
            outline.requestPaint()
        }
        _wasSweeping=hasSweep
    }
    onModuleIndexChanged: invalidateModules()
    onObjectIndexChanged: { _maskKey=""; _lastTaken=null; requestPaint() }
    onSelectionStateChanged: requestPaint()
    onLiveChanged: requestPaint()
    onSweepingChanged: requestPaint()
    onRemovingChanged: requestPaint()
    onModifiedChanged: requestPaint()
    // the window being swept and its kind follow the pointer at every step, and matter only to a sweep
    onKindChanged: if(sweeping) requestPaint()
    onRingChanged: if(sweeping) requestPaint()
    onPointerChanged: follow()
    onViewScaleChanged: requestPaint()
    onOffsetXChanged: follow()
    onOffsetYChanged: follow()
    onViewRotationChanged: requestPaint()
    Component.onCompleted: requestPaint()
    Timer { id: update; interval: 0; onTriggered: root.refresh() }
    Canvas {
        id: canvas
        // Membership mask needs one texel per logical pixel. The GPU outline is still device-resolution.
        property real rasterScale: 1/Screen.devicePixelRatio
        width: parent.width*rasterScale; height: parent.height*rasterScale
        onWidthChanged: root.requestPaint()
        onHeightChanged: root.requestPaint()
        onPaint: function(region) {
            var then=Date.now(),ctx=getContext("2d")
            ctx.setTransform(1,0,0,1,0,0); ctx.clearRect(region.x,region.y,region.width,region.height)
            if(!root.live) return
            ctx.save()
            ctx.beginPath();ctx.rect(region.x,region.y,region.width,region.height);ctx.clip()
            ctx.scale(rasterScale,rasterScale)
            ctx.translate(root.offsetX,root.offsetY);ctx.rotate(root.viewRotation*Math.PI/180);ctx.scale(root.viewScale,root.viewScale)
            var viewportRegion=Qt.rect(region.x/rasterScale,region.y/rasterScale,region.width/rasterScale,region.height/rasterScale)
            var rows=root.sweeping ? root.chosen : []
            var projection=[root.viewScale,root.offsetX,root.offsetY,root.viewRotation].join("|")
            // Only fill the mask. Cosmetic outlines are sampled on the GPU, without raster strokes.
            for(var batch=0;batch<rows.length;batch+=64) {
                ctx.beginPath()
                for(var i=batch;i<Math.min(rows.length,batch+64);i++) {
                    if(rows[i].projection!==projection) { rows[i].screenBounds=root.projectedBox(rows[i].bounds); rows[i].projection=projection }
                    var b=rows[i].screenBounds
                    if(b[2]<viewportRegion.x-3 || b[3]<viewportRegion.y-3 || b[0]>viewportRegion.x+viewportRegion.width+3 || b[1]>viewportRegion.y+viewportRegion.height+3) continue
                    var pts=rows[i].points
                    if(!pts.length) continue
                    ctx.moveTo(pts[0][0],pts[0][1])
                    for(var j=1;j<pts.length;j++) ctx.lineTo(pts[j][0],pts[j][1])
                    ctx.closePath()
                }
                ctx.fillStyle="white";ctx.fill()
            }
            ctx.restore()
            root.paintMilliseconds=Date.now()-then;root.paintCount++
        }
    }
    ShaderEffectSource { id: mask; sourceItem: canvas; hideSource: true; live: true }
    Controls.ViewMask {
        anchors.fill: parent
        visible: root.sweeping
        source: mask
        ink: root.highlightColour
        fillOpacity: (root.takesModules ? Theme.highlight.FILL_SWEPT : Theme.highlight.FILL_SWEEP)/255
    }
    Item {
        visible: root.drawHover
        x: root.offsetX; y: root.offsetY; scale: root.viewScale; rotation: root.viewRotation
        transformOrigin: Item.TopLeft
        PolygonLayer { objects: root.drawHover ? root.hoveredRidges : [] }
        PolygonLayer { objects: root.drawHover ? root.hoveredOutline : [] }
    }
    Controls.ViewStroke {
        id: outline
        anchors.fill: parent
        visible: root.live && root.sweeping && root.ring.length > 0
        points: root.ring.length ? root.ring.concat([root.ring[0]]) : []
        dashed: root.kind === "crossing"
        ink: root.removing ? root.colours.sweep_remove : root.kind === "window" ? root.colours.sweep_window : root.colours.sweep_crossing
        ground: Qt.rgba(ink.r, ink.g, ink.b, Theme.highlight.FILL_SWEEP/255)
        function requestPaint() {}
    }
    Controls.PointerSign {
        // R535: the same sign as the 3D view's corners with Ctrl
        objectName: "selectionSign"
        visible: root.live && root.action!==""
        pointer: root.pointer; sign: root.action; colours: root.colours; addColor: root.hoverColours.module
    }
}
