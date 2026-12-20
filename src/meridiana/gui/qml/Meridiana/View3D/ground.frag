VARYING vec3 sectionPos;
VARYING vec4 sectionColour;
void MAIN()
{
    if (clipActive && (any(lessThan(sectionPos, clipLow)) || any(greaterThan(sectionPos, clipHigh))))
        discard;
    vec3 world = (toWorld * vec4(sectionPos, 1.0)).xyz;
    vec2 uv = (world.xz - footprint.xy) / footprint.zw;
    vec2 edge = min(uv, 1.0 - uv);
    vec2 rim = 1.0 - abs(world.xz - lawn.xy) / lawn.z;
    float fade = smoothstep(0.0, 0.12, min(min(edge.x, edge.y), min(rim.x, rim.y)));
    vec4 pixel = texture(aerial, uv);
    vec3 colour = mix(pow(pixel.rgb, vec3(2.2)), veil.rgb, 0.14);
    BASE_COLOR = vec4(mix(tint.rgb, colour, pixel.a * fade), 1.0);
    METALNESS = metal;
    ROUGHNESS = rough;
}
