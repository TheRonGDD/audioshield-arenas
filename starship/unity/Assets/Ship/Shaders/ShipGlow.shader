Shader "Ship/Glow" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) }
SubShader { Tags{"Queue"="Transparent+20" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One One Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Ship.cginc"
struct v2f { float4 pos:SV_POSITION; float2 q:TEXCOORD0; float4 c:TEXCOORD1; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) {
    v2f o; Knobs k = GetKnobs(); float t = ATIME, kind = floor(u2.w), ph = frac(u2.w), r = u1.w, I = .5, sharp = 0; float3 p = v.vertex.xyz; float b = BASS * k.music;
    if (kind == 0) I = .32; else if (kind == 1) { I = 1.7 * pow(saturate(sin(t * 3.1 + ph * 6.2831853)), 12) + .05; } else if (kind == 2) { I = .42 + .75 * b; r *= .85 + .4 * b; sharp = 1; } else if (kind == 3) I = .35 + .7 * MIDS * k.music; else if (kind == 4) { p += DroneOff(ph, t); I = .22 + .4 * b; } else { float3 P; float3x3 R; Fly(kind - 6, ph, t, P, R); p = P + mul(R, p); I = 1.3 + 1.2 * b; sharp = 1; }
    float3 e = _WorldSpaceCameraPos - p; float d = length(e); e /= d; p += e * min(r * .30, d * .3); float px = 2 * d / (UNITY_MATRIX_P._m11 * _ScreenParams.y); float r2 = max(r, px * 2.2); I *= min(1, r * r / (r2 * r2) * 1.5); float3 up = UNITY_MATRIX_V[1].xyz, rt = normalize(cross(up, e)); up = cross(e, rt); p += (rt * v.texcoord.x + up * v.texcoord.y) * r2; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.q = v.texcoord; o.c = float4(u1.rgb * I * k.bright * smoothstep(.25, 1.2, d), sharp); return o; }
float4 frag(v2f i):SV_Target { float r = length(i.q); clip(1 - r); float g = exp(-r * r * 9) * .8 + .055 / (r * r * 22 + .055) * .55; g *= smoothstep(1, .45, r); g += i.c.a * exp(-abs(i.q.y) * 60) * smoothstep(1, 0, abs(i.q.x)) * .30; return float4(saturate(i.c.rgb * g + dot(i.c.rgb, .3) * pow(g, 4) * .5), 0); }
ENDCG } } }
