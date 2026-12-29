Shader "Sugar/Ground" { Properties { _Env("e",2D)="gray"{} _Grain("g",2D)="gray"{} _Crumb("c",2D)="gray"{} }
SubShader { Tags{"RenderType"="Opaque"} Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Candy.cginc"
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 c:TEXCOORD2; };
v2f vert(appdata_full v) { v2f o; o.wp = v.vertex.xyz; o.pos = UnityObjectToClipPos(v.vertex); o.n = v.normal; o.c = v.color; return o; }
float4 frag(v2f i):SV_Target {
    Knobs k = GetKnobs(); float3 p = i.wp, n0 = normalize(i.n), V = _WorldSpaceCameraPos - p; float d = length(V); V /= d; float2 q = p.xz; float near = exp(-d * .05);
    float a = VN(float3(q * .045, 1.3)), b = VN(float3(q * .06 + 9, 4.1)), w = VN(float3(q * .35, 2)); float3 alb = lerp(float3(.93, .50, .62), float3(.95, .72, .76), smoothstep(.2, .8, a + .25 * (w - .5))); alb = lerp(alb, float3(.70, .56, .90), smoothstep(.50, .78, b + .2 * (w - .5)) * .75); alb = lerp(alb, float3(.60, .88, .80), smoothstep(.62, .86, VN(float3(q * .05 - 20, 7)) + .15 * (w - .5)) * .75);
    float rp = sin((q.x * .5 + q.y + 1.2 * (VN(float3(q * .4, 0)) - .5) * 2) * 6.2831853 / .55 + 2 * VN(float3(q * 1.1, 5))); float3 n = normalize(n0 + float3(.5, 0, 1) * .10 * rp * near * smoothstep(3.2, 5, length(q)));                                  // wind ripples in the sugar
    float4 g = tex2D(_Grain, q * 1.7), g2 = tex2D(_Grain, q * .31 + .4), cr = tex2D(_Crumb, q * .23); n.xz += ((g.rg - .5) * .9 * near + (g2.rg - .5) * .5 * exp(-d * .02) + (cr.rg - .5) * .28); n = normalize(n); alb *= .90 + .16 * g.b * near + .10 * (g2.b - .5); alb = lerp(alb, .93, .16 * g.b);
    float wet = smoothstep(.75, -.1, i.c.a + .25 * (w - .5)); alb = lerp(alb, alb * float3(.55, .74, .82), wet * .75);
    float3 irr = i.c.rgb; float lum = dot(irr, float3(.3, .6, .1)); float sunv = smoothstep(.5, 1.25, lum / (.55 + 1.6 * saturate(dot(n0, SUN)))); irr *= max(.4, 1 + 1.0 * (dot(n, SUN) - dot(n0, SUN)) * sunv); float back = pow(saturate(dot(-V, SUN) * .5 + .5), 4);
    float3 c = alb * irr + alb * SUNCOL * .10 * back * sunv; float r = lerp(.72, .16, wet); float fr = Fres(n, V, .04) * lerp(.35, 1, wet); c = c * (1 - fr) + EnvL(reflect(-V, n), r * 6) * fr; c += SUNCOL * GGX(n, V, SUN, max(r, .12)) * .05 * sunv + SUNCOL * Glint(p, n0, V, .011) * 2.2 * (1 - wet) * (.2 + .8 * sunv);
    return float4(Encode(Air(c, p, k), k, i.pos.xy), 1); }
ENDCG } } }
