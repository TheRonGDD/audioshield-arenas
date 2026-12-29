Shader "Ship/Rock" { Properties { _Env("e",2D)="gray"{} _Wear("w",2D)="gray"{} }
SubShader { Tags{"RenderType"="Opaque"} Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Ship.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float3 l:TEXCOORD2; float3 a:TEXCOORD3; float s:TEXCOORD4; float3 sl:TEXCOORD5; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) {
    v2f o; Knobs k = GetKnobs(); float t = ATIME, a = u1.w, b = u2.w; float3 h = u2.xyz; float z = h.z / 660 + .5 - t * k.speed * (8. / 660) * (.8 + .4 * a); z = frac(z); float e = smoothstep(0, .10, z) * smoothstep(1, .90, z); h.z = (z - .5) * 660; h.x += (h.x < 0 ? -1 : 1) * .60 * (h.z + sqrt(h.z * h.z + 900)) * smoothstep(-20, -10, h.y); /* same route as extras.py: round the orbs */ float3 ax = normalize(float3(H1(a * 91) - .5, H1(b * 57) - .5, H1(a * 33 + b) - .5) + 1e-3); float3x3 R = RotAx(ax, t * (.05 + .22 * b * b) / (.5 + .12 * v.texcoord.x) + a * 40);
    float3 p = h + mul(R, v.vertex.xyz) * e; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.wp = p; o.n = mul(R, v.normal); o.l = v.vertex.xyz + a * 50; o.a = u1.rgb; o.s = v.texcoord.x; o.sl = mul(SUN, R); return o; }
float4 frag(v2f i):SV_Target {
    Knobs k = GetKnobs(); float3 n0 = normalize(i.n), V = normalize(_WorldSpaceCameraPos - i.wp); float f = 1.6 / sqrt(i.s); float3 q = i.l * f; float e = .06, v0 = VN(q * 2) + .5 * VN(q * 4.3) + .25 * VN(q * 9.1); float3 gd = float3(VN((q + float3(e, 0, 0)) * 2) + .5 * VN((q + float3(e, 0, 0)) * 4.3) + .25 * VN((q + float3(e, 0, 0)) * 9.1), VN((q + float3(0, e, 0)) * 2) + .5 * VN((q + float3(0, e, 0)) * 4.3) + .25 * VN((q + float3(0, e, 0)) * 9.1), VN((q + float3(0, 0, e)) * 2) + .5 * VN((q + float3(0, 0, e)) * 4.3) + .25 * VN((q + float3(0, 0, e)) * 9.1)) - v0; float bump = dot(gd, i.sl) / e * .22;
    float ice = smoothstep(.75, 1.05, v0); float3 alb = i.a * i.a * lerp(.55, 1.15, ice); float nl = saturate(dot(n0, SUN) - bump * saturate(dot(n0, SUN) * 3 + .4)); float3 c = alb * (SUNCOL * nl * smoothstep(-.05, .12, dot(n0, SUN)) + EnvL(n0, 7) * 1.1 + .004); float3 h = normalize(V + SUN); c += SUNCOL * pow(saturate(dot(n0, h)), 40) * ice * .35 * nl; c += alb * SUNCOL * pow(saturate(dot(-V, SUN)), 4) * pow(1 - saturate(dot(n0, V)), 3) * .8;
    return float4(Encode(c * .55, k, i.pos.xy), 1); }
ENDCG } } }
