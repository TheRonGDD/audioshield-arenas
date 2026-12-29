"""Distant candy country (100 m to 1.5 km), used only by the ray-traced panorama."""
import numpy as np
from candylib import *
import scenery as S
rng = np.random.default_rng(9); PI = np.pi
def land():
    R = 100 * (1700 / 100) ** np.linspace(0, 1, 420); A = np.linspace(0, 2 * PI, 1441); r, a = np.meshgrid(R, A, indexing="ij"); x, z = r * np.sin(a), r * np.cos(a); y = farh(x, z); p = np.stack([x, y, z], -1).reshape(-1, 3); t = grid_tris(len(R), len(A))[:, ::-1]; q = p
    f = fbm(x * .012, z * .012, 3, 4).reshape(-1, 1); g = fbm(x * .009 + 9, z * .009, 3, 14).reshape(-1, 1); c = np.array([.95, .62, .72]) + (np.array([.80, .70, .95]) - np.array([.95, .62, .72])) * sstep(-.1, .35, f); c = c + (np.array([.70, .93, .86]) - c) * sstep(.12, .42, g); M = Mesh(); M.add(p, t, u1=np.c_[c, 0 * f], orient=False); M.save("far_land")
    zz = np.r_[np.linspace(-700, -100, 200), np.linspace(100, 700, 200)]; 
    for nm, zz in (("far_river", np.linspace(95, 700, 300)), ("far_river2", np.linspace(-395, -95, 200))): xs = river_x(zz); w = river_w(zz); P = np.stack([np.stack([xs - w, 0 * zz + WATER_Y, zz], 1), np.stack([xs + w, 0 * zz + WATER_Y, zz], 1)], 1).reshape(-1, 3); M = Mesh(); M.add(P, grid_tris(len(zz), 2), u1=(.25, .72, .85, 0), orient=False); M.save(nm)
def farh(x, z): r = np.hypot(x, z); h = terrain(x, z); d = river_d(x, np.clip(z, -395, 690)); return h + sstep(130, 700, r) * (34 * np.maximum(fbm(x * .0035 + 2, z * .0035, 4, 91), -.25) + 14) * sstep(8, 120, d)
def soft_serve(H, c1, c2, syr, x, z, M):
    a = np.linspace(0, 2 * PI, 160, endpoint=False); T = np.linspace(0, 1, 260); y0 = float(farh(np.array([x]), np.array([z]))[0]) - 6; R = []
    for t in T: rr = H * .52 * (1 - t) ** .82 * (1 + .0 * t) + .001; ph = t * 5.2 * 2 * PI; w = 1 + .20 * (np.abs(np.cos((a * 1 + ph) * .5)) ** .6 - .5) + .03 * np.sin(a * 11 + ph * 2) * (1 - t); R.append(np.stack([x + rr * w * np.cos(a) + H * .05 * np.sin(t * 3) * t, y0 + H * t + .02 * H * np.sin(a + ph), z + rr * w * np.sin(a)], 1))
    p, t, uv = loft(R); h = uv[:, 1:]; k = sstep(.62, .66, h + .10 * np.sin(uv[:, :1] * 2 * PI * 6) + .06 * np.sin(uv[:, :1] * 2 * PI * 13 + 1)); mix = .5 + .5 * np.sin((uv[:, :1] + h * 5.2) * 2 * PI); c = np.array(c1) * mix + np.array(c2) * (1 - mix); c = c * (1 - k) + np.array(syr) * k; M.add(p, t, uv, u1=np.c_[c, k * 11])
    return np.array([x + H * .05 * np.sin(3), y0 + H, z])
