"""Verne-style submarine, z = bow. colour = (occlusion, material, wear, spin)
material: 0 iron plate, .25 brass, .5 dark iron, .75 window glow, 1 lamp lens. uv0 = metres (plate texture tiles 4 x 2 m)."""
from abysslib import *
IRON, BRASS, DARK, GLOW, LENS = 0, .25, .5, .75, 1.
m = Mesh(); L0, L1 = -11.2, 9.4


def half(z):
    """half-width, half-height, centre height of the hull at station z"""
    s = (z - L0) / (L1 - L0); w = 1.95 * np.clip(np.sin(np.pi * s ** .88), 0, 1) ** .62; w = w * (1 - .12 * sstep(.75, 1, s)) + .10
    return w, w * 1.10 + .02, .10 * np.sin(np.pi * s)


def hull_pt(z, a, out=0.):
    """a = 0 at the crown, + toward starboard. slight hexagonal flattening gives plated chines"""
    w, h, c = half(np.asarray(z, float)); k = 1 - .035 * np.cos(6 * np.asarray(a))
    return np.stack(np.broadcast_arrays((w * k + out) * np.sin(a), c + (h * k + out) * np.cos(a), z), -1)


# --- hull -------------------------------------------------------------------------------------
Z = np.linspace(L0, L1, 110); A = np.linspace(0, 2 * np.pi, 72, endpoint=False)
p, t, uv = loft([hull_pt(z, A) for z in Z]); uv = np.stack([uv[:, 0] * 12, uv[:, 1] * (L1 - L0)], 1)
m.add(p, t, uv, col=(1, IRON, .3, 0))
for z in np.arange(-9.6, 8.3, 1.28):                              # raised frames
    q = [hull_pt(z + d, A, o) for d, o in ((-.09, -.01), (-.07, .035), (.07, .035), (.09, -.01))]
    p, t, uv = loft(q, False); m.add(p, t, uv * [12, .2], col=(1, BRASS if abs(z % 2.56 - 0) < .2 else DARK, .5, 0))
for a in np.radians([62, 118, -62, -118]):                         # brass strakes with rivets along the flanks
    zz = np.linspace(-10, 8.2, 60); c = hull_pt(zz, a, .02); p, t, uv = tube(c, .055, 8); m.add(p, t, uv, col=(1, BRASS, .6, 0))
for a in np.radians(np.arange(-150, 181, 30)):
    for z in np.arange(-9.3, 8.1, .32):
        p, t, uv = sphere(hull_pt(z, a, .004), .032, 6, 4); m.add(p, t, uv, col=(1, DARK, .8, 0))
# --- ram spur: fluted, stepped collars ----------------------------------------------------------
zz = np.linspace(9.1, 13.6, 40); rr = .34 * (1 - (zz - 9.1) / 4.5) ** .85 + .012; a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
R = [np.stack([(r * (1 + .13 * np.cos(6 * a + 2.2 * (z - 9)))) * np.cos(a), half(9.2)[2] + r * (1 + .13 * np.cos(6 * a + 2.2 * (z - 9))) * np.sin(a), 0 * a + z], 1) for z, r in zip(zz, rr)]
p, t, uv = loft(R); m.add(p, t, uv * [2, 4], col=(1, DARK, .9, 0))
for z, r in ((8.95, half(8.95)[0] + .02), (9.22, half(9.2)[0] * .62 + .13), (10.3, .275)):
    p, t, uv = torus((0, half(9.2)[2], z), r, .07); m.add(p, t, uv, col=(1, BRASS, .7, 0))


# --- fins -----------------------------------------------------------------------------------------
def fin(outline, thick, place, mat=IRON, edge=True):
    """outline (N,2) in plane, bevelled plate; place maps (a, b, side) -> xyz"""
    O = np.asarray(outline, float); c = O.mean(0); inner = c + (O - c) * .86; n = len(O); pts = []
    for q, s in ((O, 0.0), (inner, thick), (inner, -thick)): pts += [place(u, v, s) for u, v in q]
    pts += [place(*c, thick), place(*c, -thick)]; T = []
    for k in range(n):
        j = (k + 1) % n; T += [(k, j, n + k), (j, n + j, n + k), (j, k, 2 * n + k), (n * 2 + j, j, 2 * n + k), (n + k, n + j, 3 * n), (2 * n + j, 2 * n + k, 3 * n + 1)]
    P = np.array(pts); m.add(P, T, P[:, [2, 1]], col=(1, mat, .5, 0), smooth=False)
    if edge:
        E = np.array([place(u, v, 0) for u, v in np.vstack([O, O[:1]])]); p, t, uv = tube(E, .035, 6, cap=False); m.add(p, t, uv, col=(1, BRASS, .9, 0))


crest = []                                                        # saw-toothed dorsal crest, stem to wheelhouse and aft
for z in np.arange(3.9, 8.6, .52): crest.append((z, .46 - .045 * (z - 3.9)))
for z, h in crest:
    y = hull_pt(z, 0)[1]; y2 = hull_pt(z + .5, 0)[1]
    fin([(z, y - .05), (z + .12, y + h), (z + .5, y2 - .05)], .05, lambda u, v, s: (s, v, u), DARK, False)
