"""Things around the cruiser: escorts, fighters, ice boulders, dust, stars, engine plumes, glow sprites. Run after hull.py."""
import sys
from shiplib import *
import hull as H
sys.path.insert(0, "../../scripts"); import orbpath
rng = np.random.default_rng(99)
ESC = [((-128, -22, 232), .30, 0), ((196, 34, 205), .36, .35), ((74, -46, 345), .20, .7), ((-300, 62, 130), .22, .5)]
def irr_table():
    """light from the whole sky on a surface facing n (8 x 16 directions fitted with 2nd order harmonics)"""
    c = np.load("../build/tex/sky_unity.npy")[::8, ::8]; h, w = c.shape[:2]; a, e = np.meshgrid(((np.arange(w) + .5) / w - .5) * 2 * PI, ((np.arange(h) + .5) / h - .5) * PI); d = np.stack([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)], -1).reshape(-1, 3); W = (np.cos(e) * (PI / h) * (2 * PI / w)).reshape(-1); c = c.reshape(-1, 3)
    return lambda n: np.stack([np.maximum(n @ d.T, 0) @ (c[:, k] * W) / PI for k in range(3)], -1)
def escorts():
    H.DENS = .10; H.LIGHTS.clear(); M = Mesh(); H.mainhull(M); H.decks_far(M); H.tower(M); [H.nacelle(M, s) for s in (-1, 1)]; H.stern(M); a = M.arrays(); f = irr_table(); q = np.round(a["n"] * 6) / 6; u, inv = np.unique(q, axis=0, return_inverse=True); q = f(u / np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-6))[inv.reshape(-1)]; a["c"][:, :3] = q * 1.0 + .012; L = np.array(H.LIGHTS); O = Mesh(); G = []
    for p, s, ph in ESC: u2 = np.concatenate([np.broadcast_to(p, (len(a["p"]), 3)), np.full((len(a["p"]), 1), 5 + ph)], 1); O.append(a, np.eye(3), p, s); O.u2[-1] = u2; g = L.copy(); g[:, :3] = g[:, :3] * s + p; g[:, 6] *= s * 1.2; G.append(g[g[:, 6] > .45])
    O.save("escorts"); return np.concatenate(G)
def fighter(M, off, ph, kind):
    """points along +z, about 9 m long; vertex position is local, the shader flies it"""
    k = dict(code=6 + kind + ph, orient=True, smooth=False); o = np.array(off, float); sec = lambda z, w, h, y=0: [(-w, y, z), (-w * .55, y + h, z), (w * .55, y + h, z), (w, y, z), (w * .5, y - h * .7, z), (-w * .5, y - h * .7, z)]
    put(M, loft([sec(-3.6, .7, .55), sec(-2.5, .95, .72), sec(.2, .85, .7), sec(2.2, .55, .45), sec(4.2, .22, .18), sec(5.0, .05, .05)]), 0, H.LIGHT, t=o, **k); put(M, loft([sec(-.3, .34, .10, .62), sec(.4, .40, .42, .55), sec(1.5, .33, .30, .42), sec(2.3, .12, .06, .34)]), 9, (.4, .6, .8), t=o, **k)
    for sx in (-1, 1):
        w = lambda x, z0, z1, y, t: [(sx * x, y - t, z0), (sx * x, y + t, z0 + .2), (sx * x, y + t, z1 - .4), (sx * x, y - t, z1)]; put(M, loft([w(.7, -3.0, 1.6, 0, .13), w(2.4, -3.1, -.2, -.22, .09), w(4.3, -3.3, -1.6, -.5, .04)]), 0, H.GREY, t=o, **k); put(M, loft([w(2.5, -3.0, -.4, -.12, .05), w(3.2, -3.1, -.8, -.22, .05)]), 2, H.RED, t=o, **k); put(M, H.lathe([(.30, -4.3), (.42, -3.9), (.46, -2.2), (.34, .4), (.28, .5), (.01, .3)], 14), 1, H.DARK, H.AXZ, o + [sx * 1.15, .12, 0], **k); put(M, H.lathe([(.01, -4.2), (.30, -4.22)], 14), 7, H.CYAN, H.AXZ, o + [sx * 1.15, .12, 0], a=2., **k); put(M, H.lathe([(.05, -1.8), (.06, 1.6), (.03, 1.7)], 8), 4, H.STEEL, H.AXZ, o + [sx * 4.3, -.5, 0], **k); put(M, loft([[(sx * .6, .4, -3.3), (sx * .7, .4, -1.6), (sx * .75, .42, -1.6), (sx * .65, .42, -3.3)], [(sx * 1.0, 1.7, -3.9), (sx * 1.0, 1.7, -3.1), (sx * 1.04, 1.7, -3.1), (sx * 1.04, 1.7, -3.9)]]), 2, H.RED, t=o, **k)
