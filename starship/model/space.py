"""Paints the planet, rings, moon and nebula, and composes the sky used as the light source (same maths as Space.cginc)."""
import sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import map_coordinates, gaussian_filter as gf, zoom
from PIL import Image
from shiplib import *
rng = np.random.default_rng(11); T = "../build/tex/"
def par(f, n, parts=24, w=6):
    c = np.linspace(0, n, parts + 1).astype(int)
    with ThreadPoolExecutor(w) as ex: return np.concatenate(list(ex.map(lambda k: f(slice(c[k], c[k + 1])), range(parts))))
def spec(h, w, beta, lo=1, hi=1e9, seed=0, stretch=1.):
    r = np.random.default_rng(seed); k = np.hypot(np.fft.fftfreq(w)[None] * w * stretch, np.fft.fftfreq(h)[:, None] * h * 2); a = np.where((k >= lo) & (k <= hi), np.maximum(k, 1e-9) ** -beta, 0); f = np.real(np.fft.ifft2(np.fft.fft2(r.normal(0, 1, (h, w))) * a)); return (f / f.std()).astype("f4")
def img(a, n): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(T + n)      # row 0 = south
def pick(t, stops):
    x = np.array([s[0] for s in stops]); c = np.array([s[1] for s in stops], float); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], -1).astype("f4")
def planet(H=1536):
    W = 2 * H; lat = ((np.arange(H) + .5) / H - .5) * PI; g = np.random.default_rng(4); jets = sum(a * np.sin(lat * f + p) for a, f, p in ((1., 9, .4), (.8, 17, 1.9), (.5, 29, .2), (.35, 47, 2.2))) ; jets = (jets * np.cos(lat) ** .5).astype("f4")
    psi = 1.0 * spec(H, W, 2.6, 5, 60, 1, .55) + .42 * spec(H, W, 2.0, 24, 300, 2, .7); LX, LY = np.meshgrid(np.arange(W, dtype="f4"), np.arange(H, dtype="f4")); band = np.abs(np.gradient(jets)); band = gf(band / band.max(), 6)[:, None]; psi *= (.35 + 1.1 * band) * 9
    for lo, la, rx, ry, s in ((.36, -.36, 150, 74, 46), (.60, -.40, 46, 27, 15), (.17, .47, 60, 30, -17), (.80, .22, 40, 22, -13), (.48, .60, 34, 20, 11), (.92, -.55, 52, 27, 15), (.05, -.62, 30, 18, 9), (.70, -.72, 34, 20, 9), (.27, .12, 30, 15, -9)):
        dx = (LX - lo * W + W / 2) % W - W / 2; dy = LY - (.5 + la / PI) * H; sc = H / 1536; psi += s * np.exp(-((dx / (rx * sc)) ** 2 + (dy / (ry * sc)) ** 2))
    vx = -np.gradient(psi, axis=0) + jets[:, None] * 1.5; vy = np.gradient(psi, axis=1); x, y = LX.copy(), LY.copy()
    def adv(s):
        px, py = LX[s].copy(), LY[s].copy()
        for _ in range(46): u = map_coordinates(vx, [py, px], order=1, mode="grid-wrap"); v = map_coordinates(vy, [py, px], order=1, mode="grid-wrap"); px -= u * 1.5; py -= v * 1.5
        return np.stack([px, py])
    c = np.linspace(0, H, 25).astype(int)
    with ThreadPoolExecutor(6) as ex: o = np.concatenate(list(ex.map(lambda k: adv(slice(c[k], c[k + 1])), range(24))), 1)
    px, py = o; la0 = (py / H - .5) * PI; det = spec(H, W, 1.7, 6, 700, 7, .35); d = map_coordinates(det, [py % H, px % W], order=1, mode="grid-wrap"); fine = spec(H, W, 1.3, 60, 1500, 8, .25); fd = map_coordinates(fine, [py % H, px % W], order=1, mode="grid-wrap")
    b = np.random.default_rng(9); knots = np.linspace(-PI / 2, PI / 2, 34); tone = np.interp(la0, knots, b.uniform(0, 1, 34)); tone = np.clip(tone + .10 * d + .04 * fd, 0, 1)
    col = pick(tone, ((0, (.30, .135, .075)), (.18, (.58, .27, .13)), (.38, (.80, .52, .30)), (.58, (.93, .77, .56)), (.78, (.97, .90, .77)), (1, (.72, .78, .80))))
    pol = sstep(.75, 1.25, np.abs(la0))[..., None]; col = col * (1 - pol) + col * np.array([.55, .72, .95]) * pol
    dx = (LX - .36 * W + W / 2) % W - W / 2; dy = LY - (.5 - .36 / PI) * H; q = np.sqrt((dx / (128 * H / 1536)) ** 2 + (dy / (60 * H / 1536)) ** 2); sp = sstep(1.05, .55, q + .10 * d)[..., None]; col = col * (1 - .8 * sp) + np.array([.74, .22, .10]) * (.85 + .16 * d[..., None]) * .8 * sp
    col = np.clip(col * (1 + .05 * fd[..., None]), 0, 1); h = d * .6 + fd * .4; img(np.dstack([np.sqrt(col), np.clip(.5 + h * .16, 0, 1)]), "planet.png"); print("planet", col.mean((0, 1)).round(2))
