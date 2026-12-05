VARYING vec3 sectionPos;
VARYING vec4 sectionColour;
void MAIN()
{
    sectionPos = (clipTransform * (MODEL_MATRIX * vec4(VERTEX, 1.0))).xyz;
    sectionColour = vertexColours ? COLOR : vec4(1.0);
    POSITION = MODELVIEWPROJECTION_MATRIX * vec4(VERTEX, 1.0);
}
