Shader "Hidden/Abyss/LampDepth" {
SubShader { Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "UnityCG.cginc"
#include "AbyssConfig.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; }; v2f vert(float4 v:POSITION) { v2f o; o.wp = mul(unity_ObjectToWorld, v).xyz; o.pos = UnityObjectToClipPos(v); return o; } float4 frag(v2f i):SV_Target { return distance(i.wp, LAMP_POS); }
ENDCG } } }
