Shader "Abyss/Fish" { Properties { _SpectrumTex("sp",2D)="black"{} _Intensity("i",Float)=0 _MusicTint("t",Color)=(0,0,0,0) _LampShadow("s",2D)="white"{} }
SubShader { Tags{"RenderType"="Opaque"} Cull Off Pass { CGPROGRAM
#pragma vertex vert
#pragma fragment frag
#pragma target 5.0
#include "Water.cginc"
//                                   radius x, radius z, height, speed m/s          centre x, centre z, phase, bob
static const float4 SA[8] = { float4(5.6, 5.0, 2.3, .85), float4(9.5, 10.5, 4.0, -1.05), float4(11, 7, 3.1, 1.0), float4(3.7, 3.5, 1.75, -.42), float4(7.2, 7.8, 3.0, .50), float4(9, 6, 2.2, -.5), float4(7.6, 7.0, 1.7, .42), float4(12, 8, 3.4, -.5) };
static const float4 SB[8] = { float4(0, .5, 0, .5), float4(0, 1.5, 2.1, .9), float4(0, 15, 4.0, 1.2), float4(0, .4, 1.2, .3), float4(0, 1, 3.6, .5), float4(0, 14, 5.2, .9), float4(0, .5, .6, .25), float4(0, 13, 2.7, .7) };
struct v2f { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 a:TEXCOORD2; float4 b:TEXCOORD3; float3 beam:TEXCOORD4; };
float3 FishPos(float t, float4 u1, float4 u2, float3 mus) {
    int s = (int)(u1.x + .5); float4 A = SA[s], B = SB[s]; float r = (A.x + A.y) * .5; float a = A.w / r * t + B.z + u2.z / r * sign(A.w);
    float ca = cos(a), sa = sin(a); float e = u1.w < .33 ? mus.x : (u1.w < .55 ? mus.y : mus.z);
    // each fish holds a slot in its school and keeps darting to a new one; louder music = longer, more frequent darts
    float rate = .38 + .5 * H1(u1.y * 91); float q = t * rate + u1.y * 53; float n = floor(q), f = frac(q); float go = 1 - exp2(-11 * f); go /= (1 - exp2(-11));
    float3 j = lerp(H3(n + u1.y * 777), H3(n + 1 + u1.y * 777), go) * float3(1, .55, 1) * (.22 + 1.05 * e) * (s >= 3 && s <= 5 ? .55 : (s > 5 ? .5 : .8));
    float x = u2.x * (1 + .75 * mus.x), y = u2.y * (1 + .55 * mus.x);              // bass hit: the whole school flares outward
    float3 p = float3(B.x + (A.x + x) * ca, A.z + B.w * sin(a * 2 + s) + y, B.y + (A.y + x) * sa) + j;
    p.y += (s < 3 ? 3.4 : 3.0) * exp(-p.x * p.x / 5.0) * smoothstep(-.5, 2.5, p.z) * (1 - smoothstep(26, 40, p.z)) ;                 // rise over the orb lane
    float h = length(p.xz); p.xz *= max(h, 1.7 + .5 * exp(-h * h)) / max(h, .01); p.y = max(p.y, .75 + .3 * u1.y); return p; }
v2f vert(appdata_full v, float4 u1:TEXCOORD1, float4 u2:TEXCOORD2) { v2f o; float t = ATIME; float3 mus = float3(BASS, MIDS, HIGHS); float3 p = FishPos(t, u1, u2, mus), p2 = FishPos(t + .05, u1, u2, mus); float3 vel = (p2 - p) / .05; float sp = length(vel);
    float3 f = normalize(vel + float3(0, 1e-4, 0)); f.y = clamp(f.y, -.45, .45); f = normalize(f); float3 r = normalize(cross(float3(0, 1, 0), f)), up = cross(f, r); int s = (int)(u1.x + .5); float L = s < 3 ? .26 : (s < 6 ? .085 : .62);
    float3 l = v.vertex.xyz; float q = saturate(.5 - l.z / L); float w = t * (s < 3 ? 17 : (s < 6 ? 24 : 6.5)) + u1.y * 40; float amp = L * (.035 + .05 * saturate(sp * .4)); float ph = q * 5.2 - w; l.x += amp * (q * q * 1.6 + .10) * sin(ph); float sl = -amp * (q * q * 1.6 + .10) * 5.2 / L * cos(ph);
    float3 n = v.normal; n = normalize(float3(n.x, n.y, n.z - sl * n.x)); l *= u1.z; o.wp = p + r * l.x + up * l.y + f * l.z; o.n = r * n.x + up * n.y + f * n.z; o.pos = mul(UNITY_MATRIX_VP, float4(o.wp, 1)); o.a = float4(v.texcoord.xy, v.color.r, u1.y); o.b = float4(s, v.color.b, mus.z, mus.x);
    Knobs k = GetKnobs(); float3 rd = o.wp - _WorldSpaceCameraPos; float d = length(rd); o.beam = Beam(_WorldSpaceCameraPos, rd / d, d, k, 8); return o; }
float4 frag(v2f i, float face:VFACE):SV_Target { Knobs k = GetKnobs(); float3 n = normalize(i.n), V = normalize(_WorldSpaceCameraPos - i.wp); if (dot(n, V) < 0) n = -n; float2 uv = i.a.xy; float part = i.a.z, s = i.b.x; float3 alb, em = 0; float rough = .32, metal = .55;
    float2 sc = uv * (s < 3 ? float2(70, 24) : (s < 6 ? float2(34, 12) : float2(58, 30))); sc.x += .5 * fmod(floor(sc.y), 2); float2 g = frac(sc) - .5; float scale = 1 - saturate(dot(g, g) * 3); scale = lerp(scale, .6, saturate(fwidth(sc.x) * 1.5));
    if (part < .25) { float back = smoothstep(.50, .80, uv.y + .03 * sin(uv.x * 60)); 
        if (s < 3) { float bars = smoothstep(.1, .5, sin(uv.x * 58 + sin(uv.y * 14) * 1.4)) * back; alb = lerp(float3(.70, .74, .76), float3(.055, .13, .16), back) * (1 - .55 * bars); alb *= .8 + .35 * scale; }
        else if (s < 6) { alb = lerp(float3(.42, .46, .52), float3(.05, .055, .075), smoothstep(.35, .7, uv.y)) * (.8 + .3 * scale); float2 d = float2(frac(uv.x * 11) - .5, (uv.y - .16) * 9); float d2 = float2(frac(uv.x * 7 + .3) - .5, (uv.y - .36) * 9).x; float ph = exp(-dot(d, d) * 14) + .6 * exp(-(d2 * d2 + pow((uv.y - .36) * 9, 2)) * 14); ph *= step(.08, uv.x) * step(uv.x, .93); em = float3(.10, .75, 1.0) * ph * (.10 + 1.0 * i.b.z) * (.6 + .4 * sin(ATIME * 1.7 + i.a.w * 40)); }
        else { alb = lerp(float3(.46, .40, .36), float3(.20, .085, .060), smoothstep(.25, .75, uv.y)) * (.72 + .45 * scale) * (.8 + .4 * VN(float3(uv * 14, i.a.w * 30))); metal = .15; rough = .45; }
        float gill = exp(-pow((uv.x - .235 - .03 * sin(uv.y * 3.14)) * 90, 2)) * smoothstep(.2, .35, uv.y) * smoothstep(.8, .65, uv.y); alb *= 1 - .6 * gill; alb *= 1 - .8 * smoothstep(.035, .0, uv.x); n = normalize(n + .18 * float3(g.x, g.y, 0) * (1 - saturate(fwidth(sc.x) * 1.5))); }
    else if (part < .75) { float ray = .75 + .25 * sin(uv.y * 70); alb = (s < 3 ? float3(.24, .30, .32) : (s < 6 ? float3(.12, .14, .17) : float3(.24, .11, .08))) * ray; metal = 0; rough = .6; }
    else { alb = .012; metal = 0; rough = .06; em = s > 2.5 && s < 5.5 ? float3(.01, .05, .06) : 0; float rim = 1 - saturate(dot(n, V)); alb = lerp(alb, float3(.45, .40, .25), smoothstep(.45, .7, rim)); }
    float3 c = Shade(alb, n, rough, metal, 1, i.wp, k, em, 0) + i.beam; return float4(Encode(c, i.pos.xy), 1); }
ENDCG } } }
