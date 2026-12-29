"""Gummy bear, sculpted as a signed distance field so it has the soft fused look of a moulded sweet.
Bear space: feet at y=0, 1 unit tall, facing +z.  Mesh keeps LOCAL coordinates; the shader places and dances each bear."""
import numpy as np
from skimage.measure import marching_cubes
from candylib import Mesh, sstep

def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ell(p, c, r): q = (p - np.array(c)) / np.array(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / np.array(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(p, a, b, ra, rb): a, b = np.array(a), np.array(b); t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - (ra + (rb - ra) * t)

def sdf(p):
    m = p * np.array([1., 1, 1]); m[..., 0] = np.abs(m[..., 0]); s = m                       # mirrored
    d = ell(p, (0, .335, 0), (.245, .285, .185)); d = smin(d, ell(p, (0, .29, .065), (.20, .205, .165)), .05)       # body and tummy
    d = smin(d, ell(p, (0, .735, .015), (.215, .185, .175)), .045)                                                  # head
    d = smin(d, ell(p, (0, .685, .165), (.098, .070, .070)), .030)                                                  # muzzle
    d = smin(d, ell(p, (0, .722, .232), (.036, .024, .022)), .008)                                                  # nose
    e = ell(s, (.150, .895, -.005), (.078, .078, .050)); e = np.maximum(e, -ell(s, (.153, .897, .050), (.046, .046, .030)) - .004); d = smin(d, e, .025)   # ears with a dished front
    d = smin(d, cap(s, (.175, .515, .035), (.300, .625, .105), .078, .066), .040); d = smin(d, ell(s, (.318, .645, .118), (.070, .070, .062)), .022)      # raised arms and paws
    d = smin(d, cap(s, (.130, .115, .040), (.172, .085, .170), .098, .090), .040); d = smin(d, ell(s, (.178, .100, .235), (.082, .095, .052)), .020)      # legs and foot pads
    for x, y in ((.178, .078), (.150, .135), (.178, .148), (.206, .135)): d = smin(d, -(-ell(s, (x, y, .283), (.026 if y < .1 else .013,) * 2 + (.010,))), .006)     # toe pads
    d = np.maximum(d, -(np.linalg.norm((s - np.array([0, .645, .238])) * np.array([1, 1, 1]), axis=-1) - .010))                                               # mouth dimple
    d = smin(d, ell(s, (.082, .775, .172), (.026, .031, .020)), .006)                                               # eyes
    d = np.maximum(d, -ell(p, (0, .335, .243), (.016, .016, .016)))                                                 # belly button
    d = np.maximum(d, .012 - p[..., 1] + .010 * 0)                                                                  # flat base
    return d + .0025 * np.sin(p[..., 1] * 90) * sstep(.12, .2, p[..., 1]) * sstep(.60, .50, p[..., 1])               # faint mould ridges on the tummy

def build(step):
    ax = [np.arange(-.47, .47, step), np.arange(-.03, 1.02, step), np.arange(-.28, .36, step)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    v, f, _, _ = marching_cubes(sdf(G), 0, spacing=(step,) * 3); v = v + np.array([a[0] for a in ax]); e = 1e-3
    g = np.stack([sdf(v + np.eye(3)[k] * e) - sdf(v - np.eye(3)[k] * e) for k in range(3)], 1); n = g / np.linalg.norm(g, axis=1, keepdims=True); v = v - n * sdf(v)[:, None]
    f0 = f; c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = np.where((np.einsum("ij,ij->i", c, n[f].mean(1)) < 0)[:, None], f[:, ::-1], f0)
    th = np.full(len(v), .012); alive = np.ones(len(v), bool)
    for _ in range(26): q = v - n * th[:, None]; d = -sdf(q); alive &= d > .001; th = np.where(alive, th + np.maximum(d * .9, .006), th)      # how much candy the light crosses
    ao = np.clip(.5 * sdf(v + n * .05) / .05 + .5 * sdf(v + n * .14) / .14, 0, 1); ao *= .55 + .45 * sstep(0, .10, v[:, 1])
    s = v.copy(); s[:, 0] = np.abs(s[:, 0]); eye = sstep(.0005, -.006, ell(s, (.082, .775, .176), (.027, .032, .022))); nose = sstep(.001, -.005, ell(v, (0, .722, .234), (.036, .024, .024)))
    arm = sstep(.185, .265, s[:, 0]) * sstep(.40, .50, v[:, 1]) * sstep(.80, .74, v[:, 1]) * np.sign(v[:, 0])
    return dict(p=v, n=n, i=f, c=np.stack([np.clip(th, 0, .6), ao, np.maximum(eye, nose * .8), arm], 1))

if __name__ == "__main__":
    import time
    for nm, st in (("bear_hi", .0125), ("bear_lo", .0185)):
        t = time.time(); b = build(st); np.savez("../build/mesh/%s.npz" % nm, **b); M = Mesh(); M.add(b["p"], b["i"], col=b["c"], n=b["n"], orient=False); M.save("pv_" + nm); print(nm, round(time.time() - t, 1), "s thickness", b["c"][:, 0].min().round(3), b["c"][:, 0].max().round(3))
