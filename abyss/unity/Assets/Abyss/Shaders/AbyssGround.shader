Shader "Abyss/Ground" { Properties { _Sand("sand",2D)="gray"{} _SandN("n",2D)="bump"{} _Rip("ripple",2D)="gray"{} _RipN("n",2D)="bump"{} _Rock("rock",2D)="gray"{} _RockN("n",2D)="bump"{} _Print("print",2D)="black"{} _LampShadow("s",2D)="white"{} }
SubShader { Tags{"RenderType"="Opaque"} Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
sampler2D _Sand,_SandN,_Rip,_RipN,_Rock,_RockN,_Print;
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 c:TEXCOORD2; };
v2f vert(appdata_full v) { v2f o; o.wp = v.vertex.xyz; o.pos = UnityObjectToClipPos(v.vertex); o.n = v.normal; o.c = v.color; return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 n = normalize(i.n), p = i.wp; float d = distance(_WorldSpaceCameraPos, p);
    float2 u = p.xz; float mac = VN(float3(u * .31, 1)) , mic = VN(float3(u * 1.7, 4));
    float3 a = Lin(tex2D(_Sand, u / 1.9).rgb), b = Lin(tex2D(_Rip, u / 2.7 + .3).rgb); float m = smoothstep(.35, .65, mac * .7 + mic * .3); float3 sand = lerp(a, b * 1.05, m); sand = lerp(sand, dot(sand, .333), .45) * float3(1.12, 1.06, .94) * 1.25 * (.80 + .4 * mac);
    float3 na = UnpackNormal(tex2D(_SandN, u / 1.9)), nb = UnpackNormal(tex2D(_RipN, u / 2.7 + .3)); float3 nt = lerp(na, nb, m); float3 ns = normalize(n + float3(nt.x, 0, nt.y) * 1.1);
    float3 rp = p / 5.2; float3 rock = Lin(Tri(_Rock, rp, n)); rock = lerp(rock, dot(rock, .333), .7) * float3(.72, .80, .82) * .8; float3 nr = TriN(_RockN, rp, n, 1.3); nr = normalize(nr + (TriN(_RockN, p / 1.3, n, .6) - n));
    float dust = smoothstep(.55, .9, nr.y + .25 * (mic - .5)); rock = lerp(rock, sand * .9, dust * .75); float r = smoothstep(.25, .75, i.c.g + (dot(rock, .5) - .12) * .8);
    float3 alb = lerp(sand, rock, r); n = normalize(lerp(ns, nr, r)); float ao = i.c.r, rough = lerp(.92, .74, r);
    if (all(abs(u) < .5)) { float4 f = tex2D(_Print, u + .5); float2 fn = (f.xy * 2 - 1); n = normalize(n * (1 - .7 * f.a) + float3(fn.x, (1 - f.a) * 0 + .7 * f.a, fn.y) * 1.25); ao *= lerp(1, f.b, f.a); alb *= lerp(1, .52 + .48 * f.b, f.a * i.c.b); rough = lerp(rough, .72, i.c.b); }
    return float4(Encode(Shade(alb, n, rough, 0, ao, p, k, 0, 14), i.pos.xy), 1); }
ENDCG } } }
