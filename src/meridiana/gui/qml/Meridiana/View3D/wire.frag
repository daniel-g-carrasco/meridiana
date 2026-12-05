// The string's colour (wire.vert: darkened with the sun map off), unlit: neither the sun nor a shadow makes it fade
// (R730, R776).
VARYING vec4 wireColor;
void MAIN()
{
    FRAGCOLOR = wireColor;
}
