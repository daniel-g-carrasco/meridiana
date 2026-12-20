.pragma library
.import "CameraMath.js" as Cam

var MIN_SPAN = 0.05;

function identity() {
    return {axes: [[1, 0, 0], [0, 1, 0], [0, 0, 1]], origin: [0, 0, 0]};
}

function dot(a, b) {
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
}

function local(frame, point) {
    return direction(frame, point.map((v, i) => v - frame.origin[i]));
}

function direction(frame, v) {
    return frame.axes.map(axis => dot(axis, v));
}

function world(frame, point) {
    const a = frame.axes;
    return frame.origin.map((v, i) => v + a[0][i]*point[0] + a[1][i]*point[1] + a[2][i]*point[2]);
}

function centre(limits) {
    return limits.slice(0, 3).map((v, i) => (v + limits[i+3]) / 2);
}

function includes(bounds, p) {
    return p.every((v, i) => v >= bounds[0][i] && v <= bounds[1][i]);
}

function interval(bounds, ray, near, far) {
    const [o, d] = ray;
    for (let i = 0; i < 3; ++i) {
        if (Math.abs(d[i]) < 1e-10) {
            if (o[i] < bounds[0][i] || o[i] > bounds[1][i]) return null;
            continue;
        }
        const a = (bounds[0][i] - o[i]) / d[i], b = (bounds[1][i] - o[i]) / d[i];
        near = Math.max(near, Math.min(a, b));
        far = Math.min(far, Math.max(a, b));
        if (near > far) return null;
    }
    return [near, far];
}

// The extreme forward depths of the box are at its corners. Keep a margin
// for the renderer's single-precision camera and world coordinates.
function depthRange(bounds, position, forward, near, far, extent) {
    let first = 0, last = 0;
    for (let i = 0; i < 3; ++i) {
        const low = bounds[0][i], high = bounds[1][i];
        const a = (low - position[i]) * forward[i];
        const b = (high - position[i]) * forward[i];
        first += Math.min(a, b);
        last += Math.max(a, b);
        extent = Math.max(extent, Math.abs(low), Math.abs(high), Math.abs(position[i]));
    }
    const margin = Math.max(0.005, extent * 1e-6);
    const clippedNear = Math.max(first - margin, near);
    const clippedFar = Math.min(last + margin, far);
    return clippedFar - clippedNear >= 0.01 ? [clippedNear, clippedFar] : [near, far];
}

// Closest point of the sight ray on the line through a face centre parallel
// to its normal. At near axial views the line projects to almost a point.
function along(ray, point, axis) {
    const [o, d] = ray;
    let numerator = 0, denominator = 0;
    for (let i = 0; i < 3; ++i) {
        if (i === axis) continue;
        denominator += d[i] * d[i];
        numerator += (point[i] - o[i]) * d[i];
    }
    if (denominator < 0.01) return null;
    const distance = numerator / denominator;
    return o[axis] + d[axis] * distance - point[axis];
}

function faceCentre(limits, face) {
    const p = centre(limits);
    p[face % 3] = limits[face];
    return p;
}

function corner(limits, bits) {
    return [0, 1, 2].map(i => limits[i + ((bits & (1 << i)) ? 3 : 0)]);
}


// Map the user-facing right-handed IFC basis to the scene basis.
var indices = [0, 2, 1];

function axis(frame, i) {
    return Cam.scale(frame.axes[indices[i]], i === 1 ? -1 : 1);
}

function cross(a, b) {
    return [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]];
}

function valid(v) {
    return v && v.length === 3 && v.every(Number.isFinite);
}

function rotated(frame, limits, rotation, pivot) {
    const axes = frame.axes.map(v => Cam.rotate(rotation, v));
    const offset = world({axes: axes, origin: [0,0,0]}, centre(limits));
    return {axes: axes, origin: Cam.sub(pivot, offset)};
}

