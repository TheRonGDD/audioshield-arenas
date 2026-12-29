"""Cotton candy: trees, bushes, drifting clouds and chimney puffs. One smooth core per clump; shells.py later grows the fuzzy layers.
uv1 = albedo rgb + layer height 0..1 | uv2 = pivot + code (1 sway, 5 drift, 6 chimney puff) | color = baked light rgb + fluff length"""
import numpy as np
from skimage.measure import marching_cubes
from candylib import *
import scenery as S
rng = np.random.default_rng(21); PI = np.pi
def n3(p, s): return (noise(p[..., 0] + 7.1 * s, p[..., 1] + p[..., 2] * .73, s) + noise(p[..., 2] - 3.3 * s, p[..., 0] * .81 + p[..., 1], s + 1) + noise(p[..., 1] + 1.7 * s, p[..., 2] - .67 * p[..., 0], s + 2)) / 3
def clump(balls, step, k, seed, amp=.10):
    c = np.array([b[0] for b in balls]); r = np.array([b[1] for b in balls]); lo = (c - r[:, None]).min(0) - 3 * step - k; hi = (c + r[:, None]).max(0) + 3 * step + k; ax = [np.arange(a, b, step) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    def f(p):
        d = np.stack([np.linalg.norm(p - ci, axis=-1) - ri for ci, ri in zip(c, r)]); d = -k * np.log(np.maximum(np.exp(-d / k).sum(0), 1e-30)); R = r.mean(); return d + amp * R * (n3(p / R * 1.7, seed) + .5 * n3(p / R * 3.9, seed + 5))
    v, t, _, _ = marching_cubes(f(G), 0, spacing=(step,) * 3); v = v + lo; e = step * .4; n = np.stack([f(v + np.eye(3)[i] * e) - f(v - np.eye(3)[i] * e) for i in range(3)], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    q = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); return v, np.where((np.einsum("ij,ij->i", q, n[t].mean(1)) < 0)[:, None], t[:, ::-1], t), n
PAL = [((1., .50, .72), (.98, .74, .88)), ((.52, .74, 1.), (.78, .90, 1.)), ((.76, .58, .98), (.96, .74, .92)), ((1., .66, .56), (1., .84, .72)), ((.55, .92, .82), (.80, .97, .92))]
def add(M, balls, step, k, seed, c, pv, code, fl, amp=.10):
    v, t, n = clump(balls, step, k, seed, amp); y = (v[:, 1] - v[:, 1].min()) / np.ptp(v[:, 1]); w = np.clip(y + .35 * n3(v * .9 / fl * .25, seed + 9), 0, 1)[:, None]; col = np.array(c[0]) * (1 - w) + np.array(c[1]) * w; M.add(v, t, v[:, :2], u1=np.concatenate([col, 0 * w], 1), u2=(*pv, code), col=(1, 1, 1, fl), n=n, orient=False)
def main():
    N, F, T = Mesh(), Mesh(), Mesh(); S.taken.extend(tuple(t) for t in np.load("../build/mesh/taken2.npy"))
    trees = S.spots(9, 9, 24, 2.0, 5.0) + S.spots(26, 26, 74, 3.2, 7.0)
    for i, (x, y, z) in enumerate(trees):
        d = np.hypot(x, z); s = rng.uniform(.85, 1.35) * (1 + .012 * d); H = 2.3 * s; code = 1 + rng.random() * .99; pv = (x, y, z); c = PAL[i % 5]; R = 1.25 * s
        balls = [(np.array([x, y + H + R * .75, z]), R)] + [(np.array([x + R * .85 * np.cos(a) * q, y + H + R * h, z + R * .85 * np.sin(a) * q]), R * r) for a, q, h, r in zip(rng.uniform(0, 1) + np.arange(6) * PI / 3, rng.uniform(.75, 1.1, 6), rng.uniform(.15, .9, 6), rng.uniform(.50, .75, 6))] + [(np.array([x + rng.normal(0, .2) * R, y + H + R * 1.65, z + rng.normal(0, .2) * R]), R * .62)]
        add(N if d < 25 else F, balls, .20 * s if d < 25 else .30 * s, .16 * R, i, c, pv, code, .34 * s)
        h = np.linspace(0, 1, 14); tr = [(.20 * s * (1 - .45 * q) * (1 + .5 * (1 - q) ** 6), q * (H + R * .3) - .3) for q in h]; p, t, uv = lathe_tr(tr); S.put(T, (p, t, np.stack([uv[:, 1] * 5 + uv[:, 0], uv[:, 0]], 1)), 3 if i % 2 else 5, S.CHOC if i % 2 == 0 else [S.PINK, S.RED, S.SKY][i % 3], t=(x, y, z), code=code)
    for i, (x, y, z) in enumerate(S.spots(14, 6.5, 24, .8, 3.6) + S.spots(26, 26, 70, 1.4, 5.0)):
        d = np.hypot(x, z); s = rng.uniform(.45, .85) * (1 + .02 * d); balls = [(np.array([x + rng.normal(0, .55) * s, y + s * rng.uniform(.25, .6), z + rng.normal(0, .55) * s]), s * rng.uniform(.5, .85)) for _ in range(5)]; add(N if d < 25 else F, balls, .17 * s if d < 25 else .22 * s, .14 * s, i + 50, PAL[(i * 2 + 1) % 5], (x, y, z), 1 + rng.random() * .99, .22 * s)
    for i, (x, y, z, s) in enumerate(((-13, 26, 30, 2.6), (15, 31, 36, 3.0), (-28, 15, 20, 3.0), (27, 12, 12, 2.6), (-20, 13, -16, 2.8), (12, 17, -26, 3.2), (1, 22, 55, 4.2), (-38, 21, 50, 4.4), (44, 24, 40, 4.6))):       # low drifting clouds
        balls = [(np.array([x + (j - 3) * .72 * s + rng.normal(0, .15) * s, y + rng.uniform(-.05, .35) * s * (1 - abs(j - 3) / 4), z + rng.normal(0, .35) * s]), s * (1 - .16 * abs(j - 3)) * rng.uniform(.65, .95)) for j in range(7)]; add(F, balls, .21 * s, .16 * s, i + 90, PAL[(0, 1, 2, 0, 1, 3, 2, 0, 1)[i]], (x, y, z), 5 + (i * .618) % .99, .30 * s)
    cp = np.load("../build/mesh/chimney.npy")
    for i in range(7): add(N, [(cp + rng.normal(0, .10, 3), .30), (cp + rng.normal(0, .16, 3), .24), (cp + rng.normal(0, .16, 3), .22)], .075, .06, i + 130, PAL[(0, 1, 2)[i % 3]], tuple(cp), 6 + i / 7 + .01, .14)
    N.save("fluff_near"); F.save("fluff_far"); T.save("trunks")
def lathe_tr(tr): return S.lathe(tr, 18, None)
if __name__ == "__main__": main()
