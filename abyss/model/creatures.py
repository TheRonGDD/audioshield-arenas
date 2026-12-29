"""All animated life. Meshes hold each animal in its own local space; per-animal data rides in uv1/uv2 and the
shaders place and animate them on the GPU, so nothing costs CPU time in game."""
from abysslib import *
rng = np.random.default_rng(7)


def body(length, prof, nz, m, k=2.2):
    """fish-like loft, nose at +z. prof(s) -> half width, top height, bottom height; s 0 nose .. 1 tail root"""
    a = np.linspace(0, 2 * np.pi, m, endpoint=False); s = (1 - np.cos(np.linspace(0, np.pi, nz))) / 2; R = []
    for q in s:
        w, t, b = prof(q); ca, sa = np.cos(a), np.sin(a); e = 2 / k
        x = w * np.sign(sa) * np.abs(sa) ** e; y = np.where(ca > 0, t * np.abs(ca) ** e, -b * np.abs(ca) ** e); R.append(np.stack([x, y, 0 * a + length * (.5 - q)], 1) )
    p, t, uv = loft(R); uv = np.stack([1 - np.abs(uv[:, 0] * 2 - 1), uv[:, 1]], 1); return p, t, uv[:, ::-1]     # u nose->tail, v 0 belly .. 1 back


def sheet(root, tip, n=6, m=4):
    """fin: ruled surface from root curve to tip curve (both (k,3)), returns p, t, uv"""
    A, B = catmull(root, n), catmull(tip, n); w = np.linspace(0, 1, m)[None, :, None]; P = A[:, None] * (1 - w) + B[:, None] * w
    return P.reshape(-1, 3), grid_tris(n, m), np.stack(np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n)), -1).reshape(-1, 2)


# colour channel for fish: (part, tint, glow, flex)  part: 0 body, .5 fin, 1 eye
def make_fish(L, w, t, b, nz, m, tail=.30, dorsal=.16, eye=.045, depth_pos=.35):
    f = Mesh(); pk = depth_pos
    env = lambda q: np.interp(q, [0, .04, .12, pk, .7, .9, 1], [.06, .30, .62, 1, .52, .20, .16])
    P = lambda q: (w * L * env(q) * (1 - .25 * sstep(.6, 1, q)) + 1e-4, t * L * env(q) + 1e-4, b * L * env(q) + 1e-4)
    p, tr, uv = body(L, P, nz, m); f.add(p, tr, uv, col=(0, 0, 0, 0)); z = lambda q: L * (.5 - q)
    fin = lambda r, tp, n=5, mm=3: f.add(*sheet(np.array(r) * L, np.array(tp) * L, n, mm), col=(.5, 0, 0, 0), orient=False)
    fin([(0, .02, -.49), (0, 0, -.50), (0, -.02, -.49)], [(0, tail * .62, -.5 - tail * .85), (0, 0, -.5 - tail * .38), (0, -tail * .62, -.5 - tail * .85)], 7, 4)
    y = t * env(.35); fin([(0, t * env(.30), .20), (0, t * env(.45), .05), (0, t * env(.62), -.12)], [(0, y + dorsal * .75, .10), (0, y + dorsal * .7, -.04), (0, t * env(.66) + dorsal * .3, -.18)])
    fin([(0, -b * env(.62), -.12), (0, -b * env(.72), -.22), (0, -b * env(.8), -.30)], [(0, -b * env(.62) - dorsal * .6, -.20), (0, -b * env(.72) - dorsal * .4, -.27), (0, -b * env(.8) - dorsal * .15, -.33)])
    for s in (1, -1):
        x = w * env(.28) * .95 * s; fin([(x, -.02, .21), (x, -.03, .19), (x, -.045, .18)], [(x + .09 * s, -.03, .06), (x + .10 * s, -.06, .05), (x + .07 * s, -.09, .07)], 4, 3)
        q = .105; p, tr, uv = sphere((w * env(q) * .80 * s * L, t * .22 * L * env(q), z(q)), eye * L, 8, 6); f.add(p, tr, uv, col=(1, 0, 0, 0))
    return f.arrays()


def school(m, proto, L, n, sid, spread, band, count_scale=(.75, 1.25), glow=0):
    """uv1 = school id, seed, scale, music band; uv2 = offset in school (xyz), phase"""
    c = proto['c'].copy(); c[:, 2] = glow; proto = dict(proto, c=c)
    for k in range(n):
        d = rng.normal(0, 1, 3); d = d / np.linalg.norm(d) * rng.random() ** .45 * np.array(spread)
        m.append(proto, u1=(sid, rng.random(), rng.uniform(*count_scale), band), u2=(*d, rng.random()))


