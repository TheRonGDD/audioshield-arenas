Shader "Sugar/Bubble" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _Env("e",2D)="gray"{} }
SubShader { Tags{"Queue"="Transparent+10" "RenderType"="Transparent"} Cull Off ZWrite Off Blend One OneMinusSrcAlpha Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Candy.cginc"
struct v2f { float4 pos:SV_POSITION; float2 q:TEXCOORD0; float3 wp:TEXCOORD1; float4 a:TEXCOORD2; };
// one mesh holds soap bubbles (u1.w = 0) and floating sugar dust (u1.w = 1): quads whose vertex position is the home point in a unit box
v2f vert(appdata_full v, float4 u1:TEXCOORD1) {
    v2f o; float t = ATIME, sd = u1.y; Knobs k = GetKnobs(); bool dust = u1.w > .5; float3 box = dust ? float3(17, 9, 18) : float3(34, 17, 40), cen = dust ? float3(0, 3.4, 2) : float3(0, 7, 6); float3 h = v.vertex.xyz + float3(.004 * sin(sd * 40) + .004, dust ? -.004 * (.4 + sd) : .013 * (.5 + sd), .004 * cos(sd * 31)) * t; h = frac(h + .5) - .5; float3 e = smoothstep(.5, .43, abs(h)); float3 p = cen + h * box; p += (dust ? .12 : .35) * float3(sin(t * .37 + sd * 60), .7 * sin(t * .43 + sd * 80), cos(t * .33 + sd * 70));
    float3 r0 = p - _WorldSpaceCameraPos; float d = length(r0); float hi = HIGHS, r = u1.x * (dust ? 1 : 1 + .16 * BASS * k.dance), cov = 1; if (dust) { float px = 2 * d / (UNITY_MATRIX_P._m11 * _ScreenParams.y), w = r; r = max(r, px * .9); cov = w * w / (r * r); cov *= .35 + .65 * pow(.5 + .5 * sin(t * (2 + 5 * sd) + sd * 90), 3) + 1.4 * hi; }
    float lane = dust ? 1 : smoothstep(1.2, 2.4, length(p.xz)) * (1 - smoothstep(2.6, 1.6, abs(p.x)) * step(0, p.z) * smoothstep(24, 12, p.z)); p += (UNITY_MATRIX_V[0].xyz * v.texcoord.x + UNITY_MATRIX_V[1].xyz * v.texcoord.y) * r; o.wp = p; o.pos = mul(UNITY_MATRIX_VP, float4(p, 1)); o.q = v.texcoord; o.a = float4(e.x * e.y * e.z * cov * lane * smoothstep(.35, 1, d), sd, dust ? 1 : 0, u1.z); return o; }
float4 frag(v2f i):SV_Target {
    Knobs k = GetKnobs(); float r2 = dot(i.q, i.q); if (i.a.z > .5) { float g = pow(saturate(1 - r2), 2) * i.a.x; float3 c = lerp(float3(1, .86, .62), float3(1, .72, .86), i.a.y) * g * .85 * k.bright; return float4(c, 0); }
    clip(1 - r2); float z = sqrt(1 - r2); float3 V = normalize(_WorldSpaceCameraPos - i.wp), n = normalize(UNITY_MATRIX_V[0].xyz * i.q.x + UNITY_MATRIX_V[1].xyz * i.q.y + V * z); float f = .03 + .75 * pow(1 - z, 2.6); float film = 420 * (1 + .5 * n.y + .35 * sin(i.q.x * 3 + ATIME * .8 + i.a.y * 20)) * sqrt(1 - (1 - z * z) * .56);
    float3 ir = .5 + .5 * cos(6.2831853 * (film * 2.66 / float3(640, 540, 450)) + 3.14159); float3 c = EnvL(reflect(-V, n), 1) * f * lerp(.55, ir * 1.9, .75) + EnvL(reflect(-V, -n), 1.5) * f * .35 * ir; c += ir * f * .30; float sp = GGX(n, V, SUN, .06) * .05 + GGX(-n, V, SUN, .08) * .02; float a = saturate(f * .55); a *= i.a.x; float ed = smoothstep(1, .94, r2);
    return float4(Encode(c + SUNCOL * sp, k, i.pos.xy) * saturate(f * 1.35 + sp) * i.a.x * ed, a * ed); }
ENDCG } } }
