// Shared look of the Abyss: water absorption, the Nautilus searchlight (with baked shadows and a visible beam),
// tuning knobs from the Lua file, and the live music spectrum supplied by the game's FFT_GPUSender component.
#ifndef ABYSS_WATER
#define ABYSS_WATER
#include "UnityCG.cginc"
#include "AbyssConfig.cginc"          // LAMP_POS, LAMP_DIR, LAMP_R, LAMP_U, SUB_POS, SUB_X, SUB_Y, SUB_Z (generated)

float _AbyssTime;                     // preview only: 0 in game
#define ATIME (_Time.y + _AbyssTime)
sampler2D _LampShadow;  sampler2D _SpectrumTex;  float _Intensity;

// ---- knobs -------------------------------------------------------------------------------------------------------
// Lua packs lamp brightness, lamp spread and water brightness (x20 each) into fogdensity, which linear fog ignores.
// fogend doubles as the visibility range.
struct Knobs { float lamp, spread, water, haze; };
Knobs GetKnobs() {
    Knobs k; float d = floor(unity_FogParams.y * 0.693147181 + .5); float a = fmod(d, 100), b = fmod(floor(d / 100), 100), c = floor(d / 10000);
    if (d < 101) { a = b = c = 20; }
    k.lamp = a * .05; k.spread = max(b, 4) * .05; k.water = c * .05;
    float e = abs(unity_FogParams.z) > 1e-6 ? -unity_FogParams.w / unity_FogParams.z : 130; k.haze = clamp(130 / max(e, 20), .3, 4); return k;
}
static const float3 SIG0 = float3(.105, .040, .031);        // absorption per metre: red dies first
#define EXPOSURE 1.0

float3 WaterColor(float3 d, Knobs k) {                      // colour of open water in a direction
    float up = smoothstep(-.15, 1, d.y), dn = smoothstep(.12, -.75, d.y); float ahead = .82 + .18 * d.z;
    float3 c = lerp(float3(.0038, .0245, .0420), float3(.0085, .0520, .0800), up * up); c = lerp(c, float3(.0005, .0040, .0085), dn);
    return c * ahead * k.water;
}
float3 SubBob(float t) { return float3(.05 * sin(t * .23), .17 * sin(t * .41) + .05 * sin(t * .97), .07 * sin(t * .31)); }

// ---- searchlight ---------------------------------------------------------------------------------------------------
float LampCone(float3 v, float z, float spread) { float q = length(v - LAMP_DIR * z) / max(z, .01) / (.335 * spread); float c = saturate(1 - q * q); return z > 0 ? c * c * (1 + .18 * cos(q * 13) * q) : 0; }
float LampShadow(float3 v, float z, float dist, int soft) {
    float2 uv = float2(dot(v, LAMP_R), dot(v, LAMP_U)) / max(z, .01) / SHADOW_TAN * .5 + .5; if (any(abs(uv - .5) > .495)) return 1;
    float s = 0; if (!soft) return tex2Dlod(_LampShadow, float4(uv, 0, 0)).r + .10 > dist;
    float2 o[8] = { float2(-.7,-.2), float2(.3,-.8), float2(.8,.1), float2(-.1,.7), float2(-.4,-.6), float2(.55,.6), float2(.1,-.15), float2(-.75,.45) };
    [unroll] for (int i = 0; i < 8; i++) s += saturate((tex2Dlod(_LampShadow, float4(uv + o[i] * .0022, 0, 0)).r + .06 - dist) * 30 + 1); return s / 8;
}
float3 LampAt(float3 p, Knobs k, int soft, out float3 L) {
    float3 v = p - LAMP_POS - SubBob(ATIME); float d = length(v); L = -v / d; float z = dot(v, LAMP_DIR); float c = LampCone(v, z, k.spread);
    float3 col = float3(1, .90, .72) * exp(-SIG0 * k.haze * d) * (165 / (d * d + 1)) * 2.5; if (c <= 0) return 0;
    return col * c * k.lamp * LampShadow(p - LAMP_POS, dot(p - LAMP_POS, LAMP_DIR), length(p - LAMP_POS), soft);
}
// light scattered toward the eye by the lit water itself; this is what makes the beam visible and gives it depth
float3 Beam(float3 ro, float3 rd, float dist, Knobs k, int N) {
    float3 a = LAMP_POS + SubBob(ATIME); float tc = dot(a + LAMP_DIR * 7 - ro, rd); float t0 = max(0, tc - 13), t1 = min(dist, tc + 13); if (t1 <= t0) return 0;
    if (N < 1) return 0; float st = (t1 - t0) / N; float3 s = 0; float3 sg = SIG0 * k.haze;
    [loop] for (int i = 0; i < N; i++) {
        float t = t0 + (i + .5) * st; float3 p = ro + rd * t, v = p - a; float z = dot(v, LAMP_DIR); float c = LampCone(v, z, k.spread); if (c <= 0) continue;
        float d = length(v); float mu = dot(rd, -v / d); float ph = .35 + .65 * pow(saturate(.5 + .5 * mu), 5);
        s += c * ph * exp(-sg * (d + t)) * (165 / (d * d + 6)) * LampShadow(p - LAMP_POS, dot(p - LAMP_POS, LAMP_DIR), length(p - LAMP_POS), 0);
    }
    return s * st * float3(1, .92, .76) * .0105 * k.lamp * k.haze;
}