silver = make_fish(.26, .062, .105, .115, 13, 10)                    # slender silver schooling fish
lantern = make_fish(.085, .085, .125, .14, 9, 8, eye=.085, tail=.26)    # tiny lanternfish, belly lights
deep = make_fish(.62, .085, .20, .22, 22, 14, tail=.24, dorsal=.14, eye=.05)   # deep-bodied slow swimmer
F = Mesh()
for sid, n in ((0, 90), (1, 80), (2, 70)): school(F, silver, .26, n, sid, (1.9, .85, 2.3), .05 + .1 * sid)
for sid, n in ((3, 130), (4, 130), (5, 110)): school(F, lantern, .085, n, sid, (1.3, .7, 1.5), .45 + .12 * (sid - 3), glow=1)
for sid in (6, 7): school(F, deep, .62, 7, sid, (2.4, 1.0, 2.6), .2, (.8, 1.35))
F.save("fish")

# --- crabs: x is sideways (walking direction). uv1 = leg index, t along leg, side, claw;  uv2 = per crab -----------------
C = Mesh(); a = np.linspace(0, 2 * np.pi, 26, endpoint=False)
R = []
for q in np.linspace(0, np.pi, 11):                                    # carapace: broad domed shell with a toothed rim
    s, c = np.sin(q), np.cos(q); w = .098 * s ** .75 * (1 + .10 * np.cos(2 * a) + (.05 * np.abs(np.sin(6.5 * a)) if abs(c) < .45 else 0)); w2 = w * (.78 + .10 * np.sin(a))
    R.append(np.stack([w * np.cos(a), .105 + (.043 if c > 0 else .028) * c * np.ones_like(a), w2 * np.sin(a)], 1))
p, t, uv = loft(R, False); p[:, 1] += .004 * fbm(p[:, 0] * 45, p[:, 2] * 45, 3, 5) * (p[:, 1] > .1); C.add(p, t, uv, u1=(-1, 0, 0, 0), col=(0, .6, 0, 0))
for _ in range(34):                                                     # tubercles
    g, r = rng.uniform(0, 2 * np.pi), .085 * rng.random() ** .6; x, z = r * np.cos(g), r * .8 * np.sin(g); y = .105 + .043 * np.sqrt(max(0, 1 - (r / .1) ** 2)); p, t, uv = sphere((x, y, z), .0045 + .003 * rng.random(), 6, 4); C.add(p, t, uv, u1=(-1, 0, 0, 0), col=(0, .9, 0, 0))
for s in (1, -1):
    p, t, uv = tube([(s * .022, .118, .066), (s * .026, .135, .080)], .0045, 6); C.add(p, t, uv, u1=(-1, 0, 0, 0), col=(0, .5, 0, 0))
    p, t, uv = sphere((s * .027, .139, .083), .0085, 8, 6); C.add(p, t, uv, u1=(-1, 0, 0, 0), col=(1, 0, 0, 0))
    for k in range(4):                                                   # walking legs: hip, knee up, foot down
        g = np.radians([32, 8, -16, -40][k]); d = np.array([np.cos(g) * s, 0, np.sin(g)]); L = [.88, 1.05, 1.05, .86][k]
        pts = np.array([d * .075 + [0, .098, 0], d * (.075 + .055 * L) + [0, .135, 0], d * (.075 + .135 * L) + [0, .152, 0], d * (.075 + .195 * L) + [0, .095, 0], d * (.075 + .235 * L) + [0, .035, 0], d * (.075 + .25 * L) + [0, .0, 0]])
        P = catmull(pts, 22); tt = np.linspace(0, 1, 22); rad = np.interp(tt, [0, .1, .32, .40, .46, .72, .78, 1], [.010, .0125, .0125, .0075, .0105, .0085, .0055, .0012])
        p, t, uv = tube(P, rad, 8); C.add(p, t, uv, u1=np.stack([0 * uv[:, 1] + k + (4 if s < 0 else 0), uv[:, 1], 0 * uv[:, 1] + s, 0 * uv[:, 1]], 1), col=(0, .75, 0, 0))
    big = 1.18 if s > 0 else .95                                          # claws
    P = catmull(np.array([(s * .070, .100, .052), (s * .115, .108, .082), (s * .125, .108, .125), (s * .098, .104, .158)]), 14); u = np.linspace(0, 1, 14)
    p, t, uv = tube(P, .0125 + .006 * np.sin(np.pi * u) ** 2, 8); C.add(p, t, uv, u1=np.stack([0 * uv[:, 1] - 2, uv[:, 1] * .6, 0 * uv[:, 1] + s, 0 * uv[:, 1]], 1), col=(0, .8, 0, 0))
    for f, (pt, r0) in enumerate((([(.098, .104, .150), (.088, .108, .180), (.070, .110, .212), (.048, .106, .236)], .024), ([(.082, .104, .186), (.060, .102, .196), (.044, .102, .214), (.040, .104, .232)], .0135))):
        P = catmull(np.array(pt) * [s, 1, 1], 14); p, t, uv = tube(P, r0 * big * np.interp(u, [0, .25, .5, 1], [.55, 1, .78, .10]), 9)
        C.add(p, t, uv, u1=np.stack([0 * uv[:, 1] - 2, .6 + .4 * uv[:, 1], 0 * uv[:, 1] + s, 0 * uv[:, 1] + (f == 1)], 1), col=(0, 1., 0, 0))
