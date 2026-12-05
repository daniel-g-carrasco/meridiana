VARYING vec3 sectionPos;
VARYING vec3 cellColour;
VARYING vec3 cubePos;
VARYING vec3 sideMetres;
VARYING float pixelMetres;
void MAIN()
{
    if (clipActive && (any(lessThan(sectionPos, clipLow)) || any(greaterThan(sectionPos, clipHigh))))
        discard;
    // R773: the plan's outline of a module (the theme's module line, outlineWidth logical pixels) along the two large
    // sides of the slab (the third is its thickness); it fades out as the module gets small on screen, from
    // outlineFull down to outlineGone pixels of its shorter side, as on the plan (app/view/plan_levels.py)
    float thin = min(sideMetres.x, min(sideMetres.y, sideMetres.z));
    vec3 large = step(1.5 * thin, sideMetres);
    vec3 fromEdge = mix(vec3(1.0e6), (0.5 - abs(cubePos) / 100.0) * sideMetres, large);
    vec3 sides = mix(vec3(1.0e6), sideMetres, large);
    float edgePixels = min(fromEdge.x, min(fromEdge.y, fromEdge.z)) / pixelMetres;
    float modulePixels = min(sides.x, min(sides.y, sides.z)) / pixelMetres;
    float shown = clamp((modulePixels - outlineGone) / max(outlineFull - outlineGone, 1.0e-3), 0.0, 1.0);
    float line = shown * clamp(outlineWidth + 0.5 - edgePixels, 0.0, 1.0);
    // R770: a lit material, so that Qt's own shadow pass draws the modules' shadows (an unshaded one wrote wrong
    // depths into the shadow map: lighter patches in the shadows on the lawn), but no light reaches it (the
    // functions below are empty): the class's colour (linear, as the instance file keeps it) is the emission, shown as
    // it is, never shaded nor shadowed, and the tone mapping turns it to sRGB
    BASE_COLOR = vec4(0.0, 0.0, 0.0, 1.0);
    EMISSIVE_COLOR = mix(cellColour, lineColour.rgb, line);
    METALNESS = 0.0;
    ROUGHNESS = 1.0;
    SPECULAR_AMOUNT = 0.0;
}
void AMBIENT_LIGHT() {}
void DIRECTIONAL_LIGHT() {}
void SPECULAR_LIGHT() {}
