VARYING vec3 sectionPos;
VARYING vec4 sectionColour;
void MAIN()
{
    sectionPos = (clipTransform * (INSTANCE_MODEL_MATRIX * vec4(VERTEX, 1.0))).xyz;
    // The shaded pipeline already multiplies the base colour by INSTANCE_COLOR.
    sectionColour = vertexColours ? COLOR : vec4(1.0);
    POSITION = INSTANCE_MODELVIEWPROJECTION_MATRIX * vec4(VERTEX, 1.0);
}
