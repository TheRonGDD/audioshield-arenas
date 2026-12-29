Shader "Abyss/LampGlow" { Properties { _LampShadow("s",2D)="white"{} }
SubShader { Tags{"Queue"="Transparent+20" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One One Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
struct v2f { float4 pos:SV_POSITION; float2 q:TEXCOORD0; float3 c:TEXCOORD1; };
v2f vert(appdata_full v) { v2f o; Knobs k = GetKnobs(); float3 p = LAMP_POS + SubBob(ATIME) + LAMP_DIR * .22; float3 rd = p - _WorldSpaceCameraPos; float d = length(rd); float f = saturate(dot(-rd / d, LAMP_DIR)); o.c = float3(1, .90, .70) * (.05 + .55 * pow(f, 10)) * exp(-SIG0 * k.haze * d) * saturate(k.lamp); p += (UNITY_MATRIX_V[0].xyz * v.texcoord.x + UNITY_MATRIX_V[1].xyz * v.texcoord.y) * 2.6; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.q = v.texcoord; return o; }
float4 frag(v2f i):SV_Target { float r = length(i.q); float g = pow(saturate(1 - r), 3) * .5 + exp(-r * r * 60) * .8; return float4(pow(max(i.c * g, 0), .75), 1); }
ENDCG } } }