for z in np.arange(-8.6, -1.4, .60):
    y = hull_pt(z, 0)[1]; y2 = hull_pt(z + .55, 0)[1]
    fin([(z, y - .05), (z + .10, y + .30 + .035 * (z + 8.6)), (z + .55, y2 - .05)], .05, lambda u, v, s: (s, v, u), DARK, False)
for sy in (1, -1):                                                 # tail: cruciform rudders and planes
    fin([(-10.9, .15 * sy), (-8.2, .85 * sy), (-9.3, 2.35 * sy), (-10.3, 2.75 * sy), (-11.4, 2.55 * sy), (-11.2, 1.2 * sy)], .07, lambda u, v, s: (s, v, u))
    fin([(-10.9, .15 * sy), (-8.2, .85 * sy), (-9.4, 2.5 * sy), (-10.4, 3.0 * sy), (-11.4, 2.8 * sy), (-11.2, 1.2 * sy)], .07, lambda u, v, s: (v, s + .05, u))
    fin([(3.2, 1.55 * sy), (5.6, 1.5 * sy), (4.7, 3.0 * sy), (3.7, 3.45 * sy), (2.9, 3.2 * sy)], .08, lambda u, v, s: (v, s - .55 - .10 * abs(v), u))
# keel skids
for sx in (-.62, .62):
    c = catmull([(sx, -2.0, -6), (sx, -2.62, -4.6), (sx, -2.68, 0), (sx, -2.62, 2.6), (sx, -2.0, 3.6)], 40); p, t, uv = tube(c, .10, 8); m.add(p, t, uv, col=(1, DARK, .8, 0))
    for z in (-4, -2, 0, 2): p, t, uv = tube([(sx, -2.64, z), (sx * .9, -1.6, z)], .065, 8); m.add(p, t, uv, col=(1, DARK, .6, 0))
# --- wheelhouse --------------------------------------------------------------------------------------
zc = 1.4; yb = hull_pt(zc, 0)[1] - .35; a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
ring = lambda sx, sz, y, dz=0: np.stack([sx * np.sin(a), 0 * a + y, zc + dz + sz * np.cos(a)], 1)
p, t, uv = loft([ring(.98, 1.95, yb), ring(.92, 1.8, yb + .55, -.05), ring(.84, 1.6, yb + 1.02, -.12), ring(.62, 1.25, yb + 1.3, -.2), ring(.22, .5, yb + 1.44, -.25)]); m.add(p, t, uv * [5, 1.6], col=(1, IRON, .4, 0))
for y, sx, sz, dz in ((yb + .47, .95, 1.84, -.04), (yb + 1.03, .86, 1.63, -.12)):
    c = ring(sx, sz, y, dz); p, t, uv = tube(np.vstack([c, c[:1]]), .055, 8, cap=False); m.add(p, t, uv, col=(1, BRASS, .8, 0))
p, t, uv = tube([(0, yb + 1.38, zc - .25), (0, yb + 1.62, zc - .25)], .36, 20); m.add(p, t, uv, col=(1, DARK, .6, 0))
p, t, uv = torus((0, yb + 1.62, zc - .25), .36, .045, 1); m.add(p, t, uv, col=(1, BRASS, .8, 0))


def port(c, nrm, r, petals=0):
    """round window: bezel, domed glowing pane, optional iris ribs"""
    B = basis(nrm, (0, 1, 0) if abs(nrm[1]) < .9 else (0, 0, 1)); c = np.asarray(c, float); tf = lambda q: q @ B.T + c
    p, t, uv = torus((0, 0, .02), r * 1.06, r * .15 + .015, 2, 48, 10); m.add(tf(p), t, uv, col=(1, BRASS, .9, 0))
    th = np.linspace(.001, 1, 9); ph = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    P = np.stack([r * th[:, None] * np.cos(ph), r * th[:, None] * np.sin(ph), (.22 * r * (1 - th**2))[:, None] * np.ones(40)], -1)
    p, t, uv = loft(P, False); n = np.tile(np.asarray(nrm, float) / np.linalg.norm(nrm), (len(p), 1))
    q = tf(p); f = t if np.einsum('ij,j->', np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]), n[0]) > 0 else t[:, ::-1]
    m.add(q, f, np.stack([p[:, 0] / r, p[:, 1] / r], 1), col=(1, GLOW, .2, 0), orient=False, n=n)
    for k in range(petals):
        g = 2 * np.pi * k / petals; s = np.linspace(0, 1, 12)
        c2 = np.stack([r * (1 - .72 * s) * np.cos(g + 1.0 * s), r * (1 - .72 * s) * np.sin(g + 1.0 * s), .06 + .20 * r * (1 - (1 - .72 * s) ** 2)], 1)
        p, t, uv = tube(c2, .05 - .02 * s, 6); m.add(tf(p), t, uv, col=(1, BRASS, .9, 0))
    for k in range(max(8, int(r * 20))):
        g = 2 * np.pi * k / max(8, int(r * 20)); p, t, uv = sphere((r * 1.08 * np.cos(g), r * 1.08 * np.sin(g), .02 + r * .15), .022 + .012 * r, 6, 4); m.add(tf(p), t, uv, col=(1, DARK, .8, 0))


