// Shared look of Sugar Cloud: low golden sun, ray-traced surroundings used as reflections, haze, music, and the Lua knobs.
#ifndef CANDY_COMMON
#define CANDY_COMMON
#include "UnityCG.cginc"
#include "CandyConfig.cginc"
float _SugarTime; 
#define ATIME (_Time.y + _SugarTime)
sampler2D _Env, _SpectrumTex, _Grain, _Crumb; float _Intensity;
static const float3 SUNCOL = float3(2.55, 1.86, 1.28);

struct Knobs { float bright, dance, colour, haze; };         // packed into fogdensity by the Lua file, see Abyss for the trick
Knobs GetKnobs() {
    Knobs k; float d = floor(unity_FogParams.y * 0.693147181 + .5); float a = fmod(d, 100), b = fmod(floor(d / 100), 100), c = floor(d / 10000);
    if (d < 101) { a = b = c = 20; } k.bright = a * .05; k.dance = b * .05; k.colour = c * .05;
    float e = abs(unity_FogParams.z) > 1e-6 ? -unity_FogParams.w / unity_FogParams.z : 260; k.haze = clamp(260 / max(e, 40), .2, 5); return k;
}
#define HAZE_K .0030
float2 EqUV(float3 d) { return float2(atan2(d.x, d.z) * .15915494 + .5, asin(clamp(d.y, -1, 1)) * .31830989 + .5); }
float3 EnvL(float3 d, float lod) { float3 c = tex2Dlod(_Env, float4(EqUV(d), 0, lod)).rgb; return c * c * 4; }              // env.png stores sqrt(radiance / 4)
float3 HazeCol(float3 d) { return EnvL(normalize(float3(d.x, max(d.y, 0) * .5 + .05, d.z)), 5); }
float3 Encode(float3 c, Knobs k, float2 px) {
    c = max(c, 0) * .56 * k.bright; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); c = pow(saturate(c), .454545);
    float g = dot(c, float3(.3, .6, .1)); c = saturate(g + (c - g) * k.colour); return c + (frac(52.9829189 * frac(dot(px, float2(.06711056, .00583715)))) - .5) / 255;
}
float3 Air(float3 c, float3 wp, Knobs k) { float3 r = wp - _WorldSpaceCameraPos; float d = length(r); return lerp(HazeCol(r / d), c, exp(-d * HAZE_K * k.haze)); }
float H1(float n) { return frac(sin(n * 127.1 + 3.7) * 43758.5453); }
float3 H33(float3 p) { p = frac(p * float3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return frac((p.xxy + p.yxx) * p.zyx); }
float VN(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float n = dot(i, float3(1, 57, 113)); return lerp(lerp(lerp(H1(n), H1(n + 1), f.x), lerp(H1(n + 57), H1(n + 58), f.x), f.y), lerp(lerp(H1(n + 113), H1(n + 114), f.x), lerp(H1(n + 170), H1(n + 171), f.x), f.y), f.z); }
float4 TriT(sampler2D t, float3 p, float3 n) { float3 w = pow(abs(n), 4); w /= w.x + w.y + w.z; return tex2D(t, p.zy) * w.x + tex2D(t, p.xz) * w.y + tex2D(t, p.xy) * w.z; }
float3 TriN(sampler2D t, float3 p, float3 n, float s) { float3 w = pow(abs(n), 4); w /= w.x + w.y + w.z; float2 x = tex2D(t, p.zy).rg * 2 - 1, y = tex2D(t, p.xz).rg * 2 - 1, z = tex2D(t, p.xy).rg * 2 - 1; return normalize(n + s * (float3(0, x.y, x.x) * w.x + float3(y.x, 0, y.y) * w.y + float3(z.x, z.y, 0) * w.z)); }
float GGX(float3 n, float3 v, float3 l, float r) { float3 h = normalize(v + l); float a = r * r, a2 = a * a, nh = saturate(dot(n, h)), nl = saturate(dot(n, l)), nv = saturate(dot(n, v)) + .02, d = nh * nh * (a2 - 1) + 1, k = (r + 1) * (r + 1) / 8; return nl * a2 / (3.14159 * d * d + 1e-6) / (4 * (nl * (1 - k) + k) * (nv * (1 - k) + k)); }
float Fres(float3 n, float3 v, float f0) { return f0 + (1 - f0) * pow(1 - saturate(dot(n, v)), 5); }
// tiny sugar facets that flash as you move; cell size follows distance so they never turn to noise
float Glint(float3 p, float3 n, float3 v, float size) {
    float d = length(p - _WorldSpaceCameraPos); float lv = max(0, log2(d / 1.6)); float s = size * exp2(floor(lv)), g = 0;
    [unroll] for (int i = 0; i < 2; i++) { float3 q = p / s, c = floor(q), h = H33(c + 17.3); float3 fn = normalize(n * .9 + (h - .5) * 2.1); float r = length(frac(q) - .5 - (h.yzx - .5) * .4); g += pow(saturate(dot(fn, normalize(v + SUN))), 160) * smoothstep(.42, .1, r) * (i ? frac(lv) : 1 - frac(lv)); s *= 2; }
    return g;
}
float Sp(float b) { float v = tex2Dlod(_SpectrumTex, float4((b + .5) / 128, .5, 0, 0)).r; uint q = asuint(v) & 0x7fffffff; return q > 0x42c80000 ? 0 : max(v, 0); }
float Band(float a, float b) { float s = 0; [unroll] for (int i = 0; i < 6; i++) s += Sp(lerp(a, b, i / 5.)); s /= 6; return s / (s + .22); }
#define BASS  max(Band(0, 9), _Intensity * .30)
#define MIDS  max(Band(16, 58), _Intensity * .28)
#define HIGHS max(Band(66, 118), _Intensity * .25)
float3x3 RotAx(float3 a, float t) { float s = sin(t), c = cos(t), o = 1 - c; return float3x3(a.x * a.x * o + c, a.x * a.y * o - a.z * s, a.x * a.z * o + a.y * s, a.y * a.x * o + a.z * s, a.y * a.y * o + c, a.y * a.z * o - a.x * s, a.z * a.x * o - a.y * s, a.z * a.y * o + a.x * s, a.z * a.z * o + c); }
void Bob(float ph, float t, out float3 off, out float3x3 R) { off = float3(.10 * sin(t * .31 + ph * 40), .045 * sin(t * 1.1 + ph * 20) + .02 * sin(t * 2.3 + ph * 9), .10 * cos(t * .27 + ph * 31)); R = mul(RotAx(float3(1, 0, 0), .05 * sin(t * .9 + ph * 13)), mul(RotAx(float3(0, 0, 1), .05 * sin(t * .73 + ph * 27)), RotAx(float3(0, 1, 0), .5 * sin(t * .11 + ph * 17)))); }
#endif
