Shader "Sugar/River" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _Env("e",2D)="gray"{} _Ripple("r",2D)="gray"{} }
SubShader { Tags{"RenderType"="Opaque"} Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Candy.cginc"
sampler2D _Ripple;
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float2 uv:TEXCOORD1; float4 u1:TEXCOORD2; };
v2f vert(appdata_full v, float4 u1:TEXCOORD1) { v2f o; o.wp = v.vertex.xyz; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord; o.u1 = u1; return o; }
float4 frag(v2f i):SV_Target {
    Knobs k = GetKnobs(); float3 p = i.wp, V = _WorldSpaceCameraPos - p; float d = length(V); V /= d; float t = ATIME; float2 fl = normalize(i.u1.xy), q = p.xz; float across = i.uv.y;
    float2 a = tex2D(_Ripple, q * .16 - fl * t * .055).rg - .5, b = tex2D(_Ripple, q * .37 - fl * t * .10 + .3).rg - .5, c0 = tex2D(_Ripple, q.yx * .9 - fl.yx * t * .16).rg - .5; float bass = BASS * k.dance; float2 s = (a * 1.0 + b * .8 + c0.yx * .35 * exp(-d * .05)) * (.30 + .30 * bass); float ring = sin(length(q - float2(-9, 2)) * 2.4 - t * 5) * .02 * bass; float3 n = normalize(float3(s.x + ring, 1, s.y + ring)); n = normalize(lerp(float3(0, 1, 0), n, exp(-d * .012)));
    float dep = max(i.u1.z + (a.x + b.y) * .25, 0); float3 T = exp(-dep * float3(2.9, .62, .42)); float3 bed = float3(.90, .62, .72) * (SUNCOL * .42 + .55) * .8; float3 body = float3(.07, .52, .66) * (SUNCOL * .36 + .50); float sw = tex2D(_Ripple, float2(i.uv.x * .02 - t * .012, across * .45) + a * .25).b; body = lerp(body, float3(.55, .80, .92) * 1.05, smoothstep(.52, .72, sw) * .45);                   // ribbons of cream turning in the syrup
    float3 c = lerp(body, bed, T); c += float3(.10, .5, .55) * pow(saturate(dot(-V, SUN) * .5 + .5), 6) * .35;
    float foam = smoothstep(.34, .02, dep + .16 * sin(i.uv.x * 2.1 + t * .8) * .5 + (b.x - .1) * .5) * smoothstep(-.12, .02, i.u1.z + .06); c = lerp(c, float3(1, .95, .95) * 1.25, foam * .75);
    float f = Fres(n, V, .035); float3 R = reflect(-V, n); R.y = abs(R.y); c = c * (1 - f) + EnvL(R, 1.2) * f; c += SUNCOL * GGX(n, V, SUN, .09) * .10;
    return float4(Encode(Air(c, p, k), k, i.pos.xy), 1); }
ENDCG } } }