NEB = .064
R0, R1 = 1.24, 2.36
def rings(N=4096):
    r = np.linspace(R0, R1, N); f = lambda k, s: gf(np.random.default_rng(s).normal(0, 1, N), N / k, mode="nearest") * np.sqrt(N / k); a = .62 + .16 * f(60, 1) + .13 * f(240, 2) + .10 * f(900, 3) + .06 * f(2000, 4); w = lambda c, h, d: 1 - d * np.exp(-(np.abs(r - c) / h) ** 6)
    env = sstep(1.24, 1.42, r) * sstep(2.352, 2.344, r); a = np.clip(a, .08, 1) * env * (.35 + .65 * sstep(1.40, 1.55, r)) * w(1.93, .034, .97) * w(2.21, .008, .92) * w(2.05, .005, .7) * w(1.66, .007, .6) * w(1.52, .012, .5); t = np.clip(.5 + .24 * f(40, 5) + .14 * f(300, 6), 0, 1); c = pick(t, ((0, (.38, .33, .32)), (.4, (.66, .58, .52)), (.7, (.90, .82, .72)), (1, (.78, .86, .96)))); out = np.dstack([np.repeat(np.sqrt(c)[None], 4, 0), np.repeat(np.clip(a, 0, 1)[None], 4, 0)]); img(out, "rings.png"); print("rings", a.mean().round(2))
def moon(H=512):
    W = 2 * H; u, v = np.meshgrid((np.arange(W) + .5) / W * 2 * PI, ((np.arange(H) + .5) / H - .5) * PI); d = np.stack([np.cos(v) * np.sin(u), np.sin(v), np.cos(v) * np.cos(u)], -1); h = .5 * spec(H, W, 1.8, 3, 400, 21); g = np.random.default_rng(5)
    for k in range(420): c = unit(g.normal(0, 1, 3)); r = .015 + .22 * g.random() ** 7 + .03 * g.random() ** 2; q = np.arccos(np.clip(d @ c, -1, 1)) / r; h = h + np.where(q < 1, (q * q - 1) * 1.6, 0) * min(1, r * 14) + .8 * np.exp(-((q - 1.05) / .16) ** 2) * min(1, r * 14)
    s = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * .08; t = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * .08; al = np.clip(.52 + .09 * spec(H, W, 2.2, 2, 60, 22) + .035 * h, 0, 1); img(np.dstack([.5 + s, .5 + t, al]), "moon.png"); print("moon")
def nebula(H=2048):
    W = 2 * H; V = [gf(np.random.default_rng(30 + k).normal(0, 1, (96,) * 3), 1.1, mode="wrap") for k in range(3)]; V = [(v / v.std()).astype("f4") for v in V]
    def n3(p, k, o=6, f=5., rid=False):
        t, a = 0, .5
        for _ in range(o): n = map_coordinates(V[k], (p * f + 17.3 * k).reshape(-1, 3).T, order=1, mode="grid-wrap").reshape(p.shape[:-1]); t = t + a * ((1 - np.abs(n) * 1.3) if rid else n); a *= .52; f *= 2.03
        return t
    def f(s):
        v, u = np.meshgrid(((np.arange(H)[s] + .5) / H - .5) * PI, (np.arange(W) + .5) / W * 2 * PI - PI, indexing="ij"); d = np.stack([np.cos(v) * np.sin(u), np.sin(v), np.cos(v) * np.cos(u)], -1).astype("f4")
        w = np.stack([n3(d, k, 4, 3.) for k in range(3)], -1); p = d + .22 * w; ax = unit(np.array([.38, .72, -.35])); band = np.exp(-((d @ ax + .06 * w[..., 0]) / .30) ** 2); a = n3(p, 0, 7, 4.2); b = n3(p + 1.7, 1, 7, 5.5); du = n3(p * 1.0 + 3.1, 2, 7, 6.5, True)
        glow = np.clip(.42 + .55 * a, 0, 2) ** 1.8 * (.10 + 1.0 * band); h2 = np.clip(b * .9 - .1, 0, 2) ** 1.6 * (.12 + .9 * band); core = np.exp(-(np.arccos(np.clip(d @ vec(28, 14), -1, 1)) / .42) ** 2) * np.clip(.6 + .6 * a, 0, 2) ** 2
        c = glow[..., None] * np.array([.060, .085, .185]) + h2[..., None] * np.array([.230, .050, .120]) + core[..., None] * np.array([.17, .10, .13]) + (band ** 2)[..., None] * np.array([.030, .026, .034]); lane = np.clip((du - .52) * 3.2, 0, 1) * band; return (c * (1 - .82 * lane[..., None]) + np.array([.0022, .0030, .0060])).astype("f4")
    c = par(f, H); np.save(T + "nebula.npy", c[::4, ::4]); img(np.sqrt(np.clip(c / .7, 0, 1)), "nebula.png"); print("nebula", c.mean((0, 1)).round(3), np.percentile(c, 99).round(2))
