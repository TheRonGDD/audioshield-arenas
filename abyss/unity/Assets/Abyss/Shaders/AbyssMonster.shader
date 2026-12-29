Shader "Abyss/Monster" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} }
SubShader { Tags{"RenderType"="Opaque"} Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float3 u:TEXCOORD2; };
float3 SharkPath(float a) { return float3(60 * sin(a), 10 + 4.5 * sin(1.7 * a + 1), 43 + 13 * sin(2 * a + .4)); }
float3 SerpPath(float a) { return float3(50 * sin(a), 2 + 7 * sin(2.3 * a + .5) + 2 * sin(5.1 * a), 52 + 20 * cos(a)); }
void Frame(float3 f, out float3 r, out float3 u) { r = normalize(cross(float3(0, 1, 0), f)); u = cross(f, r); }
v2f vert(appdata_full v, float4 u1:TEXCOORD1) { v2f o; float t = ATIME, bass = BASS; float3 l = v.vertex.xyz, n = v.normal, p, r, u, f;
    if (u1.x < .5) { float a = t * .058 + 5.2; f = normalize(SharkPath(a + .01) - SharkPath(a - .01)); Frame(f, r, u); float3 f2 = normalize(SharkPath(a + .06) - SharkPath(a + .04)); float bank = clamp(dot(cross(f, f2), float3(0, 1, 0)) * 7, -.6, .6); float3 r0 = r; r = r * cos(bank) - u * sin(bank); u = u * cos(bank) + r0 * sin(bank);
        float q = u1.y; l.x += 1.15 * (q * q * 1.4 + .04) * sin(q * 4.2 - t * 1.75); float yaw = .02 * sin(t * 1.75); l.x += yaw * l.z; p = SharkPath(a) + r * l.x + u * l.y + f * l.z; o.n = r * n.x + u * n.y + f * n.z; }
    else if (u1.x < 1.5) { float a = t * .062 + 2.4 - u1.y * 78 / 41; float3 P = SerpPath(a); f = normalize(SerpPath(a + .012) - SerpPath(a - .012)); Frame(f, r, u); float s = u1.y; float w = 2.6 * smoothstep(.02, .35, s); P += r * w * sin(s * 19 - t * 1.25) + u * .5 * w * cos(s * 13 - t * .9); float fz = l.z + u1.y * 78; l.x += u1.w * .7 * sin(s * 60 - t * 3); p = P + r * l.x + u * l.y + f * fz; o.n = r * n.x + u * n.y + f * n.z; }
    else { float3 P = float3(-23 + 7 * sin(t * .071), 11 + 4 * sin(t * .093 + 1), 38 + 7 * sin(t * .057 + 2)); f = normalize(float3(-.28 + .2 * sin(t * .06), .80, .42 + .12 * sin(t * .083))); Frame(f, r, u); float T = u1.y, k = u1.z; float jet = .5 + .5 * sin(t * .8); 
        if (k > -.5) { float2 d = normalize(l.xy + 1e-4); float am = u1.w > .5 ? 1.5 : 1; float open = (3.2 + 2.6 * sin(t * .37 + k) * .5 + 3.6 * bass) * T * T; l.xy += d * open * am; l.x += am * (2.3 + 1.6 * bass) * T * sin(t * .85 - T * 6.5 + k * 1.9); l.y += am * (2.0 + 1.6 * bass) * T * cos(t * .71 - T * 5.6 + k * 2.7); l.z += 5.5 * T * T * (.6 + .4 * sin(t * .5 + k * 2.1)); }
        else if (k < -1.5) l.y += 1.3 * T * sin(t * 1.3 - l.z * .55); else l.xy *= 1 + .05 * jet * step(0, l.z);
        p = P + r * l.x + u * l.y + f * l.z; o.n = r * n.x + u * n.y + f * n.z; }
    o.wp = p; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.u = float3(u1.xy, v.color.r); return o; }
#define CARRY .62      // below 1 lets the monsters' outlines carry further through the water than anything else
float3 Silhouette(float3 c, float3 wp, Knobs k) { float3 r = wp - _WorldSpaceCameraPos; float d = length(r); r /= d; float3 T = exp(-SIG0 * k.haze * d * CARRY); return c * T + WaterColor(r, k) * (1 - T) + Beam(_WorldSpaceCameraPos, r, d, k, 14); }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 n = normalize(i.n), V = normalize(_WorldSpaceCameraPos - i.wp); float up = saturate(n.y * .5 + .5); float3 c = WaterColor(float3(0, 1, 0), k) * .06 * up * up; if (i.u.z > .95) c += float3(.06, .10, .08) * .5 * saturate(dot(n, V)); return float4(Encode(Silhouette(c, i.wp, k), i.pos.xy), 1); }
ENDCG } } }
