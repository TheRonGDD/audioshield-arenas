Shader "Abyss/Jelly" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} }
SubShader { Tags{"Queue"="Transparent" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One One Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 u:TEXCOORD2; float2 uv:TEXCOORD3; float3 m:TEXCOORD4; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) { v2f o; float t = ATIME, sd = u1.w; o.m = float3(BASS, MIDS, HIGHS); float3 l = v.vertex.xyz; float ph = t * 1.9 + sd * 6.28; float sq = .5 + .5 * sin(ph); sq = sq * sq * .75 + .45 * o.m.x; float R = length(l.xz);
    float3 n = v.normal; if (u1.z < .5) { float e = u1.x * u1.x; l.xz *= 1 - .24 * sq * e; l.y += .16 * sq * (1 - e) - .10 * sq * e; } else { float T = u1.x; float w = T * T; l.xz *= 1 - .24 * sq * (1 - T); l.x += w * .55 * sin(t * .8 - T * 5 + sd * 9 + u1.y * 6.28) + T * .3 * sin(t * .31 + sd * 5); l.z += w * .55 * cos(t * .7 - T * 4.4 + sd * 7 + u1.y * 6.28) + T * .3 * cos(t * .27 + sd * 3); l.y += .12 * sin(ph - T * 2.5) * (1 - T); }
    float a = .22 * sin(t * .23 + sd * 11), c = cos(a), s = sin(a); l.xy = float2(c * l.x - s * l.y, s * l.x + c * l.y); float3 h = u2.xyz + float3(1.3 * sin(t * .09 + sd * 21), .8 * sin(t * .14 + sd * 17) + .14 * sin(ph - .9), 1.3 * cos(t * .08 + sd * 13)); o.wp = h + l * u2.w; o.n = n; o.pos = mul(UNITY_MATRIX_VP, float4(o.wp, 1)); o.u = u1; o.uv = v.texcoord; return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 n = normalize(i.n), rd = i.wp - _WorldSpaceCameraPos; float d = length(rd); rd /= d; float fr = pow(1 - abs(dot(n, rd)), 2.2); float3 hue = lerp(float3(.10, .55, .95), float3(.62, .22, .95), smoothstep(.35, .75, i.u.w)); hue = lerp(hue, float3(.95, .38, .30), smoothstep(.86, .9, i.u.w)); float3 L; float3 lit = LampAt(i.wp, k, 0, L); float g; float3 c;
    if (i.u.z < .5) { float rays = pow(abs(cos(i.uv.x * 50.27)), 22) * smoothstep(.12, .5, i.u.x) * .5; float clover = exp(-pow((i.u.x - .34) * 9, 2)) * (.5 + .5 * cos(i.uv.x * 25.13)); float rim = smoothstep(.86, 1, i.u.x); g = .05 + .55 * fr + rays + .55 * clover + rim * (.7 + 1.6 * i.m.x); }
    else g = (i.u.z < 1.5 ? .42 : .22 + .3 * abs(i.uv.x - .5)) * (1 - .8 * i.u.x) * (1 + 1.2 * i.m.y * sin(i.u.x * 22 - ATIME * 4)); 
    c = hue * g * (.055 + .13 * i.m.x) + lit * hue * g * .05; c *= exp(-SIG0 * k.haze * d); return float4(pow(max(c, 0), .5) * smoothstep(.4, 1.5, d) , 1); }
ENDCG } } }
