Shader "Ship/Dust" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) }
SubShader { Tags{"Queue"="Transparent+30" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One One Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Ship.cginc"
struct v2f { float4 pos:SV_POSITION; float2 q:TEXCOORD0; float3 c:TEXCOORD1; };
// ice specks streaming past; far ones stretch into short streaks. Position is the home point in a unit box
v2f vert(appdata_full v, float4 u1:TEXCOORD1) {
    v2f o; Knobs k = GetKnobs(); float t = ATIME, sd = u1.y; bool lng = u1.w > .55; float3 box = lng ? float3(90, 46, 150) : float3(22, 11, 30), cen = lng ? float3(0, 8, 30) : float3(0, 3.2, 4); float sp = (lng ? 26 : 1.3) * k.speed; float3 h = v.vertex.xyz; h.z -= t * sp / box.z * (.8 + .4 * sd); h.xy += .01 * float2(sin(t * .2 + sd * 50), cos(t * .17 + sd * 70)); h = frac(h + .5) - .5; float3 e = smoothstep(.5, .42, abs(h)); float3 p = cen + h * box;
    float clear = lng ? smoothstep(7, 11, length(p.xy - float2(0, 1.5))) : smoothstep(.8, 1.8, length(p.xz)) * (1 - .8 * step(0, p.z) * smoothstep(1.8, .8, abs(p.x))); float3 vd = _WorldSpaceCameraPos - p; float d = length(vd); vd /= d; float px = 2 * d / (UNITY_MATRIX_P._m11 * _ScreenParams.y), w = u1.x * (lng ? 3.5 : 1), r = max(w, px * .8), cov = saturate(w * w / (r * r) * 1.6); float L = lng ? .45 * k.speed * (.5 + sd) + r : r; float3 ax = float3(0, 0, 1), sd2 = normalize(cross(ax, vd) + 1e-5); if (!lng) { ax = UNITY_MATRIX_V[1].xyz; sd2 = UNITY_MATRIX_V[0].xyz; } p += ax * v.texcoord.y * L + sd2 * v.texcoord.x * r;
    o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.q = v.texcoord; float tw = .4 + .6 * pow(.5 + .5 * sin(t * (1 + 3 * sd) + sd * 90), 2); o.c = lerp(float3(1, .93, .82), float3(.72, .86, 1.), u1.z) * e.x * e.y * e.z * clear * cov * tw * (lng ? .35 : .42) * (1 + 1.6 * HIGHS * k.music) * k.bright * smoothstep(.3, 1, d); return o; }
float4 frag(v2f i):SV_Target { return float4(i.c * pow(saturate(1 - dot(i.q, i.q)), 1.6), 0); }
ENDCG } } }
