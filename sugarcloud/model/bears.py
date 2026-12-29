"""Where the gummy bears stand, their colours and dances; then bakes them into one mesh of local-space bears. Also rock-candy crystals (same see-through shader)."""
import numpy as np
from candylib import *
import scenery as S
rng = np.random.default_rng(5); PI = np.pi
#   x, z, height, colour, dance (0 hop 1 sway 2 wave 3 twist 4 wiggle 5 afloat)
C = dict(red=(.95, .03, .06), orange=(1., .28, .01), lemon=(1., .74, .04), green=(.10, .72, .10), blue=(.03, .38, .95), pink=(1., .12, .42), grape=(.46, .08, .82), clear=(.96, .88, .62))
B = [(-3.6, 5.2, .95, "red", 0), (3.9, 5.0, .95, "green", 1), (-4.2, -.7, .85, "orange", 2), (5.0, 1.0, .9, "blue", 3), (6.6, 6.8, 1.15, "lemon", 2), (4.6, 9.6, 1.1, "pink", 0), (8.6, 3.2, 1.0, "grape", 4), (-3.4, -4.3, .9, "pink", 1), (1.2, -5.2, .95, "lemon", 4), (-1.2, -6.6, 1.0, "green", 0),
     (7.6, -5.0, 1.0, "red", 2), (10.8, 10.6, 1.5, "red", 4), (6.4, 15.5, 1.6, "orange", 1), (13.6, 15.2, 1.8, "green", 0), (10.2, 21., 1.9, "blue", 2), (17.5, 9.0, 1.7, "pink", 3), (-16.5, 7.5, 1.9, "lemon", 0), (-19., 14.5, 2.1, "grape", 1), (-14.8, 21., 2.0, "red", 2), (-9.5, 27.5, 2.2, "green", 4),
     (-19., -1.5, 1.8, "blue", 0), (15.5, -4.5, 1.7, "orange", 1), (13.5, 31., 2.6, "lemon", 3), (20., 26., 2.5, "clear", 0), (-22., 26., 2.7, "pink", 4), (-6.5, -13.5, 1.6, "clear", 2), (16.5, -17.5, 5.6, "red", 1)]
def bears():
    hi, lo = (dict(np.load("../build/mesh/bear_%s.npz" % k)) for k in ("hi", "lo")); M = Mesh(); info = []; seen = []
    L = [(x, S.gy(x, z) - .02 * h, z, h, C[c], d) for x, z, h, c, d in B]
    for (x, y, z, r, code), c in zip(np.load("../build/mesh/boats.npy"), ("clear", "orange", "blue", "grape", "red")): L.append((x, y - .12, z, r * 1.0, C[c], 5 + (code % 1) * 0)); seen.append(code % 1)
    for i, (x, y, z, h, c, d) in enumerate(L):
        b = hi if (np.hypot(x, z) < 9.5 or h > 4) else lo; n = len(b["p"]); ph = seen[i - len(B)] if d == 5 else (i * .618) % .99; yaw = np.arctan2(-x, -z) + (rng.normal(0, .18) if d != 5 else 0); col = b["c"].copy(); col[:, 0] *= h
        M.add(b["p"] * h, b["i"], np.stack([0 * b["p"][:, 0] + h, 0 * b["p"][:, 0]], 1), u1=(*c, yaw), u2=(x, y, z, d + ph), col=col, n=b["n"], orient=False); info.append((x, y, z, h, *c))
    np.save("../build/mesh/bearinfo.npy", np.array(info)); M.save("bears")
def crystals():
    M = Mesh()
    for k, (x, y, z) in enumerate(S.spots(15, 7, 38, 1.0, 3.4)):
        c = [C["blue"], C["pink"], C["grape"], C["green"], C["clear"]][k % 5]; s = rng.uniform(.5, 1.25)
        for j in range(rng.integers(9, 16)):
            t = rng.uniform(0, .75) ** 1. ; a = rng.uniform(0, 2 * PI); d = np.array([np.sin(t) * np.cos(a), np.cos(t), np.sin(t) * np.sin(a)]); L = s * rng.uniform(.5, 1.3) * (1.15 - t * .7); r = L * rng.uniform(.11, .17); q = np.arange(6) * PI / 3 + rng.uniform(0, 1); R = basis(d, (0, .1, 1)) ; pr = lambda w, h: (np.stack([w * np.cos(q), w * np.sin(q), 0 * q + h], 1) @ R.T)
            p, tr, uv = loft([pr(r * .9, -.1), pr(r, L * .75), pr(r * .5, L * .92), pr(r * .04, L)]); p = p + d * .02 + np.array([.18 * s * np.cos(a) * t, 0, .18 * s * np.sin(a) * t]); M.add(p, tr, u1=(*c, 0), u2=(x, y - .05, z, 9), col=(r * 1.7, .9, 0, 0), smooth=False)
    M.save("crystals")
if __name__ == "__main__":
    import sys
    if sys.argv[1] == "spots": np.save("../build/mesh/bearspots.npy", np.array([(b[0], b[1]) for b in B]))
    else: bears(); S.taken.extend(tuple(t) for t in np.load("../build/mesh/taken.npy")); crystals(); np.save("../build/mesh/taken2.npy", np.array(S.taken))
