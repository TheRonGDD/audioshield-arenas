"""Shared helpers for the Starship Deck arena. Authored directly in Unity space (x right, y up, z forward, metres).
Vertex data: uv0 pattern coords | uv1 rgb + material id | uv2 pivot xyz + animation code | color = baked fill light rgb + spare."""
import os, sys, numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "sugarcloud", "model"))
import candylib as _c
from candylib import noise, fbm, sstep, basis, grid_tris, loft, tube, sphere, torus, catmull, footprints, Mesh
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _c.OUT = os.path.join(ROOT, "build", "mesh"); os.makedirs(_c.OUT, exist_ok=True)
save, load = _c.save, _c.load; PI = np.pi
def vec(az, el): a, e = np.radians(az), np.radians(el); return np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
# ---- the sky everyone shares: units of planet radii, viewer at the origin
SUN = vec(62, 27); SUNCOL = np.array([3.10, 2.80, 2.42]); PDIR = vec(-64, 17); PDIST = 13.; PC = PDIR * PDIST; ABOVE = 3.3
_t = unit(np.array([0, 1., 0]) - PDIR * PDIR[1]); _b = np.cross(PDIR, _t); _r = np.radians(13); _q = _t * np.cos(_r) + _b * np.sin(_r); _s = -ABOVE / PDIST; RN = _q * np.sqrt(1 - _s * _s) + PDIR * _s      # ring plane normal: viewer floats just outside the ring edge and a little above it
MOON, MOONR = vec(-108, 34), .030
def rot(yaw=0, pitch=0, roll=0):
    a, b, c = yaw, pitch, roll; Y = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); X = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
def put(M, g, mat, col, R=np.eye(3), t=(0, 0, 0), s=1., piv=None, code=0., a=0., uv=None, **k):
    p, tri, u = g; p = np.asarray(p, float) * s @ np.asarray(R).T + np.asarray(t, float); piv = (0, 0, 0) if piv is None else piv; n = len(p)
    u1 = np.concatenate([np.broadcast_to(np.asarray(col, float), (n, 3)), np.full((n, 1), float(mat))], 1); M.add(p, tri, u if uv is None else uv, u1=u1, u2=(*piv, code), col=np.concatenate([np.ones((n, 3)), np.broadcast_to(np.asarray(a, float).reshape(-1, 1), (n, 1))], 1), **k)
def lathe(prof, m=32):
    a = np.linspace(0, 2 * PI, m, endpoint=False); return loft([np.stack([r * np.cos(a), 0 * a + y, r * np.sin(a)], 1) for r, y in prof], True)
AXZ = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])           # turns a lathe (axis y) into axis +z
def subdivide(a, Lf):
    """split edges longer than Lf(midpoint) so large flat plates can hold baked light"""
    a = dict(a); i = a["i"]
    for _ in range(14):
        p = a["p"]; e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]]); A0, B0 = p[e[:, 0]], p[e[:, 1]]; E = (np.linalg.norm(A0 - B0, axis=1) / Lf((A0 + B0) / 2)).reshape(3, -1); split = E.max(0) > 1
        if not split.any(): break
        w = np.where(split)[0]; k = E.argmax(0)[w]; A, B, C = i[w, k], i[w, (k + 1) % 3], i[w, (k + 2) % 3]; ed = np.sort(np.stack([A, B], 1), 1); u, inv = np.unique(ed, axis=0, return_inverse=True); m = len(p) + inv.reshape(-1)
        for q in ("p", "n", "u0", "u1", "u2", "c"): a[q] = np.concatenate([a[q], (a[q][u[:, 0]] + a[q][u[:, 1]]) / 2])
        i = np.concatenate([i[~split], np.stack([A, m, C], 1), np.stack([m, B, C], 1)])
    a["i"] = i; a["n"] = a["n"] / np.maximum(np.linalg.norm(a["n"], axis=1, keepdims=True), 1e-9); return a
