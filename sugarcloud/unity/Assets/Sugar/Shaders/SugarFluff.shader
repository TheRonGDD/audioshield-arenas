Shader "Sugar/Fluff" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _Env("e",2D)="gray"{} _Fibre("f",2D)="gray"{} }
SubShader { Tags{"Queue"="AlphaTest" "RenderType"="TransparentCutout"} Cull Back AlphaToMask On Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Candy.cginc"
sampler2D _Fibre;
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 a:TEXCOORD2; float4 c:TEXCOORD3; float3 lp:TEXCOORD4; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) {
    v2f o; Knobs k = GetKnobs(); float t = ATIME, mode = floor(u2.w), ph = frac(u2.w), h = u1.w, fl = v.color.a; float3 p = v.vertex.xyz, l = p - u2.xyz, n = v.normal; float bass = BASS * k.dance; o.lp = l / fl;
    float puff = 1; float3 hang = normalize(n + float3(.22 * sin(l.y * 2 / fl * .3 + ph * 9), -.18, .22 * cos(l.x * 2 / fl * .3)) * h); p += hang * fl * h * (1 + .25 * bass);
    if (mode == 1) { float y = max(l.y, 0); p.xz += float2(sin(t * .9 + ph * 44 + u2.x * .3), cos(t * .7 + ph * 31 + u2.z * .3)) * (.035 + .05 * bass) * y * y / (y + .5) * .5; p.y += .02 * y * bass; }
    else if (mode == 5) p += float3(5 * sin(t * .022 + ph * 30), .5 * sin(t * .13 + ph * 11), 3 * cos(t * .019 + ph * 17));
    else if (mode == 6) { float a = frac(t * .075 + ph); float s = (.35 + 3.0 * a) * smoothstep(1, .72, a) * smoothstep(0, .05, a); p = u2.xyz + (p - u2.xyz) * s + float3(1.6 * a * a + .3 * sin(a * 9 + ph * 20) * a, 6.5 * a, .5 * a); }
    o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.wp = p; o.n = n; o.a = float4(u1.rgb, h); o.c = v.color; return o; }
float4 frag(v2f i):SV_Target {
    Knobs k = GetKnobs(); float3 V = normalize(_WorldSpaceCameraPos - i.wp), n = normalize(i.n); float h = i.a.w; float3 q = i.lp * .135 + float3(.03, .05, .02) * h; float3 w = pow(abs(n), 4); w /= w.x + w.y + w.z; float4 f = tex2D(_Fibre, q.zy) * w.x + tex2D(_Fibre, q.xz + .37) * w.y + tex2D(_Fibre, q.xy + .71) * w.z; float f2 = tex2D(_Fibre, q.xy * 2.7 + q.z).b;
    float den = lerp(f.b, f2, .28); float cut = pow(h, .8) * .97; float a = h < .001 ? 1 : saturate((den - cut) / max(fwidth(den) * .9, .05) + .35) * lerp(1, smoothstep(.02, .42, dot(n, V)), saturate(h * 1.6)); clip(a - .04);
    float3 alb = pow(i.a.rgb, 1.7); float back = pow(saturate(dot(-V, SUN) * .5 + .5), 4), rim = pow(1 - saturate(dot(n, V)), 2.2); float dp = lerp(.60, 1.12, h) * lerp(.82, 1.1, den);
    float3 c = alb * i.c.rgb * dp; c += alb * SUNCOL * (.13 * saturate(dot(n, SUN) * .5 + .5) + (.12 + .62 * rim) * back) * (.35 + .65 * h); c += (alb * .5 + .5) * EnvL(n, 6) * rim * .16;
    return float4(Encode(Air(c, i.wp, k), k, i.pos.xy), a); }
ENDCG } } }