function target(state, hit, edgeMode, lock, side, inverted, place) {
    if (!hit) return null;
    const frame = state.frame, limits = state.limits;
    let pivot = world(frame, centre(limits));
    let rotation, angle, face, chosen = side;
    if (edgeMode) {
        if (!hit.edge || hit.edge.length !== 2 || !hit.edge.every(valid)) return null;
        const normal = axis(frame, lock);
        if (chosen < 0 || chosen === lock) chosen = (lock+1)%3;
        const start = axis(frame, chosen);
        const delta = Cam.sub(hit.edge[1], hit.edge[0]);
        const end = Cam.sub(delta, Cam.scale(normal, dot(delta, normal)));
        if (Cam.norm(end) <= 1e-8 * Math.max(1, Cam.norm(delta))) return null;
        angle = Cam.degrees(Math.atan2(dot(normal, cross(start, end)), dot(start, end)));
        // A segment has no preferred direction. Break right-angle ties independently of winding.
        if (angle > 90) angle -= 180;
        if (angle <= -90) angle += 180;
        if (inverted) angle += angle > 0 ? -180 : 180;
        rotation = Cam.axisAngle(normal, angle);
    } else {
        if (!valid(hit.normal) || !valid(hit.point) || Cam.norm(hit.normal) < 1e-10) return null;
        const n = Cam.unit(hit.normal);
        const dots = indices.map((_, i) => dot(axis(frame, i), n));
        const values = dots.map(Math.abs);
        if (chosen < 0) chosen = values.indexOf(Math.max(...values));
        const sign = side < 0 && dots[chosen] < 0 ? -1 : 1;
        const start = Cam.scale(axis(frame, chosen), sign);
        const end = Cam.scale(n, inverted ? -1 : 1);
        const around = cross(start, end);
        angle = Cam.degrees(Math.atan2(Cam.norm(around), dot(start, end)));
        rotation = Cam.axisAngle(Cam.norm(around) < 1e-12 ? axis(frame, (chosen+1)%3) : around, angle);
        const component = indices[chosen];
        face = component + (sign * (chosen === 1 ? -1 : 1) > 0 ? 3 : 0);
        if (place) {
            const i = indices[chosen], half = (limits[i+3] - limits[i]) / 2;
            pivot = Cam.add(pivot, Cam.scale(end, dot(Cam.sub(hit.point, pivot), end) - half));
        }
    }
    return {frame: rotated(frame, limits, rotation, pivot), angle: angle, side: chosen, face: face, hit: hit};
}

function unwrap(delta) {
    return delta > 180 ? delta - 360 : delta < -180 ? delta + 360 : delta;
}

function snapped(raw, step) {
    return Math.sign(raw) * Math.round(Math.abs(raw) / step) * step;
}

// Work in the frozen local plane, not the ellipse's screen angle.
function bearing(ray, centre, frame, i) {
    const normal = axis(frame, i), den = dot(ray[1], normal);
    if (Math.abs(den) < 1e-5) return null;
    const t = dot(Cam.sub(centre, ray[0]), normal) / den;
    const v = Cam.sub(Cam.add(ray[0], Cam.scale(ray[1], t)), centre);
    if (Cam.norm(v) < 1e-9) return null;
    return Cam.degrees(Math.atan2(dot(v, axis(frame,(i+2)%3)), dot(v, axis(frame,(i+1)%3))));
}

function pointOnRing(centre, frame, i, radius, degrees) {
    const theta = Cam.radians(degrees);
    return Cam.add(centre, Cam.add(Cam.scale(axis(frame,(i+1)%3), radius*Math.cos(theta)),
                                   Cam.scale(axis(frame,(i+2)%3), radius*Math.sin(theta))));
}

function distanceToSegment(p, a, b) {
    if (!a || !b) return Infinity;
    const d = Cam.sub(b, a), v = Cam.sub(p, a);
    const t = Cam.clamp(Cam.dot(v, d) / (Cam.dot(d, d) || 1), 0, 1);
    return Cam.norm(Cam.sub(v, Cam.scale(d, t)));
}

// The selected outward normal is camera-local +Z. Roll until screen up
// matches projected world up, falling back to an in-plane box axis at a pole.
function faceView(pose, frame, limits, face, aspect) {
    const normal = Cam.scale(frame.axes[face % 3], face < 3 ? -1 : 1);
    const bearing = Cam.degrees(Math.atan2(-normal[0], normal[2]));
    const elevation = Cam.degrees(Math.asin(Cam.clamp(-normal[1], -1, 1)));
    const state = Cam.copy(pose);
    state.rotation = Cam.look(bearing, elevation);
    // At a pole use local north (-Z), matching the cube's plan view for an unturned box.
    const vertical = Math.abs(normal[1]) < 0.999999 ? [0,1,0]
                   : face % 3 === 1 ? Cam.scale(frame.axes[2], -1) : frame.axes[(face+1)%3];
    const roll = Math.atan2(-dot(vertical, Cam.right(state)), dot(vertical, Cam.up(state)));
    state.rotation = Cam.unit(Cam.qmul(state.rotation, Cam.axisAngle([0,0,1], Cam.degrees(roll))));
    state.ortho = true;
    state.target = world(frame, centre(limits));
    let half = 0;
    for (let i=0; i<8; ++i) {
        const delta = Cam.sub(world(frame, corner(limits, i)), state.target);
        half = Math.max(half, Math.abs(dot(delta, Cam.right(state))) / aspect,
                        Math.abs(dot(delta, Cam.up(state))));
    }
    const distance = 1.15 * half / Math.tan(Cam.radians(state.fov) / 2);
    state.position = Cam.add(state.target, Cam.scale(normal, distance));
    return state;
}
