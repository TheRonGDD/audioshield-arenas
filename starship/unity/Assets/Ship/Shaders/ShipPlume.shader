Shader "Ship/Plume" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) }
SubShader { Tags{"Queue"="Transparent+10" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One One Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Ship.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float2 uv:TEXCOORD2; float4 a:TEXCOORD3; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) { v2f o; Knobs k = GetKnobs(); float b = BASS * k.music, t = ATIME; float3 p = v.vertex.xyz, l = p - u1.xyz; l.z *= .72 + .55 * b + .03 * sin(t * 21 + u2.w * 30); l.xy *= 1 + .05 * sin(l.z * .35 + t * 12); p = u1.xyz + l; o.wp = p; o.n = v.normal; o.uv = v.texcoord; o.a = float4(b, u2.z, -l.z / u2.y, k.bright); o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); return o; }
float4 frag(v2f i):SV_Target { float3 V = normalize(_WorldSpaceCameraPos - i.wp), n = normalize(i.n); float nv = abs(dot(n, V)), f = i.a.z, t = ATIME; float fl = VN(float3(i.uv.x * 12, f * 14 - t * 9, t * 2)); float core = i.a.y < .8 ? 1 : 0; float g = pow(nv, core ? 1.3 : 2.4) * pow(saturate(1 - f), 1.7) * (.55 + .7 * fl) * (.45 + 1.2 * i.a.x); g *= 1 + .5 * pow(.5 + .5 * sin(f * 60 - t * 3), 6) * core; float3 c = lerp(float3(.05, .30, 1.), core ? float3(.70, .93, 1.) : float3(.16, .50, 1.), saturate(1 - f * 1.8)); return float4(saturate(c * g * (core ? .55 : .42) * i.a.w), 0); }
ENDCG } } }
