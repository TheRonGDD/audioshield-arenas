"""Grow fuzzy layers over the cotton candy, and make the soap bubbles and floating sugar dust. Run after the bake."""
import numpy as np
from candylib import *
def part(a, mask):
    k = mask[a["i"][:, 0]]; i = a["i"][k]; u, inv = np.unique(i, return_inverse=True); b = {q: a[q][u] for q in ("p", "n", "u0", "u1", "u2", "c")}; b["i"] = inv.reshape(-1, 3); return b
for nm in ("fluff_near", "fluff_far"):
    a = load(nm); mode = np.floor(a["u2"][:, 3]); M = []
    pf = mode == 6; n = a["n"]; amb = np.array([.66, .54, .62]) * (.78 + .22 * n[:, 1:2]); a["c"][pf, :3] = (amb + np.array([2.55, 1.86, 1.28]) * .46 * np.maximum(n @ SUN * .8 + .2, 0)[:, None])[pf]      # chimney puffs all sit in the chimney during the bake, so light them here
    for L, mask in ((14, (mode != 5) if nm == "fluff_near" else mode < 0), (8, (mode != 5) if nm == "fluff_far" else mode < 0), (15, mode == 5)):
        if not mask.any(): continue
        b = part(a, mask); n = len(b["p"]); r = lambda x: np.tile(x, (L, 1)); u1 = r(b["u1"]); u1[:, 3] = np.repeat(np.linspace(0, 1, L) * (L - 1) / L * 1.04, n); M.append(dict(p=r(b["p"]), n=r(b["n"]), u0=r(b["u0"]), u1=u1, u2=r(b["u2"]), c=r(b["c"]), i=np.concatenate([b["i"] + k * n for k in range(L)])))
    o = np.cumsum([0] + [len(m["p"]) for m in M]); i = np.concatenate([m["i"] + k for m, k in zip(M, o)]); save(nm + "_s", **{q: np.concatenate([m[q] for m in M]) for q in ("p", "n", "u0", "u1", "u2", "c")}, i=i)
g = np.random.default_rng(8); B, D = 90, 3600; N = B + D; h = g.uniform(-.5, .5, (N, 3)); size = np.r_[g.uniform(.05, .21, B) * (1 + g.random(B) ** 4), g.uniform(.0022, .0065, D)]; q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1.)]); p = np.repeat(h, 4, 0); u1 = np.stack([np.repeat(size, 4), np.repeat(g.random(N), 4), np.repeat(g.random(N), 4), np.repeat(np.r_[np.zeros(B), np.ones(D)], 4)], 1); t = (np.arange(N)[:, None, None] * 4 + np.array([[0, 2, 1], [0, 3, 2]])).reshape(-1, 3); z = np.zeros((N * 4, 4)); save("air", p, z[:, :3], np.tile(q, (N, 1)), u1, z, z, t)