crab = C.arrays(); X = Mesh()                                               # uv2 = home x, home z, heading, seed + 10*scale
for x, z, h, sc in ((-1.9, 2.6, .5, 1.1), (2.2, 2.1, -.7, 1.25), (-2.9, .4, 1.5, .9), (3.4, .2, 1.9, 1.5), (1.7, -2.2, 2.7, 1.0), (-2.3, -2.4, -2.2, 1.35), (-4.4, 3.2, .2, 1.8),
                    (4.7, 3.4, -.3, 1.1), (-5.6, -.8, 1.2, 1.2), (5.9, -1.8, 1.7, 2.1), (.4, 4.6, .1, .95), (-1.2, -4.6, 3.0, 1.6), (3.1, -5.0, 2.6, .9), (-7.4, 2.4, .8, 1.5)):
    X.append(crab, u2=(x, z, h, np.floor(sc * 10 + .5) + rng.random() * .98))
X.save("crabs")

# --- jellyfish: uv1 = radial t, angle, part (0 bell, 1 tentacle, 2 oral arm), seed ; uv2 = home xyz, scale ----------------------
def jelly():
    J = Mesh(); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); R = []; T = np.concatenate([np.linspace(.01, 1, 13), np.linspace(.96, .3, 6)])
    for k, q in enumerate(T):
        y = .62 * np.sqrt(max(0, 1 - q**2.4)) if k < 13 else -.02 + .30 * (1 - q); r = q * (1 + (.035 * np.cos(16 * a) if k > 8 else 0)); R.append(np.stack([r * np.cos(a), 0 * a + y, r * np.sin(a)], 1))
    p, t, uv = loft(R, False); J.add(p, t, uv, u1=np.stack([np.hypot(p[:, 0], p[:, 2]), uv[:, 0], 0 * p[:, 0], 0 * p[:, 0]], 1), col=(0, 0, 1, 0), orient=False)
    for k in range(18):
        g = 2 * np.pi * k / 18; s = np.linspace(0, 1, 26); P = np.stack([np.cos(g) * .97 + 0 * s, -s * (3.2 + 1.3 * np.sin(k * 2.4)), np.sin(g) * .97 + 0 * s], 1); p, t, uv = tube(P, .016 * (1 - .8 * s), 4, (1, 0, 0))
        J.add(p, t, uv, u1=np.stack([uv[:, 1], 0 * uv[:, 1] + g / 6.283, 0 * uv[:, 1] + 1, 0 * uv[:, 1]], 1), col=(0, 0, 1, 0))
    for k in range(5):
        g = 2 * np.pi * k / 5 + .3; s = np.linspace(0, 1, 30); e = np.linspace(-1, 1, 5); S, E = np.meshgrid(s, e, indexing='ij'); w = .16 * (1 - .7 * S); fr = .07 * np.sin(S * 34 + E * 2) * np.abs(E)
        P = np.stack([np.cos(g) * .22 - np.sin(g) * E * w + np.cos(g) * fr, .20 - S * 2.3, np.sin(g) * .22 + np.cos(g) * E * w + np.sin(g) * fr], -1).reshape(-1, 3)
        J.add(P, grid_tris(30, 5), np.stack([E * .5 + .5, S], -1).reshape(-1, 2), u1=np.stack([S.reshape(-1), 0 * P[:, 0] + g / 6.283, 0 * P[:, 0] + 2, 0 * P[:, 0]], 1), col=(0, 0, 1, 0), orient=False)
    return J.arrays()
j = jelly(); X = Mesh()
for h, s in (((-9, 4.2, 14), .55), ((-6, 6.6, 19), .8), ((9.5, 5.4, 13), .6), ((13, 3.5, 7), .45), ((-13, 5.0, 5), .7), ((7, 9.0, 22), 1.0), ((-11, 7.5, -7), .5), ((11, 6.0, -9), .6), ((-17, 9, 20), 1.1)):
    u1 = j['u1'].copy(); u1[:, 3] = rng.random(); X.append(j, u1=u1, u2=(*h, s))
X.save("jelly")

# --- marine snow: 9000 quads. position = home in a 14 m box, uv0 = corner, uv1 = size, seed, tint, drift -----------------------------
n = 9000; h = rng.uniform(-.5, .5, (n, 3)); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float); sz = np.where(rng.random(n) < .06, rng.uniform(1.9, 3.4, n), rng.uniform(.5, 1.6, n))
X = Mesh(); i = np.arange(n)[:, None] * 4; T = np.concatenate([i + [0, 2, 1], i + [0, 3, 2]]); d = np.stack([sz, rng.random(n), rng.random(n), rng.random(n)], 1)
X.add(np.repeat(h, 4, 0), T, np.tile(q, (n, 1)), u1=np.repeat(d, 4, 0), n=np.tile([0, 1., 0], (n * 4, 1)), orient=False); X.save("snow")
