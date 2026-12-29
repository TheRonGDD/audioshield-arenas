"""Static dressing: scanned rocks (one mesh per scan/material), whale fall, vents; plus swaying flora."""
from abysslib import *
rng = np.random.default_rng(21); S = os.path.join(ROOT, "build", "scan")
def scan(n):
    d = np.load(os.path.join(S, n + ".npz")); return [dict(p=d[f"p{k}"], n=d[f"n{k}"], u0=d[f"u{k}"], i=d[f"i{k}"], **{q: np.tile([1., 0, 0, 0], (len(d[f"p{k}"]), 1)) for q in ("u1", "u2", "c")}) for k in range(int(d["count"]))]
def rot(yaw, tilt=0., roll=0.):
    c, s = np.cos(yaw), np.sin(yaw); Y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); c, s = np.cos(tilt), np.sin(tilt); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); c, s = np.cos(roll), np.sin(roll); return Y @ X @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
B = {}
def put(n, x, z, size, yaw=None, sink=.18, var=None, stretch=(1, 1, 1), tilt=.12, y=None, floor=None):
    v = scan(n); a = dict(v[rng.integers(len(v)) if var is None else var]); st = np.array(stretch, float); k = size / np.ptp(a['p'], 0).max(); a['p'] = a['p'] * st * k; nn = a['n'] / st; a['n'] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
    h = np.ptp(a['p'][:, 1]); y0 = float(ground(np.array([x]), np.array([z]))[0]) - sink * h if y is None else y
    c = a['c'].copy(); c[:, 1] = rng.random(); c[:, 2] = y0 + sink * h if floor is None else floor; a['c'] = c              # .z = sand line for dust blending
    B.setdefault(n, Mesh()).append(a, rot(rng.uniform(0, 6.28) if yaw is None else yaw, rng.normal(0, tilt), rng.normal(0, tilt)), (x, y0, z))
# hero rocks framing the view, all outside the orb lane
put("namaqualand_boulder_03", -5.4, 5.6, 2.6, .6); put("namaqualand_boulder_02", 5.6, 5.9, 2.9, 2.2); put("boulder_01", -8.2, 7.0, 3.4, 1.2, .1); put("boulder_01", 9.0, 5.2, 2.9, 4.1, .1); put("coast_rocks_05", 8.6, .8, 4.6, .4, .3, tilt=.02); put("coast_rocks_05", -4.2, -8.2, 5.2, 2.6, .3, tilt=.02)
put("namaqualand_boulder_05", 3.6, 5.2, 1.0); put("namaqualand_boulder_05", -3.7, 4.5, .9); put("namaqualand_boulder_03", 6.8, -5.6, 2.2); put("namaqualand_boulder_02", -7.0, -4.4, 2.1); put("boulder_01", 12.5, -4, 4.5, 2.0, .15); put("boulder_01", -14, 1.0, 4.8, .3, .15)
put("namaqualand_boulder_03", 14, 1.8, 4.2); put("namaqualand_boulder_02", 3, -10.5, 3.4); put("boulder_01", -11, -13, 6, 5, .2); put("boulder_01", 13, -14, 7, 3, .2)
for _ in range(26):                                                                                    # rubble along the lip and the back shelf
    x = rng.uniform(4, 26) * rng.choice([-1, 1]); put(rng.choice(["namaqualand_boulder_02", "namaqualand_boulder_05", "boulder_01", "namaqualand_boulder_03"]), x, float(ledge_edge(x)) - rng.uniform(.2, 3.5), rng.uniform(.7, 3.0))
for _ in range(22): g = rng.uniform(1.9, 4.4); r = rng.uniform(11, 34); put(rng.choice(["boulder_01", "namaqualand_boulder_03", "namaqualand_boulder_02"]), r * np.sin(g), r * np.cos(g), rng.uniform(1.5, 6.5))
def clear(x, z): return np.hypot(x, z) > 1.05 and not (abs(x) < .8 and z > 0)
for n, k, lo, hi, rm in (("moon_rock_01", 60, .05, .22, 7), ("rock_07", 40, .08, .34, 8), ("rock_09", 40, .06, .24, 8), ("stone_01", 50, .05, .20, 7), ("rock_moss_set_02", 34, .25, .9, 11)):
    c = 0
    while c < k:
        r = 1.05 + rm * rng.random() ** .8; g = rng.uniform(0, 6.283); x, z = r * np.sin(g), r * np.cos(g)
        if clear(x, z) and z < ledge_edge(x) - .3 and (hi < .3 or r > 2.6): put(n, x, z, rng.uniform(lo, hi), sink=.28); c += 1
