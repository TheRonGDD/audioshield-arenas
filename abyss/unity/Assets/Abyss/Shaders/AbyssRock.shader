Shader "Abyss/Rock" { Properties { _MainTex("a",2D)="gray"{} _BumpMap("n",2D)="bump"{} _Sand("sand",2D)="gray"{} _Mode2("0 rock 1 bone 2 vent 3 shell",Float)=0 _LampShadow("s",2D)="white"{} }
SubShader { Tags{"RenderType"="Opaque"} Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
sampler2D _MainTex,_BumpMap,_Sand; float _Mode2;
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 t:TEXCOORD2; float2 uv:TEXCOORD3; float4 c:TEXCOORD4; };
v2f vert(appdata_full v) { v2f o; o.wp = v.vertex.xyz; o.pos = UnityObjectToClipPos(v.vertex); o.n = v.normal; o.t = v.tangent; o.uv = v.texcoord; o.c = v.color; return o; }
float4 frag(v2f i):SV_Target { Knobs k = GetKnobs(); float3 n0 = normalize(i.n), n = n0, p = i.wp, alb; float rough = .78, ao = max(i.c.r, .30); float3 em = 0; float nz = VN(p * 2.1);
    float3 sand = Lin(tex2D(_Sand, p.xz / 1.9).rgb); sand = lerp(sand, dot(sand, .333), .45) * float3(1.2, 1.12, 1.0);
    if (_Mode2 < .5 || _Mode2 > 2.5) { float3 t = normalize(i.t.xyz), b = cross(n0, t) * i.t.w; float3 m = UnpackNormal(tex2D(_BumpMap, i.uv)); n = normalize(t * m.x + b * m.y + n0 * m.z); alb = Lin(tex2D(_MainTex, i.uv).rgb);
        if (_Mode2 < .5) { float g = dot(alb, .333); alb = lerp(alb, g, .62) * lerp(float3(.80, .92, .94), float3(1.02, .95, .86), i.c.g) * .85; if (i.c.b < -50) n = normalize(n0 * .8 + (TriN(_BumpMap, p / 9, n0, .8) - n0)); }
        else rough = .42; }
    else if (_Mode2 < 1.5) { alb = lerp(float3(.50, .47, .38), float3(.27, .26, .19), nz) * (.7 + .5 * VN(p * float3(23, 5, 23))); n = TriN(_BumpMap, p / .9, n0, .55); alb = lerp(alb, float3(.10, .13, .09), smoothstep(.55, .85, VN(p * 4.7 + 9)) * .7); rough = .66; }
    else { alb = lerp(float3(.075, .070, .066), float3(.34, .25, .13), smoothstep(.45, .8, VN(p * 3.3))) ; alb = lerp(alb, float3(.42, .40, .36), smoothstep(.6, .85, VN(p * 6.1 + 3)) * .6); n = TriN(_BumpMap, p / 1.1, n0, 1.6); rough = .82; em = float3(.55, .13, .02) * pow(i.c.g, 3) * .10 * (.7 + .6 * nz) * (1 + _Intensity); }
    float dust = _Mode2 > 2.5 ? 0 : smoothstep(.45, .92, n.y + .5 * (nz - .5)) * (_Mode2 > .5 ? .55 : .72); if (i.c.b > -50) dust = max(dust, (1 - smoothstep(0, .10, p.y - i.c.b + .06 * (nz - .5))) * (_Mode2 < .5));
    alb = lerp(alb, sand, dust); n = normalize(lerp(n, n0, dust * .5)); rough = lerp(rough, .92, dust);
    float slime = smoothstep(.52, .78, VN(p * .9 + 20)) * (1 - dust); alb = lerp(alb, alb * float3(.55, .72, .58), slime * .6);
    return float4(Encode(Shade(alb, n, rough, 0, ao, p, k, em, 12), i.pos.xy), 1); }
ENDCG } } }
