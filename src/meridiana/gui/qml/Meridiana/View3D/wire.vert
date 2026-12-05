// The strings in the 3D (R730): one look at every distance and angle. POSITION is a point of the string, NORMAL its
// unit displacement (across the tube, or across the strip lying on a face). The width is the larger of `pixelWidth`
// pixels at this vertex's own depth and `metreWidth` metres: thin and steady from afar, its real size from near, and
// growing smoothly between. `liftPixels` brings the stroke towards the camera along its own ray, which leaves it where
// it is on screen: the face it lies on never bites it, a solid really in front still covers it.
VARYING vec4 wireColor;
void MAIN()
{
    vec4 clip = MODELVIEWPROJECTION_MATRIX * vec4(VERTEX, 1.0);
    float metres = max(clip.w, 1e-4) * pixelPerW;          // a pixel, in metres, at this depth
    float width = max(pixelWidth * metres, metreWidth);
    vec3 towards = orthoView > 0.5 ? -normalize(CAMERA_DIRECTION) : normalize(CAMERA_POSITION - VERTEX);
    vec3 p = VERTEX + NORMAL * width + towards * (liftPixels * metres);
    POSITION = MODELVIEWPROJECTION_MATRIX * vec4(p, 1.0);
    wireColor = vec4(COLOR.rgb * shade, 1.0);     // R776: darkened with the sun map off, its own colour with it on
}