SQ = [((0, 0, 0), 0), ((-9, -1.5, -9), 0), ((9, 1, -9), 0)]
def fighters():
    M = Mesh(); G = []
    for kind, phs in ((0, (.05, .55)), (1, (.30, .72))):
        for ph in phs:
            for off, _ in SQ: fighter(M, off, ph, kind); G += [(*np.add(off, (sx * 1.15, .12, -4.6)), .35, .75, 1., 3.4, 6 + kind + ph) for sx in (-1, 1)]
    a = M.arrays(); a["c"][:, :3] = irr_table()(a["n"]) + .01; save("fighters", **a); return np.array(G)
def rock(seed, n):
    v = np.stack(np.meshgrid(*[np.linspace(-1, 1, n)] * 2, indexing="ij"), -1).reshape(-1, 2); P, T = [], []; t = grid_tris(n, n)
    for k in range(6): ax = k // 2; s = 1 if k % 2 else -1; q = np.insert(np.tan(v * PI / 4), ax, s, 1); T.append((t if s * (1 if ax != 1 else -1) > 0 else t[:, ::-1]) + len(P) * n * n); P.append(q / np.linalg.norm(q, axis=1, keepdims=True))
    d = np.concatenate(P); T = np.concatenate(T); g = np.random.default_rng(seed); n3 = lambda p, s: (noise(p[:, 0] + 7 * s, p[:, 1] + .7 * p[:, 2], s) + noise(p[:, 2] - 3 * s, p[:, 0] * .8 + p[:, 1], s + 1) + noise(p[:, 1] + 2 * s, p[:, 2] - .7 * p[:, 0], s + 2)) / 3; r = 1 + .55 * n3(d * 1.1, seed) + .30 * n3(d * 2.3, seed + 9) + .13 * n3(d * 5.1, seed + 18) + .06 * n3(d * 11, seed + 27)
    for _ in range(9): c = unit(g.normal(0, 1, 3)); h = g.uniform(.62, .86); r = np.minimum(r, h / np.maximum(d @ c, 1e-3)) if g.random() < .75 else r
    p = d * r[:, None] * np.array([1, g.uniform(.6, .9), g.uniform(.8, 1.3)]); cr = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); T = np.where((np.einsum("ij,ij->i", cr, p[T].mean(1)) < 0)[:, None], T[:, ::-1], T); return p, T
def route(x, y):
    """where a boulder goes: it streams along z and swings out ahead of the player (same formula as ShipRock.shader)"""
    z = np.linspace(-330, 330, 90); w = np.clip((y + 20) / 10, 0, 1); w = w * w * (3 - 2 * w); return np.stack([x + (-1 if x < 0 else 1) * .60 * (z + np.sqrt(z * z + 900)) * w, 0 * z + y, z], 1)
