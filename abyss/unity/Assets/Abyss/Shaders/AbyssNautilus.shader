Shader "Abyss/Nautilus" { Properties { _Plates("plates",2D)="gray"{} _Rust("rust",2D)="gray"{} _RustN("n",2D)="bump"{} _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} }
SubShader { Tags{"RenderType"="Opaque"} Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
sampler2D _Plates,_Rust,_RustN;
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float3 lp:TEXCOORD2; float2 uv:TEXCOORD3; float4 c:TEXCOORD4; float3 ln:TEXCOORD5; };
float3 ToL(float3 v) { return float3(dot(v, SUB_X), dot(v, SUB_Y), dot(v, SUB_Z)); } float3 ToW(float3 v) { return SUB_X * v.x + SUB_Y * v.y + SUB_Z * v.z; }
v2f vert(appdata_full v) { v2f o; float3 l = ToL(v.vertex.xyz - SUB_POS), n = ToL(v.normal); if (v.color.a > .5) { float a = ATIME * 1.15, s = sin(a), c = cos(a); l.xy = float2(c * l.x - s * l.y, s * l.x + c * l.y); n.xy = float2(c * n.x - s * n.y, s * n.x + c * n.y); }
    o.lp = l; o.ln = n; o.wp = SUB_POS + ToW(l) + SubBob(ATIME); o.pos = mul(UNITY_MATRIX_VP, float4(o.wp, 1)); o.n = ToW(n); o.uv = v.texcoord; o.c = v.color; return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 n = normalize(i.n), ln = normalize(i.ln), p = i.lp; float m = i.c.g, ao = saturate(i.c.r * 1.1 + .06); float3 V = normalize(_WorldSpaceCameraPos - i.wp);
    float3 rust = Lin(Tri(_Rust, p / 1.7, ln)); float g = VN(p * 1.3) * .6 + VN(p * 4.9) * .4; float3 em = 0, alb; float rough, metal;
    if (m < .12) { float2 uv = i.uv / float2(4, 2); float4 t = tex2D(_Plates, uv); float2 b = t.xy * 2 - 1; float3 ax = normalize(cross(float3(0, 0, 1), ln) + 1e-5); ln = normalize(ln + (-ax * b.x + float3(0, 0, 1) * b.y) * 1.1); ln = normalize(ln + (TriN(_RustN, p / 1.7, ln, .35) - ln));
        float wear = smoothstep(.45, .75, g + (1 - t.b) * .35 - ln.y * .12); alb = lerp(float3(.105, .135, .130) * (.75 + .5 * t.a), rust * 1.05, wear); alb *= lerp(.35, 1, t.b); metal = .55 * (1 - wear); rough = lerp(.40, .82, wear); }
    else if (m < .37) { float pat = smoothstep(.42, .72, g + (1 - ao) * .4); alb = lerp(float3(.62, .40, .16), float3(.10, .27, .21), pat * .75); metal = lerp(.95, .15, pat); rough = lerp(.30, .75, pat); ln = TriN(_RustN, p / .8, ln, .25); }
    else if (m < .62) { alb = lerp(float3(.075, .082, .085), rust * .8, smoothstep(.4, .7, g)); metal = .6; rough = .58; ln = TriN(_RustN, p / .9, ln, .4); }
    else if (m < .87) { float r = length(i.uv); float3 R = refract(-V, n, .75); float fl = .82 + .18 * VN(p * 3 + ATIME * .25); float room = .55 + .45 * VN(p * 2.2 + R * 1.6); float mull = 1; em = lerp(float3(1.0, .50, .15), float3(1.0, .72, .36), saturate(1 - r)) * room * fl * mull * .62 * (1 - .55 * r * r) * (1 + .25 * MIDS); alb = .02; metal = 0; rough = .08; ao = 1; }
    else { float f = saturate(dot(V, LAMP_DIR)); em = float3(1, .93, .78) * (1.2 + 22 * pow(f, 6)) * k.lamp; alb = .02; metal = 0; rough = .1; ao = 1; }
    n = normalize(ToW(ln)); ao *= lerp(1, .7, saturate(-n.y)); em += alb * float3(.03, .04, .045) * saturate(.4 - n.y) * k.lamp;       // glow returning from the lit seabed
    return float4(Encode(Shade(alb, n, rough, metal, ao, i.wp, k, em, 12), i.pos.xy), 1); }
ENDCG } } }
