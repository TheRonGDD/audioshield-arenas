Shader "Abyss/Sky" { Properties { _LampShadow("s",2D)="white"{} }
SubShader { Tags{"Queue"="AlphaTest" "RenderType"="Opaque"} Cull Off ZWrite On Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
struct v2f { float4 pos:SV_POSITION; float3 d:TEXCOORD0; };
v2f vert(float4 v:POSITION) { v2f o; o.d = normalize(v.xyz); o.pos = mul(UNITY_MATRIX_VP, float4(_WorldSpaceCameraPos + o.d * 140, 1)); return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 d = normalize(i.d); float3 c = WaterColor(d, k); float m = VN(d * 3.1 + ATIME * .012) * .6 + VN(d * 7.3 - ATIME * .02) * .4; c *= .86 + .28 * m; return float4(Encode(c + Beam(_WorldSpaceCameraPos, d, 60, k, 14), i.pos.xy), 1); }
ENDCG } } }
