Shader "Sugar/Solid" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _Env("e",2D)="gray"{} _Grain("g",2D)="gray"{} _Crumb("c",2D)="gray"{} }
SubShader { Tags{"RenderType"="Opaque"} Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Candy.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float2 uv:TEXCOORD2; nointerpolation float4 m:TEXCOORD3; float4 c:TEXCOORD4; float3 lp:TEXCOORD5; float3 alb:TEXCOORD6; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) {
    v2f o; float t = ATIME, mode = floor(u2.w), ph = frac(u2.w); Knobs k = GetKnobs(); float3 p = v.vertex.xyz, n = v.normal, l = p - u2.xyz; float bass = BASS * k.dance;
    if (mode == 1) { float h = max(l.y, 0); float2 w = float2(sin(t * .9 + ph * 44 + u2.x * .3), cos(t * .7 + ph * 31 + u2.z * .3)) * (.035 + .05 * bass); p.xz += w * h * h / (h + .5); }
    else if (mode == 2) { float a = (.030 + .055 * bass) * sin(t * (.8 + ph * .5) + ph * 40), b = .025 * cos(t * .63 + ph * 21); float3x3 R = mul(RotAx(float3(0, 0, 1), a), RotAx(float3(1, 0, 0), b)); p = u2.xyz + mul(R, l); n = mul(R, n); }
    else if (mode == 3) { p += float3(2.6 * sin(t * .05 + ph * 30), .7 * sin(t * .21 + ph * 17) + .5 * bass, 2.6 * cos(t * .043 + ph * 23)); }
    else if (mode == 4) { float3 off; float3x3 R; Bob(ph, t, off, R); p = u2.xyz + mul(R, l) + off; n = mul(R, n); }
    o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.wp = p; o.n = n; o.uv = v.texcoord; o.m = float4(floor(u1.w + .5), v.color.a, mode, ph); o.c = float4(v.color.rgb, 1); o.lp = l; o.alb = u1.rgb; return o; }
