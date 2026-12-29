Shader "Ship/Sky" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _Neb("n",2D)="black"{} _Planet("p",2D)="gray"{} _Rings("r",2D)="gray"{} _Moon("m",2D)="gray"{} }
SubShader { Tags{"Queue"="AlphaTest+10" "RenderType"="Opaque"} Cull Off ZWrite On Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Ship.cginc"
sampler2D _Neb, _Planet, _Rings, _Moon;
struct v2f { float4 pos:SV_POSITION; float3 d:TEXCOORD0; };
v2f vert(float4 v:POSITION) { v2f o; o.d = normalize(v.xyz); o.pos = mul(UNITY_MATRIX_VP, float4(_WorldSpaceCameraPos + o.d * 8000, 1)); o.pos.z = max(o.pos.z, o.pos.w * 1e-6); /* in front of the game's own sky sphere, which is 20 km out */ return o; }
float4 Eq(sampler2D t, float3 d) { float2 uv = EqUV(d), dx = ddx(uv), dy = ddy(uv); dx.x -= round(dx.x); dy.x -= round(dy.x); return tex2Dgrad(t, uv, dx, dy); }
float4 Ring(float r) { float u = (r - 1.24) / 1.12; float4 c = tex2D(_Rings, float2(u, .5)); c.rgb *= c.rgb; c.a *= step(0, u) * step(u, 1); return c; }
float4 frag(v2f i):SV_Target {
    Knobs k = GetKnobs(); float3 d = normalize(i.d); float t = ATIME; float3 neb = tex2Dlod(_Neb, float4(EqUV(d), 0, 0)).rgb; { float2 uv = EqUV(d), dx = ddx(uv), dy = ddy(uv); dx.x -= round(dx.x); dy.x -= round(dy.x); neb = tex2Dgrad(_Neb, uv, dx, dy).rgb; } float3 c = neb * neb * .045 * k.nebula;
    float sd = dot(d, SUN), sa = acos(clamp(sd, -1, 1));
    // moon
    { float3 e = d - MOON * dot(d, MOON); float r2 = dot(e, e) / (MOONR * MOONR); if (r2 < 1 && dot(d, MOON) > 0) { float3 n = normalize(e / MOONR - d * sqrt(1 - r2)); float3 x = normalize(cross(float3(0, 1, 0), MOON)), y = cross(MOON, x); float4 q = tex2Dgrad(_Moon, EqUV(float3(dot(n, x), dot(n, y), -dot(n, MOON))), ddx(e.xy) / MOONR * .2, ddy(e.xy) / MOONR * .2); n = normalize(n + x * (q.r - .5) * 2 + y * (q.g - .5) * 2); float edge = saturate((1 - sqrt(r2)) / max(fwidth(sqrt(r2)), 1e-4)); c = lerp(c, q.b * q.b * SUNCOL * .55 * saturate(dot(n, SUN)) + .003, edge); } }
    // gas giant
    float b = dot(d, PC), out2 = dot(PC, PC) - b * b, out1 = sqrt(max(out2, 0)); float q = 1 - out2; float cover = saturate((1 - out1) / max(fwidth(out1), 1e-5) + .5) * step(0, b); float tp = b - sqrt(max(q, 0)); float3 P = d * tp - PC, n = normalize(P);
    { float3 lo = float3(dot(n, RE1), dot(n, RN), dot(n, RE2)); float cs = cos(t * .0035), sn = sin(t * .0035); lo.xz = float2(cs * lo.x + sn * lo.z, -sn * lo.x + cs * lo.z); float4 al = Eq(_Planet, lo); float3 a = al.rgb * al.rgb; float nl = dot(n, SUN) - (al.a - .5) * .10 * saturate(1 - abs(dot(n, SUN)) * 1.5), mu = saturate(-dot(n, d)); float s = -dot(P, RN) / dot(SUN, RN); float sh = s > 0 ? Ring(length(P + SUN * s)).a : 0; float lit = smoothstep(-.10, .30, nl) * saturate(nl * .85 + .15);
      float3 pc = a * SUNCOL * .40 * lit * (1 - .8 * sh) * (.35 + .65 * pow(mu, .55)); pc += float3(.95, .32, .10) * a * smoothstep(-.12, .02, nl) * smoothstep(.22, .04, nl) * .35; pc += float3(.35, .55, 1.) * pow(1 - mu, 3) * smoothstep(-.25, .4, nl) * .55;
      float night = smoothstep(.05, -.12, nl); if (night > 0) { float beat = BASS * k.music; float fl = 0; [unroll] for (int j = 0; j < 5; j++) { float sl = floor(t * (1.7 + j * .37) + j * 7.3), f = frac(t * (1.7 + j * .37) + j * 7.3); float3 cc = normalize(float3(H1(sl + j * 13) - .5, (H1(sl * 1.7 + j) - .5) * .9, H1(sl * 2.3 + j * 5) - .5)); cc = normalize(cc - SUN * (dot(cc, SUN) + .35) - normalize(PC) * .45); float g = exp(-pow(length(n - cc) / (.07 + .06 * H1(sl + j)), 2)) * (.35 + 1.3 * al.a * al.a); fl += g * exp(-f * 7) * (.6 + .4 * step(.5, frac(f * 23))) * step(.35, H1(sl * 3.1 + j)); } pc += float3(.55, .62, 1.) * fl * night * (.10 + 2.6 * beat); pc += a * float3(.010, .012, .020) * night; }
      float hal = exp(-max(out1 - 1, 0) / .018) * step(0, b) * smoothstep(-.3, .5, dot(normalize(d * b - PC), SUN)); c += hal * float3(.25, .42, .85) * .55 * (1 - cover); c = lerp(c, pc * .75, cover); }
    // rings
    float dn = dot(d, RN), tr = dot(PC, RN) / (abs(dn) < 1e-5 ? 1e-5 : dn); if (tr > 0) { float3 X = d * tr - PC; float r = length(X); float4 g = Ring(r); bool front = tr < tp || cover < .5; float bb = dot(X, SUN); float sha = bb < 0 ? smoothstep(.97, 1.02, sqrt(max(dot(X, X) - bb * bb, 0))) : 1; float ang = atan2(dot(X, RE1), dot(X, RE2)) + t * .0012; float dist = tr; float rr = tex2Dlod(_Rings, float4((r - 1.24) / 1.12 * 5.3, .5, 0, 0)).r; float gr = 0, fine = saturate(1.35 - dist * .55); [branch] if (fine > 0 && g.a > .01) { float2 u = float2(r * 260, ang * 90); float fw = max(fwidth(r) * 260, .001); gr = (VN(float3(u, 1)) - .5) * saturate(1.3 - fw * 1.6) + .6 * (VN(float3(u * float2(2.7, 3.1), 5)) - .5) * saturate(1.3 - fw * 4.3); }
      float a = 1 - pow(1 - min(g.a, .995), 1 / clamp(abs(dn) * 1.6 + .25, .25, 1)); a = saturate(a * (1 + gr * .22 * fine)) * (front ? 1 : 0); float ph = .55 + .45 * pow(saturate(sd), 4); float3 rc = g.rgb * (1 + gr * .28 * fine) * (SUNCOL * (dot(SUN, RN) + .25) * .30 * ph * sha + float3(.05, .035, .025)); c = c * (1 - a) + rc * a; }
    // the star itself: hard disc, tight glare, long soft halo
    float disc = smoothstep(.0145, .0125, sa); c += SUNCOL * (disc * 30 + .030 / (sa * sa * 420 + .02) * smoothstep(1.2, 0, sa) + .010 * exp(-sa * 6)); float3 sr = normalize(cross(float3(0, 1, 0), SUN)), su = cross(SUN, sr); float2 z = float2(dot(d, sr), dot(d, su)) * step(0, sd); c += float3(.55, .75, 1.) * exp(-abs(z.y) * 420) * exp(-abs(z.x) * 11) * .22 * step(0, sd);
    return float4(Encode(c, k, i.pos.xy), 1); }
ENDCG } } }
