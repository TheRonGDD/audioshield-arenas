// Shared look of Starship Deck: one hard sun with live shadows, baked soft light, metal reflections, music, and the Lua knobs.
#ifndef SHIP_COMMON
#define SHIP_COMMON
#include "UnityCG.cginc"
#include "ShipConfig.cginc"
float _ShipTime;
static const float DIM = .27, DIMGLOW = .70;                  // how dark the void is: light on surfaces, and the ship's own lamps
#define ATIME (_Time.y + _ShipTime)
sampler2D _Env, _SpectrumTex, _Panel, _Wear, _Tread; Texture2D _Sh0, _Sh1; float _Intensity;
struct Knobs { float bright, music, speed, nebula; };         // packed into the fog settings by the Lua file
Knobs GetKnobs() {
    Knobs k; float d = floor(unity_FogParams.y * 0.693147181 + .5); float a = fmod(d, 100), b = fmod(floor(d / 100), 100), c = floor(d / 10000);
    if (d < 101) { a = b = c = 20; } k.bright = a * .05; k.music = b * .05; k.speed = c * .05;
    float e = abs(unity_FogParams.z) > 1e-7 ? -unity_FogParams.w / unity_FogParams.z : 3000; k.nebula = e > 1500 ? clamp((e - 2000) / 1000, 0, 5) : 1; return k;
}
float2 EqUV(float3 d) { return float2(atan2(d.x, d.z) * .15915494 + .5, asin(clamp(d.y, -1, 1)) * .31830989 + .5); }
float3 EnvL(float3 d, float lod) { float3 c = tex2Dlod(_Env, float4(EqUV(d), 0, lod)).rgb; return c * c * 4; }              // env.png stores sqrt(radiance / 4)
float3 Encode(float3 c, Knobs k, float2 px) { c = max(c, 0) * .95 * k.bright; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); c = pow(saturate(c), .454545); return c + (frac(52.9829189 * frac(dot(px, float2(.06711056, .00583715)))) - .5) / 255; }
float H1(float n) { return frac(sin(n * 127.1 + 3.7) * 43758.5453); }
float H2(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.y * 7.13); }
float VN(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float n = dot(i, float3(1, 57, 113)); return lerp(lerp(lerp(H1(n), H1(n + 1), f.x), lerp(H1(n + 57), H1(n + 58), f.x), f.y), lerp(lerp(H1(n + 113), H1(n + 114), f.x), lerp(H1(n + 170), H1(n + 171), f.x), f.y), f.z); }
float3 Wt(float3 n) { float3 w = pow(abs(n), 8); return w / (w.x + w.y + w.z); }
float4 TriT(sampler2D t, float3 p, float3 w) { return tex2D(t, p.zy) * w.x + tex2D(t, p.xz) * w.y + tex2D(t, p.xy) * w.z; }
float3 TriD(sampler2D t, float3 p, float3 w) { float2 x = tex2D(t, p.zy).rg * 2 - 1, y = tex2D(t, p.xz).rg * 2 - 1, z = tex2D(t, p.xy).rg * 2 - 1; return float3(0, x.y, x.x) * w.x + float3(y.x, 0, y.y) * w.y + float3(z.x, z.y, 0) * w.z; }
float Dgx(float nh, float a) { float a2 = a * a, d = nh * nh * (a2 - 1) + 1; return a2 / (3.14159 * d * d + 1e-7); }
float3 Spec(float3 n, float3 v, float3 l, float r, float3 f0) { float3 h = normalize(v + l); float a = max(r * r, .002), nl = saturate(dot(n, l)), nv = saturate(dot(n, v)) + .02, k = (r + 1) * (r + 1) / 8; return (f0 + (1 - f0) * pow(1 - saturate(dot(v, h)), 5)) * min(Dgx(saturate(dot(n, h)), a) / (4 * (nl * (1 - k) + k) * (nv * (1 - k) + k)), 60) * nl; }
float3 FrR(float nv, float3 f0, float r) { return f0 + (max(1 - r, f0) - f0) * pow(1 - nv, 5); }
// ---- live sun shadow from the two depth maps
float Pcf(Texture2D t, float3 q) { float2 p = q.xy * SHN - .5, b = floor(p), f = p - b; float s = 0; [unroll] for (int y = -1; y <= 2; y++) [unroll] for (int x = -1; x <= 2; x++) { float wx = x == -1 ? 1 - f.x : x == 2 ? f.x : 1, wy = y == -1 ? 1 - f.y : y == 2 ? f.y : 1; s += wx * wy * step(q.z, t.Load(int3(b + float2(x, y), 0)).r); } return s / 9; }
float SunLit(float3 wp, float3 n) {
    float sl = 1 + 2 * (1 - saturate(dot(n, SUN))); float3 p = wp + n * .016 * sl + SUN * .012; float3 d = p - SHO0, q = float3(dot(d, SHX0), dot(d, SHY0), dot(d, -SUN)) * SHS0 + float3(.5, .5, 0); if (all(abs(q.xy - .5) < .497)) return Pcf(_Sh0, q);
    p = wp + n * .11 * sl + SUN * .06; d = p - SHO1; q = float3(dot(d, SHX1), dot(d, SHY1), dot(d, -SUN)) * SHS1 + float3(.5, .5, 0); if (any(abs(q.xy - .5) > .497)) return 1; return Pcf(_Sh1, q); }
