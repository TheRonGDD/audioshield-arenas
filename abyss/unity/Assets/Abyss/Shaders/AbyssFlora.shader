Shader "Abyss/Flora" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} }
SubShader { Tags{"RenderType"="Opaque"} Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 u:TEXCOORD2; float4 c:TEXCOORD3; float2 uv:TEXCOORD4; float3 beam:TEXCOORD5; float3 m:TEXCOORD6; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1) { v2f o; float t = ATIME; float3 p = v.vertex.xyz; o.m = float3(BASS, MIDS, HIGHS); float h = u1.x, kd = u1.z; float flex = kd < .4 ? .10 : (kd < .6 ? .13 : (kd < .9 ? .015 : .35)); float3 w = float3(sin(t * .7 + p.x * .5 + u1.y * 5), 0, cos(t * .53 + p.z * .6 + u1.y * 4)) + .35 * float3(sin(t * 1.9 + p.z * 2 + u1.y * 9), 0, cos(t * 1.6 + p.x * 2));
    p += w * flex * h * (kd > .9 ? 1 : h) * (1 + .7 * o.m.x); if (kd > .9) p += v.normal * u1.w * .010 * sin(t * 1.3 + u1.y * 20 + v.vertex.x * 60); o.wp = p; o.n = v.normal; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.u = u1; o.c = v.color; o.uv = v.texcoord;
    Knobs k = GetKnobs(); float3 rd = p - _WorldSpaceCameraPos; float d = length(rd); o.beam = Beam(_WorldSpaceCameraPos, rd / d, d, k, 8); return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 n = normalize(i.n), V = normalize(_WorldSpaceCameraPos - i.wp); if (dot(n, V) < 0) n = -n; float kd = i.u.z, tn = i.c.b; float3 alb, em = 0; float nz = VN(i.wp * 40), ao = saturate(i.c.r * 1.3 + .15), rough = .7;
    float beat = .25 + .9 * (tn < .5 ? i.m.y : i.m.z);
    if (kd < .12) { alb = float3(.62, .60, .52) * (.7 + .4 * nz) * (.82 + .18 * sin(i.uv.y * 95)); }
    else if (kd < .4) { alb = lerp(float3(.52, .03, .025), float3(.60, .10, .05), tn) * (.65 + .5 * sin(i.uv.x * 60) * .5 + .3); rough = .5; }
    else if (kd < .6) { alb = lerp(float3(.34, .09, .07), float3(.40, .30, .14), smoothstep(.3, .8, tn)) * (.7 + .5 * nz); em = lerp(float3(.03, .55, .75), float3(.10, .75, .45), tn) * i.u.w * i.u.w * beat * .28 * (.6 + .4 * sin(ATIME * 1.1 + i.u.y * 40)); }
    else if (kd < .9) { float2 q = abs(frac(i.uv * float2(26, 22)) - .5); float lat = smoothstep(.22, .42, max(q.x, q.y)); alb = lerp(float3(.13, .15, .15), float3(.66, .66, .58), lat); rough = .45; }
    else { alb = lerp(float3(.50, .26, .20), float3(.42, .30, .40), tn) * (.6 + .5 * i.u.w); em = float3(.25, .08, .35) * i.u.w * i.u.w * .035 * beat; }
    return float4(Encode(Shade(alb, n, rough, 0, ao, i.wp, k, em, 0) + i.beam, i.pos.xy), 1); }
ENDCG } } }