float Stripe(float s, float w) { float f = abs(frac(s) - .5), a = fwidth(s) * .7 + 1e-4; return smoothstep(w - a, w + a, f); }
float4 frag(v2f i, float face:VFACE):SV_Target {
    Knobs k = GetKnobs(); int m = (int)i.m.x; float A = i.m.y; float3 V = normalize(_WorldSpaceCameraPos - i.wp), n0 = normalize(i.n); n0 = dot(n0, V) < -.25 && face < 0 ? -n0 : n0; float3 n = n0, alb = pow(i.alb, 1.9), p = i.lp, em = 0; float rough = .45, f0 = .04, coat = 0, sss = 0, gl = 0, occ = 1;
    [branch] if (m == 1 && A > .5) { float4 c = TriT(_Crumb, p * 2.6, n0); n = TriN(_Crumb, p * 2.6, n0, .20); alb *= .93 + .12 * c.b; rough = .58; occ = .9 + .1 * c.b; sss = .45; }
    else if (m == 1) { float4 c = TriT(_Crumb, p * 1.7, n0); n = TriN(_Crumb, p * 1.7, n0, .85); float toast = saturate(.5 + .9 * (c.a - .5) - .55 * n0.y); alb *= lerp(1.12, A > .5 ? .92 : .52, toast * .8) * (.72 + .45 * c.b); rough = .74; occ = .6 + .4 * c.b; sss = .15; }
    else if (m == 2) { n = TriN(_Crumb, p * .55, n0, .10); alb *= .98 + .05 * VN(p * 3); rough = .27; f0 = .045; sss = .42; if (A > .5) n = normalize(n + .05 * (VN(p * 7) - .5)); }
    else if (m == 3) { float w = Stripe(i.uv.x, .27), w2 = Stripe(i.uv.x * 1 + .5, .455); alb = lerp(alb, float3(.95, .92, .88), max(w, 1 - Stripe(i.uv.x + .5, .035) * 1) * 1); alb = lerp(alb, float3(.95, .92, .88), w); rough = .20; coat = 1; sss = .35; }
    else if (m == 4) { float3 g = TriT(_Grain, p * 2.6, n0).rgb; n = TriN(_Grain, p * 2.6, n0, 1.1); alb = lerp(alb, alb * .35 + .55, .22 + .34 * g.b); rough = .62; sss = .85; gl = 1.4; }
    else if (m == 5) { n = TriN(_Crumb, p * .5, n0, .10); rough = .34; f0 = .05; sss = .10; alb *= 1.15 + .3 * VN(p * 5); }
    else if (m == 6) { float2 q = (abs(n0.y) > .5 ? p.xz : abs(n0.x) > abs(n0.z) ? p.zy : p.xy) * 3.4; float2 f = abs(frac(q) - .5); float r = max(f.x, f.y); float e = smoothstep(.36, .44, r); float3 c = TriT(_Crumb, p * 2, n0).rgb; alb *= lerp(.55, 1.05, e) * (.75 + .4 * c.b); occ = lerp(.55, 1, e); n = TriN(_Crumb, p * 2, n0, .5); rough = .55; }
    else if (m == 7) { float4 c = TriT(_Crumb, p * .85, n0); n = TriN(_Crumb, p * .85, n0, .65); alb *= (.72 + .5 * c.b) * (.85 + .35 * c.a); rough = .66; sss = .1; gl = .25; }
    else if (m == 8) { n = TriN(_Crumb, p * 1.3, n0, .16); rough = .85; sss = .8; }
    else if (m == 9) { float fl = .85 + .15 * VN(float3(ATIME * 3, i.wp.xy)); em = float3(2.2, 1.15, .36) * fl * (.75 + .5 * MIDS); alb = .1; rough = .1; }
    else if (m == 10) { float r = length(i.uv), an = atan2(i.uv.y, i.uv.x) / 6.2831853; float s = A > .5 ? an * 6 + r * .55 : an * 2 + r * 2.6 - .35 * sqrt(r); float a = max(fwidth(r) * 2.6, .02); float f = abs(frac(s) - .5) ; float w = smoothstep(.25 - a, .25 + a, f); w = lerp(w, .5, saturate(a * 2.2 - .5)); alb = lerp(alb, float3(.96, .93, .90), w); n = normalize(n0 + .10 * (f - .25) * float3(i.uv, 0)); rough = .13; coat = 1; sss = .62; }
    else if (m == 11) { rough = .22; coat = .8; sss = .35; }
    else if (m == 12) { float s = i.uv.x * 16; float w = Stripe(s * .5, .25); float3 b = lerp(float3(.96, .90, .82), float3(1, .74, .25), step(.5, frac(i.uv.x * 4))); alb = lerp(alb, b, w); alb *= .82 + .3 * abs(cos(i.uv.x * 6.2831853 * 8)); rough = .6; sss = .95; }
    else if (m == 13) { n = TriN(_Grain, p * 5, n0, .8); alb = lerp(alb, alb * .4 + .5, .25); rough = .6; sss = .8; gl = .7; }
    // baked light already holds sun, soft shadow and colour bounced between sweets; detail normals re-shape its sunny part
    float3 irr = i.c.rgb * occ; float lum = dot(irr, float3(.3, .6, .1)), nl0 = saturate(dot(n0, SUN)); float sunv = smoothstep(.55, 1.35, lum / (.55 + 1.6 * nl0)); irr *= max(.35, 1 + .85 * (dot(n, SUN) - dot(n0, SUN)) * sunv);
    float back = pow(saturate(dot(-V, SUN) * .5 + .5), 3), wrap = saturate(dot(n, SUN) * .5 + .5);
    float3 c = alb * irr + sss * alb * (SUNCOL * (.10 * wrap + .34 * back * (1 - .5 * saturate(dot(n, V)))) + EnvL(-n, 6) * .20) * lerp(.45, 1, sunv);
    float3 R = reflect(-V, n); float fr = Fres(n, V, f0) * (1 - rough * .6); c = c * (1 - fr) + EnvL(R, rough * 6.5) * fr * lerp(.5, 1, saturate(lum)) + SUNCOL * GGX(n, V, SUN, max(rough, .06)) * f0 * 14 * sunv * .25;
    if (coat > 0) { float fc = Fres(n0, V, .04) * coat; c = c * (1 - fc) + EnvL(reflect(-V, n0), .6) * fc + SUNCOL * GGX(n0, V, SUN, .07) * .10 * coat * sunv; }
    if (gl > 0) c += SUNCOL * Glint(p, n0, V, .012) * gl * 1.6 * (.25 + .75 * sunv);
    return float4(Encode(Air(c + em, i.wp, k), k, i.pos.xy), 1); }
ENDCG } } }
