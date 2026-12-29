Shader "Abyss/Snow" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} }
SubShader { Tags{"Queue"="Transparent+10" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One One Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
struct v2f { float4 pos:SV_POSITION; float2 q:TEXCOORD0; float4 c:TEXCOORD1; };
#define BOX float3(15, 9, 17)
v2f vert(appdata_full v, float4 u1:TEXCOORD1) { v2f o; float t = ATIME; Knobs k = GetKnobs(); float sd = u1.y; float3 cen = float3(0, 3.6, 1.5);
    float3 h = v.vertex.xyz + float3(.010 * sin(sd * 40) + .006, -.0042 * (.5 + u1.w), .008 * cos(sd * 31)) * t; h = frac(h + .5) - .5; float3 edge = smoothstep(.5, .42, abs(h)); float3 p = cen + h * BOX; p += .10 * float3(sin(t * .37 + sd * 60 + p.y), .6 * sin(t * .29 + sd * 80), cos(t * .33 + sd * 70 + p.x)) + .03 * BASS * H3(sd * 99);
    float3 rd = p - _WorldSpaceCameraPos; float d = length(rd); float px = 2 * d / (UNITY_MATRIX_P._m11 * _ScreenParams.y); float want = u1.x * .0021, r = max(want, px * .85); float cov = want * want / (r * r); float3 L; float3 li = LampAt(p, k, 0, L); float mu = dot(rd / d, L) * .5 + .5;
    float3 c = li * (.30 + .9 * pow(mu, 4)) * float3(.95, 1, 1) + Ambient(float3(0, 1, 0), k) * 1.5 + .020 * k.lamp * exp(-dot(p.xz, p.xz) / 30) ; c *= exp(-SIG0 * k.haze * d) * cov * edge.x * edge.y * edge.z * smoothstep(.30, .85, d) * (.45 + .55 * u1.z);
    float3 X = UNITY_MATRIX_V[0].xyz, Y = UNITY_MATRIX_V[1].xyz; p += (X * v.texcoord.x + Y * v.texcoord.y) * r * 1.5; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.q = v.texcoord; o.c = float4(c, u1.x > 1.8 ? sd * 50 + 1 : 0); return o; }
float4 frag(v2f i):SV_Target { float r = length(i.q); float a = smoothstep(1, .15, r); if (i.c.a > .5) a *= .45 + .9 * VN(float3(i.q * 2.6, i.c.a)); return float4(pow(max(i.c.rgb * a, 0), .60), 1); }
ENDCG } } }
