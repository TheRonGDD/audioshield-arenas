"""Shared geometry helpers for the Abyss arena. Everything is authored directly in Unity space
(x right, y up, z forward, metres, left-handed) so nothing needs converting on import."""
import os, struct
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "mesh")
os.makedirs(OUT, exist_ok=True)

# ---- layout shared by models and shaders -------------------------------------------------
SUB_POS = np.array([-2.5, 9.0, -13.0])
SUB_FWD = np.array([0.80, -0.05, 0.60]); SUB_FWD /= np.linalg.norm(SUB_FWD)
LAMP_LOCAL = np.array([0.0, -2.75, 4.6])          # searchlight under the bow, in sub space (z = bow)
LAMP_AIM = np.array([0.0, 0.0, 0.9])


def basis(fwd, up=(0, 1, 0)):
    f = np.asarray(fwd, float); f = f / np.linalg.norm(f)
    r = np.cross(up, f); r /= np.linalg.norm(r)
    return np.stack([r, np.cross(f, r), f], 1)      # columns right, up, forward


SUB_ROT = basis(SUB_FWD)
LAMP_POS = SUB_POS + SUB_ROT @ LAMP_LOCAL


# ---- noise ---------------------------------------------------------------------------------
def _hash(ix, iy, s):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def noise(x, y, s=0):
    x = np.asarray(x, float); y = np.asarray(y, float)
    ix = np.floor(x); iy = np.floor(y); fx = x - ix; fy = y - iy
    u = fx**3 * (fx * (fx * 6 - 15) + 10); v = fy**3 * (fy * (fy * 6 - 15) + 10)
    a, b = _hash(ix, iy, s), _hash(ix + 1, iy, s); c, d = _hash(ix, iy + 1, s), _hash(ix + 1, iy + 1, s)
    return ((a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v) * 2 - 1


def fbm(x, y, o=5, s=0, ridged=False):
    t = 0; a = .5
    for i in range(o):
        n = noise(np.asarray(x) * 2**i + 17.3 * i, np.asarray(y) * 2**i - 9.1 * i, s + i)
        t = t + a * ((1 - np.abs(n)) * 2 - 1 if ridged else n); a *= .5
    return t


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---- terrain -------------------------------------------------------------------------------
def ledge_edge(x):
    """z of the drop-off lip: a promontory about 6 m ahead that falls away on both sides."""
    return 6.3 + 1.1 * np.sin(.37 * x + .6) + .7 * np.sin(.91 * x + 2.) - .016 * x * x


def terrain(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float); r = np.hypot(x, z)
    calm = sstep(1.0, 5.0, r)
    h = calm * (.22 * fbm(x * .16, z * .16, 4, 3) + .05 * fbm(x * .7, z * .7, 3, 9))
    rip = np.sin((z * 1.0 + .35 * x + .9 * fbm(x * .35, z * .35, 3, 21)) * 2 * np.pi / .34)
    h = h + (.35 + .65 * sstep(.7, 2.2, r)) * .011 * rip * (0.6 + .4 * noise(x * .5, z * .5, 5))
    d = z - ledge_edge(x) + 1.0 * fbm(x * .33, z * .33, 4, 40)          # >0 is over the edge
    rough = fbm(x * .22, z * .22, 5, 60, True)
    h = h + .40 * sstep(-2.2, -.4, d) * (rough + .55) * sstep(2.5, 5, r)     # broken rock lip
    fall = -46 * sstep(0, 17, d) ** .8
    h = h + fall + sstep(0, 4, d) * 2.6 * rough
    back = sstep(17, 58, r) * sstep(.25, -.55, z / np.maximum(r, 1e-3))      # wall rising behind the shelf
    h = h + back * (22 + 9 * fbm(x * .05, z * .05, 4, 70, True)) + sstep(12, 30, r) * (d < 0) * .8 * rough
    return h


# --- shoe prints: two soles pressed ~2.4 cm into the sand, toes toward +z ---
FOOT_L = .305
def _sole(u, v):
    """signed distance-ish mask of a right shoe sole; u across (+ = outer side), v 0 heel .. 1 toe"""
    c = .010 * np.sin(np.pi * v) - .012 * sstep(.6, 1, v)
    w = np.interp(v, [0, .06, .15, .3, .45, .62, .75, .88, .96, 1], [.012, .027, .034, .031, .0285, .043, .047, .041, .024, .004])
    return w - np.abs(u - c)


def footprints(x, z):
    """returns (depth 0..1, rim 0..1, tread 0..1)"""
    dep = np.zeros(np.broadcast(x, z).shape); rim = dep.copy(); tr = dep.copy()
    for sgn in (-1, 1):
        a = np.radians(7) * sgn; ox, oz = .115 * sgn, -.14
        dx, dz = x - ox, z - oz
        u = (dx * np.cos(a) - dz * np.sin(a)) * sgn; v = (dx * np.sin(a) + dz * np.cos(a)) / FOOT_L
        q = _sole(u, np.clip(v, 0, 1)); over = np.maximum(np.abs(v - .5) - .5, 0) * FOOT_L
        inside = np.where(over > 0, -np.hypot(over, np.minimum(q, 0)), q)
        dep = np.maximum(dep, sstep(-.004, .007, inside))
        rim = np.maximum(rim, np.exp(-((inside + .013) / .009) ** 2))
        chev = np.sin((v * FOOT_L + np.abs(u) * .7) * 2 * np.pi / .017)
        bars = np.sin(v * FOOT_L * 2 * np.pi / .012)
        pat = np.where(v > .47, sstep(-.15, .35, chev), np.where(v < .27, sstep(-.15, .35, bars), .55))
        tr = np.where(inside > .004, pat, tr)
    return dep, rim, tr


def ground(x, z):
    """terrain including shoe prints"""
    h = terrain(x, z); near = (np.abs(x) < .5) & (np.abs(z) < .5)
    if np.any(near):
        d, r, t = footprints(x, z); h = h * (1 - d) + -.024 * d + .006 * r * (1 - d) + .005 * t * d
    return h


# ---- mesh container --------------------------------------------------------------------------
class Mesh:
    def __init__(s): s.p, s.n, s.u0, s.u1, s.u2, s.c, s.i, s.k = [], [], [], [], [], [], [], 0

    def add(s, p, tri, uv=None, u1=(0, 0, 0, 0), u2=(0, 0, 0, 0), col=(1, 0, 0, 0), smooth=True, orient=True, n=None):
        p = np.asarray(p, float).reshape(-1, 3); tri = np.asarray(tri, int).reshape(-1, 3)
        if orient:                                                   # outward winding from signed volume
            q = p - p.mean(0)
            if np.einsum('ij,ij->', q[tri[:, 0]], np.cross(q[tri[:, 1]], q[tri[:, 2]])) < 0: tri = tri[:, ::-1]
        uv = np.zeros((len(p), 2)) if uv is None else np.asarray(uv, float)
        ex = lambda a: np.broadcast_to(np.asarray(a, float), (len(p), 4)).copy()
        u1, u2, col = ex(u1), ex(u2), ex(col)
        if not smooth:
            f = tri.reshape(-1); p, uv, u1, u2, col = p[f], uv[f], u1[f], u2[f], col[f]
            tri = np.arange(len(p)).reshape(-1, 3)
        if n is None:
            fn = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
            if smooth:
                _, w = np.unique(np.round(p, 5), axis=0, return_inverse=True); w = w.reshape(-1)
                acc = np.zeros((w.max() + 1, 3))
                for k in range(3): np.add.at(acc, w[tri[:, k]], fn)
                n = acc[w]
            else: n = np.repeat(fn, 3, 0)
            n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        s.p.append(p); s.n.append(n); s.u0.append(uv); s.u1.append(u1); s.u2.append(u2); s.c.append(col)
        s.i.append(tri + s.k); s.k += len(p); return s

    def arrays(s):
        cat = np.concatenate
        return dict(p=cat(s.p), n=cat(s.n), u0=cat(s.u0), u1=cat(s.u1), u2=cat(s.u2), c=cat(s.c), i=cat(s.i))

    def save(s, name): return save(name, **s.arrays())

    def append(s, a, R=np.eye(3), t=(0, 0, 0), sc=1.0, **over):
        """add another mesh's arrays, transformed"""
        n = len(a['p']); g = lambda k: np.broadcast_to(over[k], (n, 4)).copy() if k in over else a[k]
        s.p.append(a['p'] * sc @ R.T + np.asarray(t)); s.n.append(a['n'] @ R.T); s.u0.append(a['u0'])
        s.u1.append(g('u1')); s.u2.append(g('u2')); s.c.append(g('c')); s.i.append(a['i'] + s.k); s.k += n; return s


def save(name, p, n, u0, u1, u2, c, i):
    with open(os.path.join(OUT, name + ".amesh"), "wb") as f:
        f.write(b"AMSH" + struct.pack("<ii", len(p), i.size))
        for a in (p, n, u0, u1, u2, c): f.write(np.asarray(a, "<f4").tobytes())
        f.write(np.asarray(i, "<i4").tobytes())
    print(f"{name:14s} verts {len(p):7d} tris {len(i):7d}"); return dict(p=p, n=n, u0=u0, u1=u1, u2=u2, c=c, i=i)


def load(name):
    b = open(os.path.join(OUT, name + ".amesh"), "rb").read(); nv, ni = struct.unpack("<ii", b[4:12]); o = 12; r = {}
    for k, w in (("p", 3), ("n", 3), ("u0", 2), ("u1", 4), ("u2", 4), ("c", 4)):
        r[k] = np.frombuffer(b, "<f4", nv * w, o).reshape(nv, w).astype(float); o += nv * w * 4
    r["i"] = np.frombuffer(b, "<i4", ni, o).reshape(-1, 3).copy(); return r


# ---- primitives --------------------------------------------------------------------------------
def grid_tris(rows, cols):
    a = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)[None]).reshape(-1)
    return np.concatenate([np.stack([a, a + cols, a + 1], 1), np.stack([a + 1, a + cols, a + cols + 1], 1)])


