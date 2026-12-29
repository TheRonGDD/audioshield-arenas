Shader "Abyss/Smoke" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} }
SubShader { Tags{"Queue"="Transparent-10" "RenderType"="Transparent"} Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
struct v2f { float4 pos:SV_POSITION; float2 q:TEXCOORD0; float4 a:TEXCOORD1; float3 wp:TEXCOORD2; float3 li:TEXCOORD3; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1) { v2f o; float t = ATIME; Knobs k = GetKnobs(); float age = frac(u1.x + t * .085); float3 p = v.vertex.xyz; p.y += age * 6.5 * (1 - .25 * age); p.x += .9 * age * age + .28 * sin(t * .8 + age * 9 + u1.y * 6) * age; p.z += .30 * cos(t * .7 + age * 8 + u1.y * 5) * age; float r = u1.z * (.32 + 2.2 * age); float3 L; o.li = LampAt(p, k, 0, L) * .35 + Ambient(float3(0, 1, 0), k);
    float a = u1.y * 6.28 + t * .15 * (u1.w - .5), c = cos(a), s = sin(a); float2 q = v.texcoord.xy; q = float2(c * q.x - s * q.y, s * q.x + c * q.y); p += (UNITY_MATRIX_V[0].xyz * q.x + UNITY_MATRIX_V[1].xyz * q.y) * r; o.wp = p; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.q = v.texcoord; o.a = float4(age, u1.y, smoothstep(0, .06, age) * pow(1 - age, 1.6), 0); return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float r = dot(i.q, i.q); float n = VN(float3(i.q * 2.2 + i.a.y * 30, ATIME * .22 + i.a.y * 9)) * .6 + VN(float3(i.q * 5.1 - i.a.y * 20, ATIME * .3)) * .4; float a = saturate((1 - r) * 1.3) * smoothstep(.25, .75, n + .25 * (1 - r)) * i.a.z * .62; float3 c = float3(.05, .052, .055) * i.li; return float4(Encode(Submerge(c, i.wp, k, 5), i.pos.xy), a); }
ENDCG } } }