def rocks():
    M = Mesh(); B = [[rock(s, n) for s in range(7)] for n in (26, 14, 7)]; N = 0
    while N < 620:
        x, y, z = rng.uniform(-330, 330), rng.uniform(-150, 70), rng.uniform(-330, 330); s = .55 * np.exp(rng.exponential(.95)); s = min(s, 11)
        if (abs(x) < 62 + s and y > -34 - s) or (y > -24 and rng.random() < .80) or np.hypot(x, y) < 40 or orbpath.blocks(route(x, y)[:, None] + 1.6 * s * np.array([(0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)])).max() > .02: continue
        d = np.hypot(x, y + 0); p, t = B[0 if s > 3.5 and d < 170 else 1 if s > 1.3 else 2][rng.integers(7)]; c = np.array([(.62, .66, .72), (.50, .47, .45), (.74, .80, .88), (.40, .37, .36)][rng.integers(4)]) * rng.uniform(.8, 1.1); M.add(p * s, t, np.tile((s, 0), (len(p), 1)), u1=(*c, rng.random()), u2=(x, y, z, rng.random()), col=(1, 1, 1, 0), orient=False); N += 1
    M.save("rocks")
def quads(cnt, **k): q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1.)]); t = (np.arange(cnt)[:, None, None] * 4 + np.array([[0, 2, 1], [0, 3, 2]])).reshape(-1, 3); return {**{a: np.repeat(v, 4, 0) for a, v in k.items()}, "u0": np.tile(q, (cnt, 1)), "i": t}
def stars(N=7000):
    d = rng.normal(0, 1, (N * 4, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); ax = unit(np.array([.38, .72, -.35])); keep = rng.random(len(d)) < .22 + .78 * np.exp(-((d @ ax) / .32) ** 2); d = d[keep][:N]; N = len(d); m = rng.pareto(1.35, N) * .055 + .035; m = np.minimum(m, 2.2); t = rng.random(N); c = np.where(t[:, None] < .22, (1, .72, .48), np.where(t[:, None] < .6, (1, .95, .88), (.68, .80, 1.))); z = np.zeros((N, 4)); save("stars", **quads(N, p=d, n=d * 0 + [0, 1, 0], u1=np.c_[c * m[:, None], m], u2=np.c_[rng.random((N, 1)), z[:, 1:]], c=z))
def dust(N=2600): h = rng.uniform(-.5, .5, (N, 3)); z = np.zeros((N, 4)); save("dust", **quads(N, p=h, n=h * 0 + [0, 1, 0], u1=np.c_[rng.uniform(.0016, .006, N), rng.random((N, 2)), rng.random(N)], u2=z, c=z))
def plumes():
    M = Mesh(); H_ = lambda c, r, L, k: [M.add(p, t, uv, u1=(*c, 0), u2=(r, L, q, k), col=(1, 1, 1, 1), orient=False) for q in (1., .55) for p, t, uv in [(lambda g: (g[0] @ AXZ.T + c, g[1], np.stack([g[2][:, 0], g[2][:, 1]], 1)))(loft([np.stack([rr * np.cos(a), 0 * a - z, rr * np.sin(a)], 1) for z, rr in [(L * f * (1 if q == 1 else .7), r * q * (1 - f) ** .7 * (1 + .25 * np.sin(PI * min(f * 4, 1))) + .02) for f in np.linspace(0, 1, 26)] for a in [np.linspace(0, 2 * PI, 40, endpoint=False)]], False))]]
    for sx in (-1, 1): H_(np.array([sx * H.NX, H.NY, -65.]), 3.35, 95., .1 + .3 * (sx > 0))
    for x, y, r in ((0, -14, 4.0), (-10.5, -14.2, 2.95), (10.5, -14.2, 2.95)): H_(np.array([x, y, -103.]), r, 26 * r, .5)
    M.save("plumes")
def glow(extra):
    L = np.concatenate([np.load("../build/mesh/lights.npy")] + extra); n = len(L); save("glow", **quads(n, p=L[:, :3], n=L[:, :3] * 0 + [0, 1, 0], u1=L[:, 3:7], u2=np.c_[np.zeros((n, 3)), L[:, 7]], c=np.zeros((n, 4))))
if __name__ == "__main__": stars(); dust(); rocks(); plumes(); g = fighters(); glow([escorts(), g])
