Shader "Sugar/Gummy" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _Env("e",2D)="gray"{} _Crumb("c",2D)="gray"{} }
SubShader { Tags{"RenderType"="Opaque"} Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Candy.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float3 col:TEXCOORD2; float4 c:TEXCOORD3; float3 lp:TEXCOORD4; nointerpolation float2 m:TEXCOORD5; float gy:TEXCOORD6; };
// l: bear-local position (feet at 0, facing +z), H: height, arm: signed arm weight
void Dance(inout float3 l, inout float3 n, float H, float arm, float mode, float ph, float t, float bass, float mids, float e) {
    float y = l.y / H, s = sign(arm), w = abs(arm), b = t * 6.2831853 * .95 + ph * 6.28, sw = sin(b * .5);
    float up = mode == 2 ? (s > 0 ? .9 * sin(b) * (.35 + e) + .25 : -.35 + .3 * sin(b * .5)) : mode == 0 ? -.35 + 1.15 * bass : mode == 5 ? .25 + .35 * sin(b * .5 + s) : .35 * sin(b * .5 + s * 1.2) * (.4 + e) + .55 * mids;
    float3 sh = float3(.19 * s, .53, .04) * H; float3x3 R = RotAx(float3(0, 0, 1), up * s * w); l = lerp(l, sh + mul(R, l - sh), w); n = normalize(lerp(n, mul(R, n), w));
    float sq = mode == 5 ? .03 * bass : .055 * sin(b) * (.3 + e) + .13 * bass; l.y *= 1 + sq; l.xz *= 1 - sq * .5;                                         // squash and stretch, keeping volume
    float bend = (mode == 1 ? .30 : mode == 4 ? .14 : .08) * sw * (.35 + e); R = RotAx(float3(0, 0, 1), bend * y); l = mul(R, l); n = mul(R, n);
    if (mode == 4) l.x += .055 * H * sin(b) * (.3 + e) * sin(3.1416 * saturate(y * 1.25));
    float tw = (mode == 3 ? .85 * sw * (.4 + e) * (.35 + y) : .12 * sw); R = RotAx(float3(0, 1, 0), tw); l = mul(R, l); n = mul(R, n);
    l += n * H * .009 * sin(y * 15 - t * 17 + ph * 9) * (bass + .25 * e);                                                                                 // jelly wobble
    if (mode == 0) l.y += H * .34 * bass; else if (mode < 5) l.y += H * .09 * bass;
}
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) {
    v2f o; Knobs k = GetKnobs(); float t = ATIME, mode = floor(u2.w), ph = frac(u2.w); float3 l = v.vertex.xyz, n = v.normal; o.lp = l; float e = saturate(_Intensity + .5 * MIDS) * k.dance, bass = BASS * k.dance;
    if (mode < 6) Dance(l, n, v.texcoord.x, v.color.a, mode, ph, t, bass, MIDS * k.dance, e); float cy = cos(u1.w), sy = sin(u1.w); l = float3(cy * l.x + sy * l.z, l.y, -sy * l.x + cy * l.z); n = float3(cy * n.x + sy * n.z, n.y, -sy * n.x + cy * n.z);
    if (mode == 5) { float3 off; float3x3 R; Bob(ph, t, off, R); l = mul(R, l) + off; n = mul(R, n); }
    float3 p = u2.xyz + l; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.wp = p; o.n = n; o.col = u1.rgb; o.c = v.color; o.m = float2(mode, v.texcoord.x); o.gy = l.y; return o; }
float4 frag(v2f i):SV_Target {
    Knobs k = GetKnobs(); float3 V = normalize(_WorldSpaceCameraPos - i.wp), n0 = normalize(i.n); bool cry = i.m.x > 8; float3 n = cry ? n0 : TriN(_Crumb, i.lp * (.9 / max(i.m.y, .5)), n0, .10); float nv = saturate(dot(n, V));
    float th = i.c.r * lerp(1.15, .85, nv) * (cry ? 1 : 1 / pow(max(i.m.y, .4), .45)), ao = i.c.g; float3 sg = (1.02 - i.col) * (cry ? 3.2 : 9.5) + .06; float3 T = exp(-sg * th);                                 // what the candy lets through
    float3 rd = normalize(-V * .75 - n * .42); float3 through = EnvL(rd, 3.2) * T; float fw = pow(saturate(dot(-V, SUN)), 5), edge = pow(1 - nv, 2);                       // bent view of the world behind
    float sunIn = saturate(dot(-n, SUN) * .5 + .62); float3 T2 = exp(-sg * (th * .55 + .03)); float3 scat = i.col * i.col * (SUNCOL * (.20 * saturate(dot(n, SUN) * .6 + .4) + .36 * sunIn * T2 + 1.05 * fw * T2) + EnvL(n, 6) * .32);          // light wandering inside it
    float3 bounce = float3(.95, .60, .70) * (.45 + .5 * saturate(-n.y)) * exp(-max(i.gy, 0) / max(i.m.y, .5) * 2.2) * .35; float3 c = (through * .74 + scat + i.col * bounce) * lerp(.38, 1, ao); c += i.col * SUNCOL * edge * T2 * .22 * ao;
    if (cry) c += SUNCOL * pow(saturate(dot(reflect(rd, n0), SUN)), 24) * i.col * .8;
    float ey = smoothstep(.35, .65, i.c.b) * (cry ? 0 : 1); c = lerp(c, float3(.020, .010, .014), ey);
    float r = cry ? .05 : .16; float f = Fres(n, V, .045); c = c * (1 - f) + EnvL(reflect(-V, n), r * 7) * f * lerp(.45, 1, ao) * 1.1; c += SUNCOL * (GGX(n, V, SUN, r) * .085 + GGX(n, V, normalize(float3(-.5, .75, -.45)), .22) * .022) * ao;
    return float4(Encode(Air(c, i.wp, k), k, i.pos.xy), 1); }
ENDCG } } }
