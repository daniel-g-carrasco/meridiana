VARYING vec2 mapUv;
VARYING vec3 sectionPos;
void MAIN()
{
    vec4 pixel = texture(picture, mapUv);
    if (pixel.a <= 0.0 || (clipping && (any(lessThan(sectionPos, clipLow)) || any(greaterThan(sectionPos, clipHigh)))))
        discard;
    FRAGCOLOR = pixel;
}