// ---- output -----------------------------------------------------------------------------------------------------------
float Dither(float2 px) { return frac(52.9829189 * frac(dot(px, float2(.06711056, .00583715)))) - .5; }
float3 Encode(float3 c, float2 px) { c = max(c * EXPOSURE, 0); c = c * (1 + c * .16) / (1 + c); return pow(c, .454545) + Dither(px) / 255; }   // gamma-space project
float3 Submerge(float3 c, float3 wp, Knobs k, int N) {      // put the water between the eye and a surface
    float3 r = wp - _WorldSpaceCameraPos; float d = length(r); r /= d; float3 T = exp(-SIG0 * k.haze * d);
    return c * T + WaterColor(r, k) * (1 - T) + Beam(_WorldSpaceCameraPos, r, d, k, N);
}
float3 Ambient(float3 n, Knobs k) { return lerp(WaterColor(float3(0, -.5, 0), k) * 2.4, WaterColor(float3(0, 1, 0), k) * 2.1, n.y * .5 + .5); }
float GGX(float3 n, float3 v, float3 l, float r) { float3 h = normalize(v + l); float a = r * r, a2 = a * a; float nh = saturate(dot(n, h)), nl = saturate(dot(n, l)), nv = saturate(dot(n, v)) + .02; float d = nh * nh * (a2 - 1) + 1; float k = (r + 1) * (r + 1) / 8; return a2 / (3.14159 * d * d + 1e-6) / (4 * (nl * (1 - k) + k) * (nv * (1 - k) + k)); }
float3 Shade(float3 alb, float3 n, float rough, float metal, float ao, float3 wp, Knobs k, float3 emis, int N) {
    float3 L, V = normalize(_WorldSpaceCameraPos - wp); float3 li = LampAt(wp + n * .02, k, 1, L); float nl = saturate(dot(n, L)); float3 F0 = lerp(.035, alb, metal);
    float3 F = F0 + (1 - F0) * pow(1 - saturate(dot(normalize(V + L), V)), 5); float3 c = alb * (1 - metal) * li * nl * lerp(1, ao, .5) + F * GGX(n, V, L, rough) * li * nl;
    float3 am = Ambient(n, k); c += alb * (1 - metal * .6) * am * ao; float3 R = reflect(-V, n); c += (F0 + (1 - rough) * .5 * pow(1 - saturate(dot(n, V)), 5)) * Ambient(R, k) * ao * (1 - rough * .6);
    float2 pool = (wp.xz - float2(0, 1.2)); c += alb * float3(.030, .034, .030) * k.lamp * ao * exp(-dot(pool, pool) / 34) * exp(-max(wp.y, 0) * .35);        // light bounced off the lit sand
    return Submerge(c + emis, wp, k, N);
}

// ---- textures -----------------------------------------------------------------------------------------------------------
float3 Lin(float3 c) { return c * c * (c * .3 + .7); }
float3 Tri(sampler2D t, float3 p, float3 n) { float3 w = pow(abs(n), 5); w /= w.x + w.y + w.z; return tex2D(t, p.zy).rgb * w.x + tex2D(t, p.xz).rgb * w.y + tex2D(t, p.xy).rgb * w.z; }
float3 TriN(sampler2D t, float3 p, float3 n, float s) {
    float3 w = pow(abs(n), 5); w /= w.x + w.y + w.z; float3 x = UnpackNormal(tex2D(t, p.zy)), y = UnpackNormal(tex2D(t, p.xz)), z = UnpackNormal(tex2D(t, p.xy));
    return normalize(n + s * (float3(0, x.y, x.x) * w.x + float3(y.x, 0, y.y) * w.y + float3(z.x, z.y, 0) * w.z));
}
// ---- noise ---------------------------------------------------------------------------------------------------------------
float H1(float n) { return frac(sin(n * 127.1 + 3.7) * 43758.5453); }
float3 H3(float n) { return frac(sin(float3(n * 127.1 + 3.7, n * 269.5 + 11.1, n * 419.2 + 5.3)) * 43758.5453) * 2 - 1; }
float VN(float3 p) { float3 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); float n = dot(i, float3(1, 57, 113)); return lerp(lerp(lerp(H1(n), H1(n + 1), f.x), lerp(H1(n + 57), H1(n + 58), f.x), f.y), lerp(lerp(H1(n + 113), H1(n + 114), f.x), lerp(H1(n + 170), H1(n + 171), f.x), f.y), f.z); }

// ---- music ------------------------------------------------------------------------------------------------------------------
float Sp(float b) { float v = tex2Dlod(_SpectrumTex, float4((b + .5) / 128, .5, 0, 0)).r; uint q = asuint(v) & 0x7fffffff; return q > 0x42c80000 ? 0 : max(v, 0); }     // rejects NaN and absurd values
float Band(float a, float b) { float s = 0; [unroll] for (int i = 0; i < 6; i++) s += Sp(lerp(a, b, i / 5.)); s /= 6; return s / (s + .22); }
#define BASS  max(Band(0, 9),   _Intensity * .30)
#define MIDS  max(Band(16, 58), _Intensity * .28)
#define HIGHS max(Band(66, 118), _Intensity * .25)
#endif