def eq(tex, d):
    H, W = tex.shape[:2]; u = (np.arctan2(d[..., 0], d[..., 2]) / (2 * PI) + .5) * W - .5; v = (np.arcsin(np.clip(d[..., 1], -1, 1)) / PI + .5) * H - .5; return np.stack([map_coordinates(tex[..., k], [np.clip(v, 0, H - 1), u % W], order=1, mode="grid-wrap") for k in range(tex.shape[2])], -1)
rd = lambda n: np.asarray(Image.open(T + n)).astype("f4")[::-1] / 255
def compose(d, shape=True):
    """radiance of the whole sky for directions d, without the sun disc"""
    neb = rd("nebula.png") ** 2 * .7 * NEB; pl = rd("planet.png"); rg = rd("rings.png")[0]; ringf = lambda r: np.stack([np.interp((r - R0) / (R1 - R0), np.linspace(0, 1, len(rg)), rg[:, k], left=0, right=0) for k in range(4)], -1); c = eq(neb, d)
    b = d @ PC; q = b * b - (PC @ PC - 1); hit = (q > 0) & (b > 0); t = b - np.sqrt(np.maximum(q, 0)); P = d * t[..., None] - PC; n = P; nl = n @ SUN; up = RN; e1 = unit(np.cross(up, [0, 0, 1.])); e2 = np.cross(e1, up); loc = np.stack([n @ e1, n @ up, n @ e2], -1); al = eq(pl, loc)[..., :3] ** 2
    s = -(P @ RN) / (SUN @ RN); sh = ringf(np.linalg.norm(P + SUN * s[..., None], axis=-1))[..., 3] * (s > 0); mu = np.clip(-(n * d).sum(-1), 0, 1); lit = sstep(-.10, .30, nl) * np.clip(nl * .85 + .15, 0, 1); pc = al * SUNCOL * .40 * lit[..., None] * (1 - .8 * sh)[..., None] * (.35 + .65 * mu[..., None] ** .55) + np.array([.35, .55, 1.]) * ((1 - mu) ** 3 * sstep(-.25, .4, nl))[..., None] * .55; c = np.where(hit[..., None], pc, c)
    out = np.sqrt(np.maximum(PC @ PC - b * b, 0)); hal = np.exp(-np.maximum(out - 1, 0) / .018) * (~hit) * (b > 0) * sstep(-.3, .5, (d * b[..., None] - PC) @ SUN); c = c + hal[..., None] * np.array([.25, .42, .85]) * .55
    dn = d @ RN; tr = (PC @ RN) / np.where(np.abs(dn) < 1e-5, 1e-5, dn); X = d * tr[..., None] - PC; r = np.linalg.norm(X, axis=-1); g = ringf(r); front = (tr > 0) & (~hit | (tr < t)); bb = X @ SUN; inS = np.sqrt(np.maximum((X * X).sum(-1) - bb * bb, 0)); sha = np.where(bb < 0, sstep(.97, 1.02, inS), 1.); a = 1 - (1 - np.clip(g[..., 3], 0, .995)) ** (1 / np.clip(np.abs(dn) * 1.6 + .25, .25, 1)); a = a * front; ph = .55 + .45 * np.clip(d @ SUN, 0, 1) ** 4; rc = g[..., :3] ** 2 * (SUNCOL * (SUN @ RN + .25) * .30 * ph[..., None] * sha[..., None] + np.array([.10, .07, .05]) * .5); return c * (1 - a[..., None]) + rc * a[..., None]
def world(H=1024):
    W = 2 * H; u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); a = (u - .5) * 2 * PI; e = (v - .5) * PI; d = np.stack([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)], -1); c = compose(d); np.save(T + "sky_unity.npy", c.astype("f4"))
    ab = -(u - .5) * 2 * PI; db = np.stack([np.cos(e) * np.cos(ab), np.cos(e) * np.sin(ab), np.sin(e)], -1)[..., [0, 2, 1]]; np.save(T + "sky_world.npy", np.dstack([compose(db), np.ones((H, W))]).astype("f4")); t = np.maximum(c, 0) * 1.0; t = t * (2.51 * t + .03) / (t * (2.43 * t + .59) + .14); img(np.clip(t, 0, 1) ** .4545, "../prev/world.png"); print("world", c.mean((0, 1)).round(3))
if __name__ == "__main__":
    for k in sys.argv[1:]: globals()[k]()
