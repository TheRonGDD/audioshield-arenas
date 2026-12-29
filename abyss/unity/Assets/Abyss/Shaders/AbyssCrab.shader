Shader "Abyss/Crab" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} _Height("h",2D)="black"{} _BumpMap("n",2D)="bump"{} }
SubShader { Tags{"RenderType"="Opaque"} Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
sampler2D _Height,_BumpMap; float Gy(float2 p) { return tex2Dlod(_Height, float4(p / 48 + .5, 0, 0)).r; }
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 a:TEXCOORD2; float3 lp:TEXCOORD3; float3 beam:TEXCOORD4; };
float Walk(float t, float sd, out float go) { float q = t * (.10 + .05 * sd) + sd * 31; float n = floor(q), f = saturate((frac(q) - .12) / .55); go = f * f * (3 - 2 * f); return lerp(H1(n + sd * 77), H1(n + 1 + sd * 77), go) - .5; }
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) { v2f o; float t = ATIME, scl = floor(u2.w) / 10, sd = frac(u2.w); float3 l = v.vertex.xyz, n = v.normal; o.lp = l; float go, g2, bass = BASS, mid = MIDS, hi = HIGHS;
    float s = Walk(t, sd, go) * 1.5, s2 = Walk(t + .05, sd, g2) * 1.5; float moving = saturate(abs(s2 - s) / .05 * 6); float yaw = u2.z + .55 * sin(t * .11 + sd * 20) + .10 * sin(t * .9 + sd * 9) * moving; float ph = s / (.19 * scl) * 6.283;
    if (u1.x > -.5) { float k = u1.x, T = u1.y; float p = ph * 1.0 + fmod(k, 2) * 3.1416 + k * .35 + (u1.z < 0 ? 1.57 : 0); float w = T * T; l.x += .034 * cos(p) * w * moving; l.y += .040 * max(0, sin(p)) * w * moving; l.y += .006 * bass * sin(T * 3.14); }        // legs step in alternating pairs, tied to distance walked
    else l.y += .004 * sin(ph * 2) * moving;
    if (u1.x < -1.5) { float a = -(.18 + .75 * mid * (sd > .5 ? .5 + .5 * sin(t * 2.2 + sd * 30 + (u1.z > 0 ? 0 : 3.14)) : .6) ) * saturate(u1.y * 1.6); float3 b = float3(u1.z * .07, .10, .052), r = l - b; float c = cos(a), q = sin(a); r.yz = float2(c * r.y - q * r.z, q * r.y + c * r.z); n.yz = float2(c * n.y - q * n.z, q * n.y + c * n.z); if (u1.w > .5) r.y += .020 * hi * (u1.y - .6) * 2.5; l = b + r; }          // claws lift with the mids, pincers click with the highs
    float dip = -.022 * bass * (1 - (u1.x > -.5 ? smoothstep(.15, .7, u1.y) : 0)); l.y += dip;
    float c = cos(yaw), q = sin(yaw); float3 X = float3(c, 0, -q), Z = float3(q, 0, c); float2 h = u2.xy + X.xz * s; float e = .12 * scl; float3 N = normalize(float3(Gy(h - float2(e, 0)) - Gy(h + float2(e, 0)), 2 * e, Gy(h - float2(0, e)) - Gy(h + float2(0, e)))); float3 Xt = normalize(X - N * dot(X, N)), Zt = cross(Xt, N);
    l *= scl; o.wp = float3(h.x, Gy(h) + .002, h.y) + Xt * l.x + N * l.y + Zt * l.z; o.n = Xt * n.x + N * n.y + Zt * n.z; o.pos = mul(UNITY_MATRIX_VP, float4(o.wp, 1)); o.a = float4(v.color.r, v.color.g, sd, u1.y);
    Knobs k = GetKnobs(); float3 rd = o.wp - _WorldSpaceCameraPos; float d = length(rd); o.beam = Beam(_WorldSpaceCameraPos, rd / d, d, k, 8); return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 n = normalize(i.n), p = i.lp; float sp = VN(p * 95), s2 = VN(p * 31 + i.a.z * 9); float3 base = lerp(float3(.42, .085, .035), float3(.46, .22, .10), i.a.z); float3 alb = lerp(base, base * .35, smoothstep(.45, .8, s2)); alb = lerp(alb, float3(.62, .42, .28), smoothstep(.62, .85, sp) * .55);
    float under = smoothstep(.2, -.6, n.y); alb = lerp(alb, float3(.55, .40, .28), under * .6); if (i.a.y > .95) alb = lerp(alb, float3(.09, .05, .04), smoothstep(.78, .95, i.a.w)); float rough = .38 + .25 * sp; if (i.a.x > .5) { alb = .012; rough = .08; }
    n = normalize(n + (TriN(_BumpMap, p * 5, n, .55) - n) * (i.a.x < .5)); float ao = saturate(.35 + p.y * 7);
    return float4(Encode(Shade(alb, n, rough, 0, ao, i.wp, k, 0, 0) + i.beam, i.pos.xy), 1); }
ENDCG } } }
