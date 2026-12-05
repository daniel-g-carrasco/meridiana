VARYING vec3 sectionPos;
VARYING vec3 cellColour;
VARYING vec3 cubePos;
VARYING vec3 sideMetres;
VARYING float pixelMetres;
void MAIN()
{
    sectionPos = (clipTransform * (INSTANCE_MODEL_MATRIX * vec4(VERTEX, 1.0))).xyz;
    cellColour = INSTANCE_COLOR.rgb;
    // R773: for the module's outline, where this point is on the cube (its own -50..50), the cube's sides in metres,
    // and the metres of a logical pixel at this depth (Viewport.wirePixel, as wire.vert reads it)
    cubePos = VERTEX;
    sideMetres = 100.0 * vec3(length(INSTANCE_MODEL_MATRIX[0].xyz), length(INSTANCE_MODEL_MATRIX[1].xyz),
                              length(INSTANCE_MODEL_MATRIX[2].xyz));
    vec4 clip = INSTANCE_MODELVIEWPROJECTION_MATRIX * vec4(VERTEX, 1.0);
    pixelMetres = max(clip.w, 1e-4) * pixelPerW;
    POSITION = clip;
}