for x, z, s in ((1.25, 1.35, .15), (-1.5, .9, .13), (-2.6, -1.6, .17), (2.4, -.9, .14), (-.9, 3.4, .16)): put("lambis_shell", x, z, s, sink=.22, tilt=.3)
for x, z, w, h, top in ((-27, 36, 13, 62, 7), (25, 44, 15, 66, 11), (45, 26, 18, 70, 15), (-52, 24, 20, 72, 13), (5, 78, 22, 70, 5), (-15, 66, 12, 58, 1), (62, 58, 24, 80, 20), (-62, 60, 26, 84, 22), (17, 27, 6, 48, -3.5)):    # trench spires
    v = scan("boulder_01")[0]; k = w / np.ptp(v['p'], 0).max(); put("boulder_01", x, z, w, stretch=(1, h / (np.ptp(v['p'][:, 1]) * k), 1), tilt=.03, y=top - h, floor=-99.)
for n, m in B.items(): m.save("rk_" + n)
# --- whale fall: skull, spine and ribs, half buried on the left of the shelf -----------------------------------------------------------
W = Mesh(); gy = lambda x, z: float(terrain(np.array([x]), np.array([z]))[0]); path = catmull([(-6.6, 0, 4.0), (-8.0, 0, 1.4), (-9.0, 0, -1.6), (-10.6, 0, -4.6), (-13.2, 0, -7.0), (-16.6, 0, -8.6)], 200)
seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; at = lambda s: np.array([np.interp(s, seg, path[:, k]) for k in (0, 1, 2)]); bone = dict(col=(1, 0, 0, 0))
for k in range(34):
    s = 3.1 + k * .36; c = at(s); d = at(s + .1) - at(s - .1); d /= np.linalg.norm(d); r = np.interp(k, [0, 6, 18, 33], [.17, .24, .22, .08]); lift = np.interp(k, [0, 5, 14, 24, 33], [.75, .95, .62, .10, -.02]) + .05 * np.sin(k * 5.1); c = c + [0, gy(c[0], c[2]) + lift, 0]; Q = basis(d + rng.normal(0, .07, 3)); f = lambda q: q @ Q.T + c
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False); p, t, uv = loft([np.stack([r * q * np.cos(a), r * q * np.sin(a), 0 * a + z], 1) for z, q in ((-.13, .72), (-.12, 1), (-.05, .84), (.05, .84), (.12, 1), (.13, .72))]); W.add(f(p), t, uv, **bone)
    p, t, uv = tube([(0, r * .8, 0), (0, r * 2.2, -.05), (0, r * 3.3, -.16)], [.055, .045, .02], 7); p = p * [.55, 1, 1.5]; W.add(f(p), t, uv, **bone)
    for sx in (1, -1): p, t, uv = tube([(sx * r * .8, 0, 0), (sx * r * 2.1, .02, -.02), (sx * r * 2.9, -.02, -.06)], [.06, .05, .02], 7); p = p * [1, .5, 1.3]; W.add(f(p), t, uv, **bone)
    if 1 <= k <= 13:
        for sx in (1, -1):
            H = np.interp(k, [1, 5, 9, 13], [1.35, 2.15, 1.95, 1.1]) * rng.uniform(.88, 1.08); w = H * .72; e = 1. if rng.random() > .18 else rng.uniform(.35, .6); u = np.linspace(0, e, 26); th = np.pi * 1.02 * u
            P = np.stack([sx * (r * .6 + w * np.clip(np.sin(th), 0, 1) ** .8), .12 + H * .50 * (np.cos(th) - 1) + .55 * H * np.sin(th) * .55, -.32 * u * H + rng.normal(0, .03) + 0 * u], 1); p, t, uv = tube(P, .058 * np.interp(u, [0, .1, .6, 1], [.8, 1, .85, .45]), 9); W.add(f(p), t, uv, **bone)
d = at(.6) - at(1.6); d /= np.linalg.norm(d); c = at(1.5); c[1] = gy(c[0], c[2]) + .42; Q = basis(d + np.array([0, -.10, 0])); f = lambda q: q @ Q.T + c; a = np.linspace(0, 2 * np.pi, 30, endpoint=False); u = np.linspace(0, 1, 34)
w = np.interp(u, [0, .05, .16, .30, .45, .75, 1], [.18, .52, .80, .66, .36, .20, .05]); h = np.interp(u, [0, .05, .16, .30, .45, .75, 1], [.20, .46, .62, .44, .24, .13, .04])
p, t, uv = loft([np.stack([q * np.cos(a) * (1 - .22 * np.exp(-((v - .28) / .05) ** 2) * (np.abs(np.cos(a)) > .75)), g * np.sin(a) * (1 - .25 * (np.sin(a) > 0) * np.exp(-((v - .36) / .07) ** 2)) + .10 * np.sin(np.pi * v), 0 * a - 1.2 + 3.4 * v], 1) for v, q, g in zip(u, w, h)]); p += .02 * np.stack([fbm(p[:, 2] * 3, p[:, 1] * 4, 3, 5)] * 3, 1); W.add(f(p), t, uv, **bone)
for sx in (1, -1):
    P = catmull([(sx * .74, -.12, -.7), (sx * .98, -.34, .3), (sx * .78, -.42, 1.4), (sx * .16, -.40, 2.5)], 30); p, t, uv = tube(P, np.interp(u[:30] * 34 / 30, [0, .3, 1], [.13, .11, .05]), 9); W.add(f(p), t, uv, **bone); p, t, uv = torus((sx * .66, .06, -.12), .17, .06, 0, 20, 8); W.add(f(p), t, uv, **bone)
