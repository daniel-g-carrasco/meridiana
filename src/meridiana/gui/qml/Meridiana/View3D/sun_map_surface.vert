VARYING vec2 mapUv;
VARYING vec3 sectionPos;
void MAIN()
{
    mapUv = UV0;
    sectionPos = (clipTransform * (MODEL_MATRIX * vec4(VERTEX, 1.0))).xyz;
    POSITION = MODELVIEWPROJECTION_MATRIX * vec4(VERTEX, 1.0);
}
