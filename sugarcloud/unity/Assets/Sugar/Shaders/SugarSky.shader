Shader "Sugar/Sky" { Properties { _Env("e",2D)="gray"{} _Pano("p",2D)="gray"{} }
SubShader { Tags{"Queue"="AlphaTest+10" "RenderType"="Opaque"} Cull Off ZWrite On Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Candy.cginc"
sampler2D _Pano;
struct v2f { float4 pos:SV_POSITION; float3 d:TEXCOORD0; };
v2f vert(float4 v:POSITION) { v2f o; o.d = normalize(v.xyz); o.pos = mul(UNITY_MATRIX_VP, float4(_WorldSpaceCameraPos + o.d * 8000, 1)); o.pos.z = max(o.pos.z, o.pos.w * 1e-6); /* in front of the game's own sky sphere, which is 20 km out */ return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 d = normalize(i.d); float2 uv = EqUV(d), dx = ddx(uv), dy = ddy(uv); dx.x -= round(dx.x); dy.x -= round(dy.x); float3 c = tex2Dgrad(_Pano, uv, dx, dy).rgb; c = pow(c, 2.2); c *= pow(k.bright, .8); c = pow(saturate(c), .454545); float g = dot(c, float3(.3, .6, .1)); return float4(saturate(g + (c - g) * k.colour) + (frac(52.9829189 * frac(dot(i.pos.xy, float2(.06711056, .00583715)))) - .5) / 255, 1); }
ENDCG } } }