W.save("bones")
# --- vents: knobbly chimneys; colour g = 1 near the hot mouths -------------------------------------------------------------------------------
V = Mesh(); mouths = []
for x, z, H, r0 in ((7.3, -2.9, 2.3, .42), (8.4, -3.9, 3.5, .60), (6.9, -4.2, 1.4, .34), (9.6, -2.7, 1.8, .44), (-10.5, -9.5, 3.0, .6), (15.5, -8.5, 5.5, .9)):
    n = 46; a = np.linspace(0, 2 * np.pi, 30, endpoint=False); q = np.linspace(0, 1, n); y0 = gy(x, z) - .25; lean = rng.normal(0, .10, 2) * H; R = []
    for v in q:
        r = r0 * (1.25 * (1 - v) ** 1.7 + .36 + .10 * np.sin(v * 23 + x)) * (1 + .30 * fbm(np.cos(a) * 1.7 + x, np.sin(a) * 1.7 + v * H * 2.2, 4, 31)); r = r * (1 if v < .985 else .72); R.append(np.stack([x + lean[0] * v**1.5 + r * np.cos(a), 0 * a + y0 + v * (H + .25), z + lean[1] * v**1.5 + r * np.sin(a)], 1))
    p, t, uv = loft(R); V.add(p, t, uv * [3, H], col=np.stack([1 + 0 * uv[:, 1], sstep(.86, 1, uv[:, 1]), 0 * uv[:, 1], 0 * uv[:, 1]], 1)); mouths.append((x + lean[0], y0 + H + .22, z + lean[1], r0))
V.save("vents"); P = Mesh()                                                                                                         # smoke: camera-facing puffs, uv1 = age offset, seed, size
for x, y, z, r in mouths:
    for k in range(34): P.add(np.tile([x, y, z], (4, 1)), [(0, 2, 1), (0, 3, 2)], [(-1, -1), (1, -1), (1, 1), (-1, 1)], u1=(k / 34, rng.random(), r, rng.random()), n=np.tile([0, 1., 0], (4, 1)), orient=False)
P.save("smoke")
# --- flora, swaying: uv1 = sway height, seed, kind, tip glow.  colour = (occlusion, kind, tint, 0)   kinds: 0 worm tube, .25 worm plume, .5 whip/fan, .75 sponge, 1 anemone ----
F = Mesh()
def addf(p, t, uv, base, kind, tint, seed, glow=0., orient=True): h = np.maximum(p[:, 1], 0); F.add(p + base, t, uv, u1=np.stack([h, 0 * h + seed, 0 * h + kind, glow * np.ones_like(h)], 1), col=(1, kind, tint, 0), orient=orient)
for cx, cz, n, sp in ((6.4, -2.7, 34, .55), (7.9, -2.3, 26, .5), (7.7, -4.9, 30, .6), (5.9, -4.3, 16, .4), (-9.6, -8.6, 24, .6), (14.2, -7.4, 26, .8)):
    for _ in range(n):
        x, z = cx + rng.normal(0, sp), cz + rng.normal(0, sp); b = np.array([x, gy(x, z) - .04, z]); H = rng.uniform(.35, 1.15); r = rng.uniform(.013, .024); l = rng.normal(0, .13, 2) * H; u = np.linspace(0, 1, 9); c = np.stack([l[0] * u**1.6 * H, H * u, l[1] * u**1.6 * H], 1); sd = rng.random()
        p, t, uv = tube(c, r * (1 + .10 * np.sin(u * 40)), 7); addf(p, t, uv, b, 0, rng.random(), sd); L = rng.uniform(.07, .15); c2 = c[-1] + np.stack([.25 * l[0] * u * L, L * u, .25 * l[1] * u * L], 1); p, t, uv = tube(c2, r * np.interp(u, [0, .25, .7, 1], [.7, 1.5, 1.35, .25]), 8); addf(p, t, uv, b, .25, rng.random(), sd)
