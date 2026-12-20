import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

// String names and module numbers (R467, R496). They lie over every string's dots and lines (z), and never on a dot:
// each label tries the sides of its module, across the string first, then a little further with a short leader.
// The draft's numbers come first (they are what the hand is doing), then the measures of the sides (`avoid`), then
// the names, which make way. They are laid out at the settled zoom and, while the wheel or the fingers zoom, only
// moved with the plan (`follow`): a zoom step costs a multiplication per pill, not a layout. R560 (Daniel 08/11/2026:
// «le pillole in pianta degli inverter e delle stringhe vengono zoommate insieme allo zoom della pianta»): the pills
// keep their size on screen at every zoom, like the measures of the sides; until r26 the whole layer was scaled
// (R496), and since R541 (settled 300 ms after the last notch) a zoom showed them growing and shrinking.
// R555 (14) (Daniel 09/11/2026: «le pillole delle stringhe più simili a quelle delle quote dei lati»): every label is
// the sides' pill, M.LengthPill: a name is the string's colour in the side's disc, the name, its state in a disc as
// large at the other end; a number is the pill with its number alone. They give way in one manner, the sides' one:
// whole, or the disc alone. Until then a name lost its state between 6 and 14 px a module (3 px narrower) and became
// a bare coloured disc of its own drawing under 6.
// What they say depends on the modules' size on screen (R707, study 55; the thresholds are the backend's levels):
//   from 40 px             the numbers of the chosen string too;
//   near (14 px and more)  a name for each string, with its state;
//   mid  (5 to 14 px)      one pill for each inverter, in the middle of its strings' modules: «Inverter 3 · 10
//                          strings» and the worst state of its strings, or how many are to check;
//   far  (under 5 px)      «Inverter 3» and the state alone; under 2.5 px nothing.
// (until R707 the names stayed down to 6 px, then a bare disc for each string and a notice for each inverter with
// something to check: eighty discs without a name over four buildings of a hundred pixels)
Item {
    id: root
    objectName: "stringLabels"
    required property var plan
    required property var backend
    property var avoid: []                 // boxes of other pills (the sides' measures) the names keep off
    // R706: the same boxes again lay nothing out. The plan's signal of the overlays makes the sides' pills anew
    // (mostly none: nothing is selected), and each time the names were all laid out again, 10 ms of the window.
    readonly property string avoidKey: JSON.stringify(avoid.map(function(b){var o=b.bounds || b; return [o.x,o.y,o.width,o.height]}))
    property var avoided: []
    onAvoidKeyChanged: avoided=avoid
    // A scene transform avoids sending geometry changes through every pill and its attached text menu.
    transform: Translate { x: plan.annotationCamera.x; y: plan.annotationCamera.y }
    readonly property real dpr: Screen.devicePixelRatio || 1
    readonly property point planOrigin: {
        for (let node = plan; node; node = node.parent) { node.x; node.y }
        return plan.mapToItem(null, 0, 0)
    }
    z: Theme.stack.LABEL           // over the dots, under the bars over the plan (R577, R616)
    // the zoom now against the settled one: the pills' centres move by it, their size does not
    readonly property real follow: plan.settledZoom>0 ? plan.annotationCamera.zoom/plan.settledZoom : 1
    Scale { id: followInk; xScale: 1/root.follow; yScale: 1/root.follow }
    readonly property real pixels: backend.moduleSize*plan.settledZoom
    readonly property string level: pixels>=backend.levels.string ? "near" : pixels>=backend.levels.field ? "mid" : "far"
    readonly property var labels: backend.stringLabels
    readonly property var draftLabels: backend.draftLabels
    // M.LengthPill's height and disc, the same for every label (its width is the layout's)
    readonly property real line: M.PillPlace.height(metrics.height, 0, Theme.annotation.LABEL_PAD)
    readonly property real disc: line-2*Theme.space.XXS
    function stateSign(state) { return state==="ok" ? "check" : state==="fail" ? "stop" : "warning" }

    // R706: the dots in squares of `dotCell` metres, turned as the plan is (East, North as plain numbers, the list
    // of their records was a tenth of a second at 2000 modules): made when the dots or the bearing change. Every
    // layout sorted them all again in squares of the screen, at each settled zoom and each signal of the plan.
    readonly property real dotCell: 2
    readonly property var dotGrid: {
        var a=plan.bearing*Math.PI/180,c=Math.cos(a),s=Math.sin(a),dots=backend.dotPlaces,cell=dotCell,grid={}
        for(var d=0;d<dots.length;d+=2) {
            var dx=dots[d]*c+dots[d+1]*s,dy=dots[d]*s-dots[d+1]*c
            var key=Math.floor(dx/cell)+":"+Math.floor(dy/cell)
            if(!grid[key]) grid[key]=[]
            grid[key].push(dx,dy)
        }
        return grid
    }
    // the string chosen as a number: the plan's signal of the overlays, with the same string, lays nothing out
    readonly property int chosen: backend.chosenString
    // what a level of detail does not show: the strings' names below the strings' scale, the numbers of the chosen
    // string below the modules' (what the hand is drawing always shows)
    function hides(item) {
        if(item.draft) return false
        return item.kind==="number" ? pixels<backend.levels.module : item.kind==="name" && level!=="near"
    }
    function place(items, used, avoidBoxes, far) {
        var a=plan.bearing*Math.PI/180,c=Math.cos(a),s=Math.sin(a),zoom=plan.settledZoom
        // the dots are in the way only where they show: near the modules
        var cell=dotCell*zoom,grid=far || root.level!=="near" ? null : dotGrid,reach=Theme.annotation.POINT/2+Theme.space.XXS
        function covered(b) {
            var n=0
            if(!grid || !(cell>0)) return n
            for(var gx=Math.floor((b.x-reach)/cell);gx<=Math.floor((b.x+b.width+reach)/cell);++gx)
                for(var gy=Math.floor((b.y-reach)/cell);gy<=Math.floor((b.y+b.height+reach)/cell);++gy) {
                    var list=grid[gx+":"+gy]
                    if(!list) continue
                    for(var i=0;i<list.length;i+=2) {
                        var px=list[i]*zoom,py=list[i+1]*zoom
                        var qx=Math.max(b.x,Math.min(px,b.x+b.width))-px
                        var qy=Math.max(b.y,Math.min(py,b.y+b.height))-py
                        if(qx*qx+qy*qy<reach*reach) ++n
                    }
                }
            return n
        }
        function hits(b,list) {
            for(var i=0;i<list.length;++i) {
                var o=list[i].bounds || list[i]
                if(b.x-2<o.x+o.width && b.x+b.width+2>o.x && b.y-2<o.y+o.height && b.y+b.height+2>o.y) return true
            }
            return false
        }
        var chosen=root.chosen
        function rank(l){return (l.kind==="number"?0:2)+(l.run===chosen?0:1)}
        var ordered=items.map(function(l,i){return {label:l,index:i}}).sort(function(p,q){return rank(p.label)-rank(q.label)})
        var out=[]
        for(var k=0;k<ordered.length;++k) {
            var item=ordered[k].label,isName=item.kind==="name",centred=item.kind==="inverter",disc=isName && far
            if(root.hides(item)) continue
            // the sides' pill: one height; a name's state at every zoom where its name shows (R555 14)
            var h=root.line,symbol=(isName || centred) && !disc ? root.disc : 0
            var w=disc ? h : M.PillPlace.width(metrics.advanceWidth(item.text), 0, isName ? root.disc : 0,
                                              Theme.space.XXS, Theme.space.XS, Theme.space.S, symbol)
            var dirX=item.dirX===undefined?1:item.dirX,dirY=item.dirY===undefined?0:item.dirY
            var direction=centred ? 0 : M.PillPlace.readable(Math.atan2(dirX*s-dirY*c,dirX*c+dirY*s)*180/Math.PI)
            var wx=item.x*c+item.y*s,wy=item.x*s-item.y*c,px=zoom*wx,py=zoom*wy
            var best=null
            if(disc || centred) {           // on its point: a string's disc, an inverter's pill
                var b0={x:px-w/2,y:py-h/2,width:w,height:h,ox:0,oy:0,leaderX:0,leaderY:0,leader:0,angle:0}
                if(hits(b0,used) || hits(b0,avoidBoxes)) continue
                best=b0
            } else {
                var ex=item.dirX===undefined?1:item.dirX,ey=item.dirY===undefined?0:item.dirY
                var tx=ex*c+ey*s,ty=ex*s-ey*c,tl=Math.sqrt(tx*tx+ty*ty)||1
                tx/=tl; ty/=tl
                var nx=-ty,ny=tx
                if(ny>1e-9 || (Math.abs(ny)<=1e-9 && nx<0)) { nx=-nx; ny=-ny }    // the upper side of the screen first
                var ways=isName ? [[nx,ny,0],[-nx,-ny,0],[-tx,-ty,0],[nx,ny,1],[-nx,-ny,1],[-tx,-ty,1]]
                                : [[nx,ny,0],[-nx,-ny,0],[nx,ny,1],[-nx,-ny,1]]
                // Piano dei ritocchi 10/12/2026, point 3 (variant A, «spillo»): a name is pinned to its string's first
                // dot. The pill slides along its axis (ax, ay) until its coloured disc stands on the way out from the
                // point, and its leader runs from the disc to the dot. Every end is in the anchor's upright frame, from
                // the pill's centre: until then the leader was drawn inside the turned pill with screen offsets, and
                // with a turned plan it ended beside the pill or across its head.
                var gap=Theme.annotation.LEADER_GAP,step=Theme.annotation.RING_STEP
                var ax=Math.cos(direction*Math.PI/180),ay=Math.sin(direction*Math.PI/180)
                var along=isName ? w/2-Theme.space.XXS-root.disc/2 : 0      // from the pill's centre to its disc
                for(var j=0;j<ways.length;++j) {
                    var ux=ways[j][0],uy=ways[j][1],ring=ways[j][2]*(h+step),ox,oy,sx,sy,lead
                    if(isName) {
                        var q=ux*ax+uy*ay
                        if(q<-0.5) continue             // the disc at the far end: its pin would cross the pill
                        var dd=(q>0.5 ? Theme.space.XXS+root.disc/2 : h/2)+gap+ring
                        ox=ux*dd+ax*along; oy=uy*dd+ay*along
                        sx=-ax*along-ux*root.disc/2; sy=-ay*along-uy*root.disc/2; lead=dd-root.disc/2
                    } else {
                        var reachOut=Math.abs(ux*tx+uy*ty)*w/2+Math.abs(-ux*ty+uy*tx)*h/2,dist=reachOut+gap+ring
                        ox=ux*dist; oy=uy*dist
                        sx=-ux*reachOut; sy=-uy*reachOut; lead=dist-reachOut-Theme.annotation.LEADER_SHORT
                    }
                    var b={x:px+ox-w/2,y:py+oy-h/2,width:w,height:h,ox:ox,oy:oy,leaderX:sx,leaderY:sy,leader:lead,
                           angle:Math.atan2(-uy,-ux)*180/Math.PI}
                    b.bounds=M.PillPlace.rotatedBox(b.x,b.y,w,h,direction)
                    if(hits(b.bounds,used) || hits(b.bounds,avoidBoxes)) continue
                    b.dots=covered(b.bounds)
                    if(best===null || b.dots<best.dots) best=b
                    if(b.dots===0) break
                }
                if(best===null) {
                    if(isName || item.number!==1) continue      // names and numbers between others make way, as before
                    best={x:px+nx*(h/2+gap)-w/2,y:py+ny*(h/2+gap)-h/2,width:w,height:h,ox:nx*(h/2+gap),
                          oy:ny*(h/2+gap),leaderX:0,leaderY:0,leader:0,angle:0}
                }
            }
            used.push(best)
            // where it shows, in two parts: its point on the plan turned and unscaled (wx, wy, metres) and its centre
            // away from that point in pixels (ox, oy); `x`, `y` and `bounds`, on the screen at this zoom, are for the
            // layout and the pointer only. A pill that keeps its side at another zoom is the same row (pillRow)
            out.push({index:ordered[k].index,direction:direction,bounds:best.bounds,x:best.x,y:best.y,wx:wx,wy:wy,
                      ox:best.ox,oy:best.oy,width:w,height:h,symbol:symbol,item:item,disc:disc,
                      leaderX:best.leaderX,leaderY:best.leaderY,leader:best.leader,angle:best.angle})
        }
        return out
    }
    // the draft's numbers first: nothing in their way but each other
    readonly property var draftBoxes: place(draftLabels, [], [], false)
    // The names and numbers (`boxes`) and, below the strings' scale, the inverters' pills (`notices`), placed in
    // one go: a settled zoom is one list for the backend's model (placePills), not two
    readonly property var placed: {
        var used=draftBoxes.map(function(b){return b.bounds || {x:b.x,y:b.y,width:b.width,height:b.height}})
        return {boxes:place(labels, used, avoided, level==="far"), notices:place(noticeItems(), [], avoided, false)}
    }
    readonly property var boxes: placed.boxes
    readonly property var notices: placed.notices
    // The inverters' pills are rows of the same model as the names, after them. They were a Repeater on the list
    // itself, which made every one of them again at each settled zoom (a JS array as a model): 50 ms of the window
    // with 17 inverters, 250 ms with 49, at every zoom below the strings' scale (profiled 05/12/2026).
    // An inverter has two rows, one for each of its texts (with its strings, and from far its name alone), shown
    // in turn: a pill is moved, hidden and shown, its text is never changed where it stands (Qt then draws it with
    // another antialiasing than a pill just made: seen on the real window, 05/12/2026).
    readonly property int noticeBase: labels.length
    function noticeRow(index) { return noticeBase+2*index+(level==="mid" ? 0 : 1) }
    // R706: keep the delegates when the labels give way at another scale. R732: update them a few at a time.
    property int kept: 0
    onPlacedChanged: {
        // from `placed` itself: `boxes` and `notices` may still be the last ones when this is told
        let count=kept
        for (const box of placed.boxes)
            count=Math.max(count, box.index+1)
        for (const box of placed.notices)
            count=Math.max(count, noticeRow(box.index)+1)
        kept=count
        placePills()
    }
    readonly property var blank: ({direction:0,wx:0,wy:0,ox:0,oy:0,width:2*line,height:line,symbol:disc,disc:false,
                                   leaderX:0,leaderY:0,leader:0,angle:0,
                                   item:{kind:"",run:-1,text:" ",colour:"transparent",state:"ok"}})
    // A pill's row without what changes with the zoom alone, and a pill that gives way keeps its row, hidden by
    // `pillShown`: after a zoom the backend's model tells only the pills that changed side or text, not all of them.
    // Each told pill makes its whole delegate again: 0,3 s at 10 000 modules after every zoom, and as much again
    // every time the names came back near the modules (05/12/2026).
    function pillRow(box) {
        return {index:box.index,direction:box.direction,wx:box.wx,wy:box.wy,ox:box.ox,oy:box.oy,width:box.width,
                height:box.height,symbol:box.symbol,item:box.item,disc:box.disc,leaderX:box.leaderX,
                leaderY:box.leaderY,leader:box.leader,angle:box.angle}
    }
    property var pillRows: []
    property var pillShown: []
    function samePill(a, b) {
        if(a===b) return true
        for(const key in a) {
            if(key==="item") {
                for(const k in a.item) if(a.item[k]!==b.item[k]) return false
                for(const k in b.item) if(!(k in a.item)) return false
            } else if(a[key]!==b[key]) return false
        }
        return true
    }
    function placePills() {
        var rows=pillRows.slice(0, kept),shown=Array(kept).fill(false),changed=rows.length!==pillRows.length
        while(rows.length<kept) rows.push(blank)
        function put(box, index) {
            var row=pillRow(box)
            row.index=index
            if(!samePill(row, rows[index])) { rows[index]=row; changed=true }
            shown[index]=true
        }
        for(const box of placed.boxes) put(box, box.index)
        for(const box of placed.notices) put(box, noticeRow(box.index))
        pillShown=shown
        if(changed) {
            pillRows=rows
            backend.placeStringPills(rows)
        }
    }
    Component.onCompleted: placePills()
    // R707: below the strings' scale one pill for each inverter, in the middle of the modules of its strings (the
    // backend's inverterCentres; its first string's name where it has none): how many strings it has, or how many
    // are to check, and the worst of their states; from far its name and the state alone
    function noticeItems() {
        if(level==="near" || pixels<backend.levels.colourGone) return []
        var by={},order=[]
        for(var i=0;i<labels.length;++i) {
            var l=labels[i]
            if(l.kind!=="name") continue
            var inv=l.inverter||0
            if(!by[inv]) { by[inv]={inverter:inv,x:l.x,y:l.y,strings:0,count:0,fail:0,kind:"inverter",run:inv,colour:"transparent",text:""}; order.push(inv) }
            by[inv].strings++
            if(l.state==="fail") by[inv].fail++
            if(l.state!=="ok") by[inv].count++
        }
        var centres=backend.inverterCentres
        for(var m=0;m<centres.length;++m) {
            var at=by[centres[m].inverter]
            if(at) { at.x=centres[m].x; at.y=centres[m].y }
        }
        var items=[]
        for(var k=0;k<order.length;++k) {
            var n=by[order[k]]
            var name=n.inverter ? qsTr("Inverter %1").arg(n.inverter) : qsTr("Without an inverter")
            n.text=level!=="mid" ? name : name+" · "+(n.count ? qsTr("%1 to check").arg(n.count)
                                                      : n.strings===1 ? qsTr("1 string") : qsTr("%1 strings").arg(n.strings))
            n.state=n.fail ? "fail" : n.count ? "check" : "ok"
            items.push(n)
        }
        return items
    }
    FontMetrics { id: metrics; font.family: Theme.fontFamily; font.pixelSize: Theme.annotation.LABEL_SIZE }

    component PillAnchor: Item {
        id: anchor
        required property var modelData
        property bool shown: true
        visible: shown && modelData.item.kind!==""
        z: modelData.item.kind==="inverter" ? 1 : 0        // an inverter's pill over the draft's numbers, as before
        x: modelData.wx*plan.settledZoom+modelData.ox
        y: modelData.wy*plan.settledZoom+modelData.oy
        transform: followInk
        // The leader, from (leaderX, leaderY), `leader` long, at `angle` degrees: three plain rectangles, which join
        // the drawing's batches (a Shape of two paths for each pill until then). A name's in its string's colour and
        // as thick as the strings' paths (Annotation.STRING_PATH), a number's in the labels' ink.
        readonly property bool led: modelData.leader > 3
        readonly property bool pin: modelData.item.kind==="name"
        readonly property point along: Qt.point(Math.cos(modelData.angle*Math.PI/180), Math.sin(modelData.angle*Math.PI/180))
        readonly property real thick: pin ? Theme.annotation.STRING_PATH : Theme.annotation.STROKE
        readonly property color ink: pin ? modelData.item.colour : backend.planColors.label_fg
        // Piano dei ritocchi 10/12/2026, points 2 and 3: the leader and the state's sign beside the pill, in this
        // upright frame. The leader's halo under the pill, its stroke over it: a name's stroke goes on into its disc
        // and ends on the string's first dot, drawn again over it, so disc, leader and dot are one shape in the
        // string's colour (the finish «pallino e gambo», chosen on the enlarged drafts of the joint).
        // the halo, round at both ends, under the pill
        Rectangle {
            visible: anchor.led
            readonly property real across: anchor.thick+2*Theme.annotation.HALO_EXTRA
            width: modelData.leader+across; height: across; radius: across/2
            x: modelData.leaderX+anchor.along.x*modelData.leader/2-width/2
            y: modelData.leaderY+anchor.along.y*modelData.leader/2-height/2
            rotation: modelData.angle
            color: Qt.rgba(0, 0, 0, Theme.annotation.HALO_ALPHA); antialiasing: true
        }
        Pill { id: pill; modelData: parent.modelData; shown: parent.shown }
        // the stroke over the pill; a name's goes on into its disc
        Rectangle {
            objectName: "stringLeader"
            visible: anchor.led
            readonly property real inset: anchor.pin ? root.disc/2 : 0
            readonly property point start: Qt.point(modelData.leaderX, modelData.leaderY)
            readonly property point end: Qt.point(modelData.leaderX+anchor.along.x*modelData.leader,
                                                  modelData.leaderY+anchor.along.y*modelData.leader)
            width: modelData.leader+inset; height: anchor.thick
            x: modelData.leaderX+anchor.along.x*(modelData.leader-inset)/2-width/2
            y: modelData.leaderY+anchor.along.y*(modelData.leader-inset)/2-height/2
            rotation: modelData.angle
            color: anchor.ink; antialiasing: true
        }
        // a name's: its string's first dot again, over the end of the stroke and of its halo
        Rectangle {
            visible: anchor.led && anchor.pin
            width: Theme.annotation.POINT; height: width; radius: width/2
            x: modelData.leaderX+anchor.along.x*modelData.leader-width/2
            y: modelData.leaderY+anchor.along.y*modelData.leader-height/2
            color: anchor.ink; antialiasing: true
        }
        PlanSymbol {
            // upright, in the middle of the pill's round end: inside the turned pill it was an image of 13 px turned
            // and sampled without smoothing, its edge in steps (16.png); upright, the icon's own snap puts it on the
            // pixels
            readonly property real turn: pill.rotation*Math.PI/180
            readonly property real reach: pill.endX+pill.end/2-pill.width/2
            visible: pill.end>0; size: pill.end; round: true
            x: pill.x+pill.width/2+Math.cos(turn)*reach-width/2
            y: pill.y+pill.height/2+Math.sin(turn)*reach-height/2
            name: root.stateSign(modelData.item.state)
            shapes: backend.statusSymbols
        }
    }
    component Pill: M.LengthPill {
        required property var modelData
        property bool shown: true
        readonly property bool isName: modelData.item.kind==="name"
        objectName: modelData.item.kind==="" || !shown ? "" : "stringLabel-"+modelData.item.kind+"-"+modelData.item.run
        // The camera is a scene transform. Include it when aligning the fixed-size inverter pills.
        readonly property bool alignToPixels: shown && modelData.item.kind === "inverter"
        x: alignToPixels ? M.ControlMetrics.pixelSnap(
                root.planOrigin.x + plan.annotationCamera.x + parent.x * root.follow, -width/2, root.dpr) : -width/2
        y: alignToPixels ? M.ControlMetrics.pixelSnap(
                root.planOrigin.y + plan.annotationCamera.y + parent.y * root.follow, -height/2, root.dpr) : -height/2
        width:modelData.width; height:modelData.height
        direction: modelData.disc ? 0 : modelData.direction
        ground: backend.planColors.label_bg; ink: backend.planColors.label_fg
        value: modelData.item.text; whole: !modelData.disc
        badgeShown: isName; badgeFill: modelData.item.colour || "transparent"; badgeLine: backend.planColors.label_fg
        end: modelData.symbol
        // No MouseArea: a label lies over the modules and the click belongs to the module under it, as in the
        // Widgets plan (06/11/2026). The string is chosen from the Plant panel or by clicking its modules.
    }
    Item {
        transform: Scale { xScale: root.follow; yScale: root.follow }
        Repeater { model: backend.stringPills; delegate: PillAnchor { required property int index; shown: root.pillShown[index]===true } }
        Repeater { model: root.draftBoxes; delegate: PillAnchor {} }
    }

    // far: the name of the string under the pointer (its disc), in a pill that follows the pointer (R496 a)
    HoverHandler { id: hover; enabled: root.level==="far" }
    readonly property var hovered: {
        if(!hover.hovered || level!=="far") return null
        var p=hover.point.position,best=null,bestD=14*14
        for(var i=0;i<boxes.length;++i) {
            var b=boxes[i]
            if(!b.disc) continue
            var dx=(b.x+b.width/2)*root.follow-p.x,dy=(b.y+b.height/2)*root.follow-p.y
            if(dx*dx+dy*dy<bestD) { bestD=dx*dx+dy*dy; best=b }
        }
        return best
    }
    M.LengthPill {
        id: hoverPill
        visible: root.hovered!==null
        objectName: "stringLabel-hover"
        x: root.hovered ? (root.hovered.x+root.hovered.width/2)*root.follow+root.hovered.width/2+Theme.space.S : 0
        y: root.hovered ? (root.hovered.y+root.hovered.height/2)*root.follow-height/2 : 0
        z: 3
        ground: backend.planColors.label_bg; ink: backend.planColors.label_fg
        value: root.hovered ? root.hovered.item.text : ""
        badgeShown: true; badgeFill: root.hovered ? root.hovered.item.colour : "transparent"
        badgeLine: backend.planColors.label_fg
        end: root.disc
        PlanSymbol { visible: root.hovered!==null; size: hoverPill.end; round: true; x: hoverPill.endX; y: (hoverPill.height-height)/2
            name: root.stateSign(root.hovered ? root.hovered.item.state : "")
            shapes: backend.statusSymbols }
    }
}
