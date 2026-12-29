// The game draws orbs beyond about 9 m as flat sprites and forces their colour to full brightness (Particles/Standard Unlit, colour mode "Color"), so a dark green
// orb arrives lime and pops dark. This shell sits 7 m around the eyes, reads the picture behind it, finds that pure lime and darkens it. Shields, hands and near orbs are inside the shell.
// How dark: FAR_GREEN in the Lua file, carried in the alpha of the fog colour (nothing else uses it).
Shader "Sugar/FarOrbs" { Properties { _Test("t",Float)=0 }
SubShader { Tags{"Queue"="AlphaTest+150" "RenderType"="Transparent" "IgnoreProjector"="True"} GrabPass { } Cull Off ZWrite Off ZTest LEqual Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "UnityCG.cginc"
Texture2D<float4> _GrabTexture;
struct v2f { float4 pos:SV_POSITION; float3 d:TEXCOORD0; };
v2f vert(float4 v:POSITION) { v2f o; o.d = normalize(v.xyz); o.pos = mul(UNITY_MATRIX_VP, float4(_WorldSpaceCameraPos + o.d * 7, 1)); return o; }
float4 frag(v2f i):SV_Target {
    float up = smoothstep(.025, .055, i.d.y); clip(up - .004);                    // far orbs are always well above eye level, the green gummy bears are not
    float3 c = _GrabTexture.Load(int3(i.pos.xy, 0)).rgb; const float3 lime = float3(0, 1, .353);
    float m = saturate(min(c.g - c.r, (c.g - c.b) / .647)); float a = m * smoothstep(.2, .42, m) * smoothstep(.66, .88, c.g) * up; clip(a - .004);      // a = how much of this pixel is orb
    float far = unity_FogColor.a > .997 ? .5 : unity_FogColor.a; return float4(saturate(c - a * lime * (1 - far)), 1); }
ENDCG } } }