def branch(p0, d, L, r, depth, out):
    u = np.linspace(0, 1, 7); bend = rng.normal(0, .16, 3) * L; c = p0 + np.outer(u, d) * L + np.outer(u**2, bend); c[:, 2] = p0[2] + (c[:, 2] - p0[2]) * .35; out.append((c, r * (1 - .45 * u), depth))
    if depth:
        for k in range(rng.integers(2, 4)): f = rng.uniform(.35, 1); e = d + np.array([rng.normal(0, .75), rng.uniform(0, .35), rng.normal(0, .2)]); branch(c[int(f * 6)], e / np.linalg.norm(e), L * rng.uniform(.55, .8), r * .62, depth - 1, out)
for x, z, H, tint in ((-3.3, 5.2, .62, .1), (4.4, 4.7, .75, .6), (-6.3, 4.6, 1.1, .8), (6.9, 4.9, 1.2, .2), (-5.2, 2.2, .8, .5), (6.6, 2.5, .95, .9), (-4.6, -2.8, .7, .3), (4.4, -2.9, .7, .7), (-7.6, 6.2, 1.5, .4), (10.3, 3.2, 1.4, .1), (2.9, -6.6, 1.0, .5), (-2.4, -7.0, 1.1, .9)):    # sea fans
    o = []; branch(np.zeros(3), np.array([0, 1., 0]), H * .42, .016 * H + .006, 4, o); Q = rot(rng.uniform(-.9, .9) + np.arctan2(x, z)); b = np.array([x, gy(x, z) - .03, z]); sd = rng.random()
    for c, r, dp in o: p, t, uv = tube(c, r, 6 if dp > 1 else 4, (0, 0, 1)); addf(p @ Q.T, t, uv, b, .5, tint, sd, 1. * (dp == 0) * uv[:, 1])
for _ in range(44):                                                                                                              # sea whips
    g, r = rng.uniform(0, 6.28), rng.uniform(3.2, 12); x, z = r * np.sin(g), r * np.cos(g)
    if z > ledge_edge(x) - .4 or (abs(x) < 2.4 and z > 0): continue
    H = rng.uniform(.5, 1.9); u = np.linspace(0, 1, 26); cur = rng.uniform(.6, 1.7); an = rng.uniform(0, 6.28); c = np.stack([np.cos(an) * H * .18 * np.sin(u * cur * 3), H * u, np.sin(an) * H * .18 * np.sin(u * cur * 3)], 1); p, t, uv = tube(c, .011 * (1 - .7 * u), 5); addf(p, t, uv, np.array([x, gy(x, z) - .03, z]), .5, rng.random(), rng.random(), sstep(.55, 1, uv[:, 1]))
for x, z, s in ((-3.0, 3.5, .30), (3.3, 3.4, .26), (-4.9, .9, .36), (5.0, .4, .42), (-3.2, -4.0, .33), (3.9, -4.6, .36), (-6.0, -2.4, .5), (7.7, 3.6, .55)):       # glass sponge vases
    a = np.linspace(0, 2 * np.pi, 26, endpoint=False); q = np.r_[np.linspace(0, 1, 16), np.linspace(.98, .3, 8)]; ins = np.r_[np.zeros(16), np.full(8, .03)]
    R = [np.stack([(np.interp(v, [0, .15, .6, 1], [.10, .16, .30, .36]) - i) * s * 1.3 * np.cos(a) * (1 + .10 * np.sin(5 * a + 4 * v)), 0 * a + v * s * 1.8, (np.interp(v, [0, .15, .6, 1], [.10, .16, .30, .36]) - i) * s * 1.3 * np.sin(a) * (1 + .10 * np.sin(5 * a + 4 * v))], 1) for v, i in zip(q, ins)]
    p, t, uv = loft(R); addf(p, t, uv, np.array([x, gy(x, z) - .03, z]), .75, rng.random(), rng.random())
for x, z, s in ((1.75, 1.1, .085), (-1.35, 1.9, .07), (-2.1, -.7, .09), (1.6, -1.5, .08), (2.9, 1.3, .12), (-3.4, 1.8, .13), (-1.0, -2.6, .10), (2.6, 2.9, .10), (-2.4, 4.1, .12)):          # anemones
    b = np.array([x, gy(x, z) - .01, z]); sd = rng.random(); tn = rng.random(); p, t, uv = tube([(0, 0, 0), (0, s * .5, 0), (0, s * 1.05, 0)], [s * .62, s * .42, s * .58], 14); addf(p, t, uv, b, 1, tn, sd)
    for k in range(46): g = k * 2.39996; q = np.sqrt((k + .5) / 46); d = np.array([np.cos(g) * q, 0, np.sin(g) * q]); u = np.linspace(0, 1, 7)[:, None]; c = d * s * .5 + [0, s, 0] + u * (d * s * 1.15 + [0, s * (1.15 - .7 * q), 0]) - u**2 * [0, s * .35 * q, 0]; p, t, uv = tube(c, s * .055 * (1 - .55 * u[:, 0]), 4); addf(p, t, uv, b, 1, tn, sd, uv[:, 1])
F.save("flora")
