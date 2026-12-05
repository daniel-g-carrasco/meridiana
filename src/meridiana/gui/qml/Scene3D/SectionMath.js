.pragma library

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
