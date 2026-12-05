VARYING vec3 sectionPos;
VARYING vec4 sectionColour;
void MAIN()
{
    if (clipActive && (any(lessThan(sectionPos, clipLow)) || any(greaterThan(sectionPos, clipHigh))))
        discard;
    BASE_COLOR = tint * sectionColour;
    BASE_COLOR.a *= alpha;
    METALNESS = metal;
    ROUGHNESS = rough;
}