def loft(rings, cap=True):
    """rings: (N, M, 3), each ring open (M unique points). Returns p, tri, uv with the seam duplicated."""
    R = np.asarray(rings, float); N, M, _ = R.shape; R = np.concatenate([R, R[:, :1]], 1)
    uv = np.stack(np.meshgrid(np.linspace(0, 1, M + 1), np.linspace(0, 1, N)), -1).reshape(-1, 2)
    p = R.reshape(-1, 3); t = grid_tris(N, M + 1)
    if cap:
        for r in (0, N - 1):
            c = len(p); p = np.vstack([p, R[r, :-1].mean(0)]); uv = np.vstack([uv, [.5, r / (N - 1)]])
            a = r * (M + 1) + np.arange(M); q = np.stack([a, a + 1, np.full(M, c)], 1)
            t = np.vstack([t, q if r == 0 else q[:, ::-1]])
    return p, t, uv


def tube(path, rad, m=8, up=(0, 1, 0), cap=True):
    """circular tube along path with parallel-ish frames"""
    P = np.asarray(path, float); rad = np.broadcast_to(rad, len(P)); T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); up = np.asarray(up, float)
    n = np.cross(T[0], up if abs(T[0] @ up) < .95 else np.array([1., 0, 0])); a = np.linspace(0, 2 * np.pi, m, endpoint=False); out = []
    for k in range(len(P)):
        n = n - T[k] * (n @ T[k]); n /= np.linalg.norm(n); b = np.cross(T[k], n)
        out.append(P[k] + rad[k] * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * b))
    return loft(out, cap)


def sphere(c=(0, 0, 0), r=1., a=12, b=8):
    th = np.linspace(1e-3, np.pi - 1e-3, b); ph = np.linspace(0, 2 * np.pi, a, endpoint=False)
    R = np.stack([np.sin(th)[:, None] * np.cos(ph), np.cos(th)[:, None] * np.ones(a), np.sin(th)[:, None] * np.sin(ph)], -1)
    return loft(R * np.asarray(r) + np.asarray(c), False)


def torus(c, R, r, axis=2, a=40, b=10, squash=1.):
    t = np.linspace(0, 2 * np.pi, a + 1); ph = np.linspace(0, 2 * np.pi, b, endpoint=False)
    d = np.stack([np.cos(t), np.sin(t), 0 * t], 1)
    P = d[:, None] * (R + r * np.cos(ph))[None, :, None] + np.array([0, 0, 1.]) * (r * squash * np.sin(ph))[None, :, None]
    P = np.roll(P, axis - 2, axis=-1)
    return loft(P + np.asarray(c), False)


def catmull(pts, n):
    P = np.asarray(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, len(P) - 3 - 1e-9, n)
    i = t.astype(int); f = (t - i)[:, None]; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3)