// ---- music
float Sp(float b) { float v = tex2Dlod(_SpectrumTex, float4((b + .5) / 128, .5, 0, 0)).r; uint q = asuint(v) & 0x7fffffff; return q > 0x42c80000 ? 0 : max(v, 0); }
float Band(float a, float b) { float s = 0; [unroll] for (int i = 0; i < 6; i++) s += Sp(lerp(a, b, i / 5.)); s /= 6; return s / (s + .22); }
#define BASS  max(Band(0, 9), _Intensity * .30)
#define MIDS  max(Band(16, 58), _Intensity * .28)
#define HIGHS max(Band(66, 118), _Intensity * .25)
float3x3 RotAx(float3 a, float t) { float s = sin(t), c = cos(t), o = 1 - c; return float3x3(a.x * a.x * o + c, a.x * a.y * o - a.z * s, a.x * a.z * o + a.y * s, a.y * a.x * o + a.z * s, a.y * a.y * o + c, a.y * a.z * o - a.x * s, a.z * a.x * o - a.y * s, a.z * a.y * o + a.x * s, a.z * a.z * o + c); }
// ---- things that move: shared by the solid and the glow shaders so lights stay attached
float3 DroneOff(float ph, float t) { float a = t * (.20 + .12 * ph) + ph * 40; return float3(1.5 * sin(a), .35 * sin(t * .7 + ph * 19) + .12 * sin(t * 1.9 + ph * 7), 1.5 * cos(a * .83 + ph * 5)); }
float3 FlyPos(float kind, float ph, float t) {
    if (kind < .5) { float a = t * .115 + ph * 6.2831853; float f = smoothstep(-.45, .45, cos(a)); return float3(150 * sin(a) + 26 * sin(a * 3 + 1), 34 + 14 * sin(a * 2 + ph * 9) + 92 * f, 40 + 125 * cos(a) + 18 * sin(a * 2)); }                       // patrol loops round the ship
    float u = frac(t / 26 + ph), s = ph > .5 ? 1 : -1; float z = lerp(-420, 480, u); return float3(s * (24 + 260 * (u - .42) * (u - .42) + .62 * (z + sqrt(z * z + 900))), 15 + 60 * (u - .45) * (u - .45), z);                            // fast pass along the deck
}
void Fly(float kind, float ph, float t, out float3 P, out float3x3 R) {
    P = FlyPos(kind, ph, t); float3 A = FlyPos(kind, ph, t + .05), C = FlyPos(kind, ph, t - .05); float3 f = normalize(A - C + 1e-5), acc = (A + C - 2 * P) * 400; float3 up = normalize(float3(0, 9, 0) + acc * .9 + 1e-4), r = normalize(cross(up, f)); up = cross(f, r); R = transpose(float3x3(r, up, f)); }
#endif