def main():
    land(); M = Mesh(); P = lambda az, r: (r * np.sin(np.radians(az)), r * np.cos(np.radians(az)))
    for az, r, H, c1, c2, sy in ((-34, 620, 250, (.98, .62, .74), (1, .90, .90), S.CHOC), (-12, 900, 330, (.72, .93, .86), (.97, .97, .95), (.60, .05, .12)), (17, 760, 290, (1, .93, .80), (1, .80, .62), S.CHOC), (39, 560, 200, (.80, .70, .97), (.97, .92, 1), (.55, .06, .25)), (75, 700, 260, (.98, .66, .78), (1, .93, .88), S.CHOC), (118, 600, 230, (.75, .88, 1), (1, 1, 1), (.60, .05, .12)), (-75, 640, 240, (1, .84, .66), (1, .95, .88), S.CHOC), (-120, 760, 300, (.80, .94, .82), (1, 1, .96), S.CHOC), (165, 800, 280, (.97, .70, .82), (.9, .85, 1), (.55, .06, .25))):
        x, z = P(az, r); top = soft_serve(H, c1, c2, sy, x, z, M); S.put(M, sphere(r=1, a=40, b=24), 11, (.80, .02, .06), t=top + [0, H * .035, 0], s=H * .055); S.put(M, tube(catmull([(0, 0, 0), (.6, 1.6, .2), (1.9, 2.8, .1)], 10), .10, 8), 0, (.25, .45, .10), t=top + [0, H * .06, 0], s=H * .045)
    cx, cz = P(-21, 285); cy = float(farh(np.array([cx]), np.array([cz]))[0]) - 2                                          # the candy castle
    for dx, dz, r, h, c in ((0, 0, 9, 50, S.WHITE), (-17, 4, 6, 34, (1, .78, .86)), (16, 3, 6.5, 38, (.80, .90, 1)), (-9, 13, 5, 27, (1, .90, .74)), (9, 13, 5, 27, (.88, .80, 1)), (-28, 12, 4.5, 22, (.85, 1, .92)), (27, 12, 4.5, 24, (1, .82, .80))):
        S.put(M, lathe2([(r * 1.1, 0), (r, 3), (r, h), (r * 1.22, h + 1.5), (r * 1.22, h + 4), (r * 1.05, h + 4)], 40), 8, c, t=(cx + dx, cy, cz - dz)); S.put(M, lathe2([(r * 1.32, h + 3.4), (r * .75, h + 3.4 + r * 1.5), (r * .28, h + 3.4 + r * 3.1), (.01, h + 3.4 + r * 4)], 40), 11, [S.RED, S.SKY, S.PINK, S.LILAC, S.ORANGE, S.MINT, S.LEMON][int(abs(dx)) % 7], t=(cx + dx, cy, cz - dz)); S.put(M, sphere(r=r * .22, a=16, b=10), 11, S.LEMON, t=(cx + dx, cy + h + 3.4 + r * 4.1, cz - dz))
        for q in range(int(h // 8)):
            for w in (-.5, .25): S.put(M, sphere(r=(r * .15, r * .24, .5), a=12, b=8), 9, (1, .7, .3), t=(cx + dx + w * r, cy + 7 + q * 8, cz - dz - r * np.sqrt(1 - w * w) * .99), R=np.eye(3))
    S.put(M, S.rbox(48, 15, 8, 1.), 8, (1, .88, .90), t=(cx, cy, cz - 12)); 
    for j in range(13): S.put(M, sphere(r=1.7, a=14, b=9), 4, S.BRIGHT[j % 7], t=(cx - 24 + j * 4, cy + 16, cz - 12))
    n = 0
    while n < 70:                                                                                                         # distant lollipops, canes, gumdrops
        a, r = rng.uniform(0, 360), 105 * (4.2 ** rng.random()); x, z = P(a, r); 
        if river_d(x, np.clip(z, -390, 690)) < 14 or np.hypot(x - cx, z - cz) < 45: continue
        n += 1; y = float(farh(np.array([x]), np.array([z]))[0]); yaw = np.arctan2(-x, -z); s = rng.uniform(5, 10) * (1 + r / 500)
        if n % 3 == 0: S.put(M, S.cane(s * 1.8, s * .75, s * .10), 0, S.RED, S.rot(rng.uniform(0, 6)), (x, y - 1, z)); continue
        if n % 3 == 1: S.put(M, lathe2([(1, -.1), (1, .3), (.9, .75), (.74, 1.1), (.5, 1.32), (.22, 1.42), (.01, 1.44)], 30), 4, S.BRIGHT[n % 7], t=(x, y - .5, z), s=s * .45); continue
        S.put(M, tube([(0, 0, 0), (0, s * 2, 0)], s * .06, 8), 0, S.WHITE, t=(x, y - 1, z)); p, t, uv = S.disc(.16, 90, 18); u = np.hypot(uv[:, 0], uv[:, 1]); f = np.arctan2(uv[:, 1], uv[:, 0]) / 2 / PI * 2 + u * 2.6; k = sstep(-.3, .3, np.sin(f * 2 * PI))[:, None]; c = np.array(S.BRIGHT[n % 7]) * k + np.array([1, .95, .93]) * (1 - k); q = p * s * .9 @ S.rot(yaw).T + [x, y - 1 + s * 2.8, z]; M.add(q, t, uv, u1=np.c_[c, 0 * k + 11])
    M.save("far_props"); T = Mesh(); base = []; import fluff
    for i in range(5): R0 = 1.; bl = [(np.array([0, .75, 0.]), 1.)] + [(np.array([.85 * np.cos(q) * 1., rng.uniform(.1, .8), .85 * np.sin(q)]), rng.uniform(.5, .75)) for q in np.arange(6) * PI / 3 + i] + [(np.array([0, 1.6, 0.]), .6)]; base.append(fluff.clump(bl, .15, .13, 300 + i, .16))
    n = 0
    while n < 640:                                                                                                        # cotton candy forest
        a, r = rng.uniform(0, 360), 102 * (5.2 ** rng.random()); x, z = P(a, r)
        if noise(np.array(x * .017), np.array(z * .017), 55) < -.05 or river_d(x, np.clip(z, -390, 690)) < 12 or np.hypot(x - cx, z - cz + 15) < 42: continue
        n += 1; v, t, nn = base[n % 5]; s = rng.uniform(1.7, 3.2) * (1 + r / 420); y = float(farh(np.array([x]), np.array([z]))[0]); c = fluff.PAL[(n * 7 + int(noise(np.array(x * .02), np.array(z * .02), 77) * 3)) % 5][n % 2]; R = S.rot(rng.uniform(0, 6)); T.add(v * s @ R.T + [x, y + s * 1.3, z], t, u1=(*c, 20), n=nn @ R.T, orient=False); S.put(T, tube([(0, 0, 0), (0, s * 1.7, 0)], s * .17, 7), 0, S.CHOC, t=(x, y - .3, z))
    T.save("far_trees")
def lathe2(p, m): return S.lathe(p, m)
if __name__ == "__main__": main()
