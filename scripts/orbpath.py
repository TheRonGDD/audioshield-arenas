"""Where the orbs fly, taken from the game's own mods (ShieldVR *.lua and BatchRenderEveryFrame.cs), used to keep level scenery out of the way.
  s = track nodes still to go (2000 .. 0), c = song speed ratio:   z = .7 + 3 s c     x = ix + 100 ix sin(pi s/2000)     y = 1.3 + h + clip(170 h, 17, 75) sin(pi s/2000)
near(d, az, el) style use:  blocks(P) -> for each point P (metres, player at the origin): share of all orbs whose line of sight from the eyes passes P's direction beyond P's distance.
  python scripts/orbpath.py file.amesh [...]     lists what stands in the way, grouped by direction and distance"""
import sys, struct, numpy as np
EYE = np.array([0, 1.6, 0]); NA, NE = 121, 61; A0, A1, E0, E1 = -60., 60., -10., 50.; SMAX = 1000             # beyond s = 1000 (240 m) an orb is a dot
def orbs(n=400000, seed=1):
    g = np.random.default_rng(seed); c = g.choice([.05, .06, .08, .085], n, p=[.1, .35, .35, .2]); ix = g.uniform(-1.02, 1.02, n); h = g.uniform(0, 1, n) ** 2 * .47 + g.uniform(0, .05, n); s = g.uniform(2, SMAX, n); q = np.sin(np.pi * s / 2000)
    return np.stack([ix * (1 + 100 * q), 1.3 + h + np.clip(170 * h, 17, 75) * q, .7 + 3 * s * c], 1)
def dirs(p): v = p - EYE; d = np.linalg.norm(v, axis=1); return np.degrees(np.arctan2(v[:, 0], v[:, 2])), np.degrees(np.arcsin(v[:, 1] / np.maximum(d, 1e-6))), d
def cell(az, el): i = np.floor((az - A0) / (A1 - A0) * NA).astype(int); j = np.floor((el - E0) / (E1 - E0) * NE).astype(int); return i, j, (i >= 0) & (i < NA) & (j >= 0) & (j < NE)
def table():
    az, el, d = dirs(orbs()); i, j, ok = cell(az, el); near = np.zeros((NA, NE)); far = np.zeros((NA, NE)); np.add.at(near, (i[ok], j[ok]), 1); np.maximum.at(far, (i[ok], j[ok]), d[ok]); return near / near.max(), far
SHARE, FAR = table()
def blocks(P): az, el, d = dirs(np.asarray(P, float).reshape(-1, 3)); i, j, ok = cell(az, el); i, j = np.clip(i, 0, NA - 1), np.clip(j, 0, NE - 1); return np.where(ok & (d < FAR[i, j]), SHARE[i, j], 0)
def load(f):
    b = open(f, "rb").read(); nv, ni = struct.unpack("<2i", b[4:12]); a = np.frombuffer(b, "<f4", nv * 20, 12); o = 0; r = {}
    for k, w in (("p", 3), ("n", 3), ("u0", 2), ("u1", 4), ("u2", 4), ("c", 4)): r[k] = a[o:o + nv * w].reshape(nv, w); o += nv * w
    return r
def report(name, P, thr=.05):
    w = blocks(P); m = w > thr; az, el, d = dirs(P); print("%s: %d of %d points in the way" % (name, m.sum(), len(P)))
    if m.any():
        key = np.stack([np.round(az[m] / 4) * 4, np.round(d[m] / 4) * 4], 1); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1)
        for k in np.argsort(-np.bincount(inv, w[m]))[:18]: q = P[m][inv == k]; print("   az %+4d dist %4d  x %6.1f z %6.1f  y %5.1f..%5.1f  share %.2f  n %d" % (*u[k], *q[:, [0, 2]].mean(0), q[:, 1].min(), q[:, 1].max(), w[m][inv == k].max(), len(q)))
if __name__ == "__main__":
    ii, jj = np.nonzero(SHARE > .05); print("orb zone: az %.0f..%.0f  el %.0f..%.0f" % (A0 + ii.min(), A0 + ii.max() + 1, E0 + jj.min(), E0 + jj.max() + 1))
    for f in sys.argv[1:]:
        r = load(f); P = r["p"]
        if "bears" in f: y = r["u1"][:, 3]; P = np.stack([P[:, 0] * np.cos(y) + P[:, 2] * np.sin(y), P[:, 1], P[:, 2] * np.cos(y) - P[:, 0] * np.sin(y)], 1) + r["u2"][:, :3]
        elif "crystals" in f or "rocks" in f: P = P + r["u2"][:, :3]
        report(f.split("/")[-1], P)
