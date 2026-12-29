Shader "Ship/Stars" { Properties { _Rings("r",2D)="gray"{} }
SubShader { Tags{"Queue"="AlphaTest+20" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One One Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Ship.cginc"
sampler2D _Rings;
struct v2f { float4 pos:SV_POSITION; float2 q:TEXCOORD0; float3 c:TEXCOORD1; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1) {
    v2f o; Knobs k = GetKnobs(); float3 d = v.vertex.xyz; float b = dot(d, PC), keep = b > 0 && dot(PC, PC) - b * b < 1.004 ? 0 : 1; keep *= step(MOONR * 1.02, length(d - MOON)); float tr = dot(PC, RN) / dot(d, RN); if (tr > 0) { float u = (length(d * tr - PC) - 1.24) / 1.12; if (u > 0 && u < 1) keep *= pow(1 - tex2Dlod(_Rings, float4(u, .5, 0, 0)).a, 3); } keep *= smoothstep(.02, .30, acos(clamp(dot(d, SUN), -1, 1)));
    float px = 2 / (UNITY_MATRIX_P._m11 * _ScreenParams.y); float r = max(px * 1.15, .00075 + .0010 * saturate(u1.w - .3)); float I = min(.0000011 / (r * r), 3.); float4 p = mul(UNITY_MATRIX_VP, float4(_WorldSpaceCameraPos + (d + (UNITY_MATRIX_V[0].xyz * v.texcoord.x + UNITY_MATRIX_V[1].xyz * v.texcoord.y) * r) * 7500, 1)); p.z = max(p.z, p.w * 2e-6); o.pos = keep > .01 ? p : float4(2, 2, 2, 1); o.q = v.texcoord; o.c = u1.rgb * keep * I * 4.5 * k.bright; return o; }
float4 frag(v2f i):SV_Target { float g = pow(saturate(1 - dot(i.q, i.q)), 2.2); float3 c = i.c * g; return float4(pow(saturate(c), .6), 0); }
ENDCG } } }