for sx in (1, -1):
    c = hull_pt(-.6, np.radians(88) * sx, -.03); port(c, (sx, -.05, 0), .98, 12)                    # great salon windows
    for z in (-3.6, -5.0, -6.3): port(hull_pt(z, np.radians(76) * sx, .0), (sx, .22, -.06), .24)
    for z in (4.6, 5.8): port(hull_pt(z, np.radians(76) * sx, .0), (sx, .22, .2), .22)
    for dz in (.75, -.15, -1.05): port((sx * (.90 - .10 * abs(dz)), yb + .77, zc + dz), (sx, .12, .22 * dz), .19)
port((.0, yb + .78, zc + 1.66), (0, .15, 1), .26)
# --- deck rails and hatch --------------------------------------------------------------------------------
for sx in (-1, 1):
    zz = np.linspace(-5.5, -.8, 24); base = hull_pt(zz, .33 * sx, 0); top = base + [0, .5, 0]; p, t, uv = tube(top, .022, 6); m.add(p, t, uv, col=(1, BRASS, .7, 0))
    for k in range(0, 24, 4): p, t, uv = tube([base[k] - [0, .05, 0], top[k]], .02, 6); m.add(p, t, uv, col=(1, BRASS, .7, 0))
# --- searchlight under the bow -----------------------------------------------------------------------------
c = LAMP_LOCAL; aim = SUB_ROT.T @ (LAMP_AIM - LAMP_POS); aim /= np.linalg.norm(aim); B = basis(aim); tf = lambda q: q @ B.T + c
yk = hull_pt(c[2], np.pi)[1]
p, t, uv = tube([(0, yk + .1, c[2] - .1), (0, c[1] + .52, c[2] - .1)], .12, 14); m.add(p, t, uv, col=(1, DARK, .7, 0))
g = np.linspace(-1.75, 1.75, 24); side = B[:, 0]
yoke = c + np.outer(np.sin(g) * .50, side) + np.outer(np.cos(g) * .50, [0, 1, 0]); p, t, uv = tube(yoke, .05, 8); m.add(p, t, uv, col=(1, BRASS, .9, 0))
a = np.linspace(0, 2 * np.pi, 36, endpoint=False); rg = lambda r, z: np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1)
p, t, uv = loft([rg(.10, -.62), rg(.22, -.55), rg(.31, -.30), rg(.35, .0), rg(.40, .10), rg(.40, .16), rg(.355, .16), rg(.345, .05)]); m.add(tf(p), t, uv * [2, 1], col=(1, BRASS, .9, 0))
for z in (-.42, -.30, -.18): p, t, uv = torus((0, 0, z), .30 + (z + .3) * .22, .028); m.add(tf(p), t, uv, col=(1, DARK, .8, 0))
P = np.stack([rg(r, .06 + .08 * (1 - (r / .345) ** 2)) for r in np.linspace(.001, .345, 8)]); p, t, uv = loft(P, False); n = np.tile(aim, (len(p), 1)); q = tf(p)
f = t if np.einsum('ij,j->', np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]), aim) > 0 else t[:, ::-1]
m.add(q, f, p[:, :2] / .345, col=(1, LENS, 0, 0), orient=False, n=n)
# --- propeller: colour.a = 1 spins about local z at y = 0 (shader) ---------------------------------------------
p, t, uv = sphere((0, 0, -11.75), (.26, .26, .55), 20, 12); m.add(p, t, uv, col=(1, BRASS, .9, 1))
p, t, uv = tube([(0, 0, -10.9), (0, 0, -11.6)], .17, 16); m.add(p, t, uv, col=(1, DARK, .6, 0))
for k in range(5):
    g = 2 * np.pi * k / 5; s = np.linspace(0, 1, 14); w = np.linspace(-1, 1, 9); S, W = np.meshgrid(s, w, indexing='ij')
    rad = .2 + 1.35 * S; ch = .36 * np.sin(np.pi * np.clip(.12 + .86 * S, 0, 1)) ** .7; tw = np.radians(62 - 36 * S)
    tang = W * ch * np.sin(tw) + .25 * S**2; ax = W * ch * np.cos(tw); an = g + tang / rad
    P = np.stack([rad * np.cos(an), rad * np.sin(an), -11.75 + ax], -1); th = .03 * (1 - W**2)[..., None] * np.array([0, 0, 1.])
    for sg in (1, -1):
        q = (P + sg * th).reshape(-1, 3); t = grid_tris(14, 9); nz = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])[:, 2].sum()
        m.add(q, t if nz * sg > 0 else t[:, ::-1], np.stack([S, W], -1).reshape(-1, 2), col=(1, BRASS, .9, 1), orient=False)
a = m.arrays(); m2 = Mesh(); m2.append(a, SUB_ROT, SUB_POS); m2.save("nautilus")
