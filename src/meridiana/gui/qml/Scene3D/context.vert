// The true geometry of an imported IFC (r21-ifc-vista): positions only, the normal is made in context.frag.
VARYING vec3 worldPos;
VARYING vec3 sectionPos;
VARYING vec3 toCamera;
void MAIN()
{
    worldPos = (INSTANCE_MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
    sectionPos = (clipTransform * vec4(worldPos, 1.0)).xyz;
    toCamera = CAMERA_POSITION - worldPos;
    POSITION = INSTANCE_MODELVIEWPROJECTION_MATRIX * vec4(VERTEX, 1.0);
    if (rearSectionFace && POSITION.w > 0.0) {
        // A face turned towards the camera wins over a rear face at the same depth. Seen nearly edge-on, a face's
        // depth moves by tenths of a millimetre at a few metres with the rasterizer's sub-pixel rounding of its
        // vertices, on every graphics card: thin IFC layers flickered between materials. The margin follows the size
        // of a pixel at that depth, 1/4096 of the view's half-height (0.85 mm at 6 m with 60 degrees of field), at
        // least 0.2 mm; narrow section frusta bound it in device depth. Clipping and shading use the original position.
        float maxViewDepth = max(0.0002, POSITION.w / abs(PROJECTION_MATRIX[1][1]) / 4096.0);
        const float maxDeviceDepth = 1.0 / 4096.0;
        float depthOffset = -PROJECTION_MATRIX[3].z * maxViewDepth / (POSITION.w + maxViewDepth);
        POSITION.z += min(depthOffset, POSITION.w * maxDeviceDepth);
    }
}
