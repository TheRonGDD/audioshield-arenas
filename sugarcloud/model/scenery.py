"""All static and gently moving candy. Vertex data: uv0 pattern coords | uv1 albedo rgb + material id | uv2 pivot xyz + animation code
(whole part = mode, fraction = phase) | color = baked light rgb (filled by blender/bake.py) + a spare.
Materials: 0 matte 1 cookie 2 icing 3 striped hard candy 4 sugared gumdrop 5 chocolate 6 waffle 7 gingerbread 8 marshmallow 9 window
           10 lollipop swirl 11 glossy candy 12 balloon stripes 13 sour sugar.   Modes: 0 still 1 sway 2 lollipop 3 balloon 4 floating."""
import sys, numpy as np
from candylib import *
PI = np.pi; rng = np.random.default_rng(77)
PINK, MINT, LILAC, SKY, LEMON, PEACH, WHITE = (.98, .42, .60), (.40, .90, .72), (.66, .48, .95), (.36, .66, .98), (1., .84, .30), (1., .60, .38), (.98, .95, .93)
RED, GREEN, ORANGE, GRAPE = (.92, .07, .13), (.30, .80, .22), (1., .42, .06), (.48, .16, .78); PASTEL = [PINK, MINT, LILAC, SKY, LEMON, PEACH]; BRIGHT = [RED, GREEN, ORANGE, GRAPE, (.98, .80, .08), (.05, .55, .95), (.98, .22, .52)]
CHOC, DARK, BISC, GING = (.23, .095, .045), (.10, .040, .022), (.86, .58, .30), (.62, .30, .12)
def rot(yaw=0, pitch=0, roll=0):
    a, b, c = yaw, pitch, roll; Y = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); X = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
def put(M, g, mat, col, R=np.eye(3), t=(0, 0, 0), s=1., piv=None, code=0., a=0., uv=None, **k):
    p, tri, u = g; p = np.asarray(p, float) * s @ R.T + np.asarray(t, float); piv = t if piv is None else piv; col = np.asarray(col, float); n = len(p)
    u1 = np.concatenate([np.broadcast_to(col, (n, 3)), np.full((n, 1), float(mat))], 1); M.add(p, tri, u if uv is None else uv, u1=u1, u2=(piv[0], piv[1], piv[2], code), col=np.concatenate([np.ones((n, 3)), np.full((n, 1), a)], 1), **k)
def lathe(prof, m=32, wob=None):
    P = np.asarray(prof, float); a = np.linspace(0, 2 * PI, m, endpoint=False); w = 1 if wob is None else wob(a); return loft([np.stack([r * w * np.cos(a), 0 * a + y, r * w * np.sin(a)], 1) for r, y in P], True)
def rbox(sx, sy, sz, r=.03):
    """box with rounded edges, centred in x/z, base at y=0"""
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; R = []; q = np.linspace(0, PI / 2, 4)
    def ring(ins, y): return np.array([(cx * (sx / 2 - r) + (r - ins) * np.cos(a0 + b), y, cz * (sz / 2 - r) + (r - ins) * np.sin(a0 + b)) for (cx, cz), a0 in zip(((1, 1), (-1, 1), (-1, -1), (1, -1)), (0, PI / 2, PI, 1.5 * PI)) for b in q])
    for th in q: R.append(ring(r - r * np.sin(th), r - r * np.cos(th)))
    for th in q[::-1]: R.append(ring(r - r * np.sin(th), sy - r + r * np.cos(th)))
    return loft(R, True)
def disc(k=.17, a=44, b=14):
    """rounded lolly disc, radius 1, facing +z; uv = local xy"""
    th = np.r_[1e-9, np.linspace(1e-3, PI - 1e-3, b * 2), PI - 1e-9]; R = [np.stack([np.sin(t) ** .55 * np.cos(np.linspace(0, 2 * PI, a, endpoint=False)), np.sin(t) ** .55 * np.sin(np.linspace(0, 2 * PI, a, endpoint=False)), np.full(a, k * np.sign(np.cos(t)) * abs(np.cos(t)) ** .8)], 1) for t in th]; p, t, _ = loft(R, False); return p, t, p[:, :2].copy()
def cane(H, W, r, m=12, turns=5):
    y = np.linspace(0, H, 18)[:, None] * [0, 1, 0]; a = np.linspace(0, PI * 1.08, 20)[1:]; h = np.stack([W / 2 - W / 2 * np.cos(a), H + W / 2 * np.sin(a) * 1.05, 0 * a], 1); P = np.vstack([y, h]); rr = np.full(len(P), r); rr[-1] *= .55; p, t, uv = tube(P, rr, m)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.interp(uv[:, 1] * (len(P) - 1), np.arange(len(P)), L); return p, t, np.stack([s / (r * 7.5) + uv[:, 0], uv[:, 0]], 1)
def gy(x, z): return float(terrain(np.array([x]), np.array([z]))[0])
HOUSE = np.array([5.2, 0, -13.5]); HOUSE[1] = max(gy(5.2, -13.5), gy(3, -11), gy(7, -11)) + .02; HYAW = np.arctan2(-HOUSE[0], -HOUSE[2]) ; BRZ = 17.5; BRX = float(river_x(BRZ))
taken = []
def spots(n, r0, r1, rad, lane=2.6, amin=0, amax=360, tries=6000):
    out = []
    for _ in range(tries):
        if len(out) == n: break
        r = np.sqrt(rng.uniform(r0**2, r1**2)); a = np.radians(rng.uniform(amin, amax)); x, z = r * np.sin(a), r * np.cos(a)
        if river_d(x, z) < river_w(z) + 1.0 + rad * .6 or (abs(x) < lane + .05 * z and z > 0) or np.hypot(x - HOUSE[0], z - HOUSE[2]) < 4.6 + rad or np.hypot(x - BRX, z - BRZ) < 5 + rad: continue
        if any(np.hypot(x - u, z - v) < rad + w for u, v, w in taken): continue
        taken.append((x, z, rad)); out.append((x, gy(x, z), z))
    return out

def platform():
    M = Mesh(); wob = lambda a: 1 + .012 * np.sin(5 * a + 1) + .008 * np.sin(11 * a)                      # the giant frosted cookie
    put(M, lathe([(PLAT_R * .9, -.62), (PLAT_R * 1.0, -.58), (PLAT_R * 1.055, -.42), (PLAT_R * 1.06, -.26), (PLAT_R * 1.03, -.13), (PLAT_R * .97, -.055), (PLAT_R * .80, -.03)], 160, wob), 1, BISC)
    edge = lambda a: PLAT_R * (.915 + .028 * np.sin(6 * a + .4) + .020 * np.sin(13 * a + 2) + .013 * np.sin(23 * a))
    s = .36; N = 180; g = np.linspace(-s, s, N); X, Z = np.meshgrid(g, g); D, R, T = footprints(X, Z); soft = lambda x, z: .006 * fbm(x * 1.6, z * 1.6, 3, 8) + .002 * noise(x * 9, z * 9, 3)
    y = lambda x, z: soft(x, z) * sstep(0, .5, np.hypot(x, z)); Y = y(X, Z) * (1 - D) - .022 * D + .007 * R * (1 - D) + .004 * T * D; put(M, (np.stack([X, Y, Z], -1).reshape(-1, 3), grid_tris(N, N), np.stack([X, Z], -1).reshape(-1, 2)), 2, PINK, orient=False, a=1.)
    q = np.concatenate([np.stack([g, 0 * g - s], 1)[:-1], np.stack([0 * g + s, g], 1)[:-1], np.stack([g[::-1], 0 * g + s], 1)[:-1], np.stack([0 * g - s, g[::-1]], 1)]); a = np.arctan2(q[:, 1], q[:, 0]); E = edge(a); d = np.stack([np.cos(a), np.sin(a)], 1); K = np.r_[np.linspace(0, .95, 36), .97, .985, .995, 1, 1.004, 1.0]
    P = []
    for i, k in enumerate(K):
        o = q + (d * E[:, None] - q) * min(k, 1) ** 1.25; yy = y(o[:, 0], o[:, 1]) + .012 * np.exp(-((k - .93) / .05) ** 2); dr = {38: -.008, 39: -.026, 40: -.055, 41: -.075}.get(i, 0) * (1 + .6 * np.sin(9 * a + 1)) ; yy = np.where(k > .99, dr, yy) if i >= 38 else yy; o = o * (1.004 if i == 40 else 1); P.append(np.stack([o[:, 0], yy, o[:, 1]], 1))
    P = np.array(P); nr, nc = P.shape[:2]; pp = P.reshape(-1, 3); t = grid_tris(nr, nc); c = np.cross(pp[t[:, 1]] - pp[t[:, 0]], pp[t[:, 2]] - pp[t[:, 0]]); t = t if c[:nc, 1].mean() > 0 else t[:, ::-1]; put(M, (pp, t, pp[:, [0, 2]]), 2, PINK, orient=False, a=1.)
    for k in range(420):                                                                                    # sprinkles pressed into the icing, clear of the feet
        r = np.sqrt(rng.uniform(.50**2, (PLAT_R * .86)**2)); a0 = rng.uniform(0, 2 * PI); put(M, sprinkle(), 11, BRIGHT[k % 7] if k % 3 else WHITE, rot(rng.uniform(0, 6.3), PI / 2 + rng.normal(0, .12)), (r * np.cos(a0), .011, r * np.sin(a0)), rng.uniform(.85, 1.2))
    M.save("platform")
_sp = None
def sprinkle(L=.075, r=.0115):
    global _sp
    if _sp is None: q = np.linspace(0, PI / 2, 4); _sp = lathe([(r * np.sin(t) + 1e-4, -L / 2 + r - r * np.cos(t)) for t in q] + [(r * np.sin(t) + 1e-4, L / 2 - r + r * np.cos(t)) for t in q[::-1]], 8)
    return _sp

def props():
    M = Mesh(); L = Mesh(); hero = [(8.2, 13.2), (12.5, 19.5), (15.5, 13.), (-12.5, 13.5), (-9.8, 21.), (9.2, 31.), (18.5, 22.), (-13.5, 34.), (-14.5, -9.), (10.5, -9.5)]; taken.extend((x, z, 1.2) for x, z in hero); hero[:2] = [(16., 3.2), (22., 12.)]; big = [(x, gy(x, z), z) for x, z in hero] + spots(12, 16, 58, 1.5, 4.8)
    for k, (x, y, z) in enumerate(big):                                                                         # giant swirl lollipops
        r = rng.uniform(1.0, 1.9); H = rng.uniform(3.6, 6.4) * (.8 + .012 * np.hypot(x, z)); yaw = np.arctan2(-x, -z) + rng.normal(0, .35); code = 2 + rng.random() * .99; pv = (x, y - .3, z); c = [PINK, SKY, LILAC, MINT, RED, ORANGE][k % 6]
        if k == 4: continue                                                                                     # red one by the bridge: hid orbs, removed after play testing
        put(L, tube([(0, 0, 0), (0, H / 2, 0), (0, H - r * .3, 0)], .055 + .02 * r, 12), 11, WHITE, t=pv, code=code); put(L, disc(.16), 10, c, rot(yaw, .05), (x, y - .3 + H + r * .55, z), r, piv=pv, code=code, a=float(k % 3 == 2))
    for k, (x, y, z) in enumerate(spots(15, 6, 40, .9, 3.4)):
        H = rng.uniform(1.8, 3.6); c = [RED, (.95, .20, .48), GREEN, (.10, .55, .90)][k % 4]; put(M, cane(H, H * .42, .075 + .025 * H), 3, c, rot(rng.uniform(0, 6.3), 0, rng.normal(0, .10)), (x, y - .25, z))
    for k, (x, y, z) in enumerate(spots(46, 5, 60, .8, 3.0)):                                                   # sugared gumdrops
        r = rng.uniform(.25, .75) * (1 + .01 * np.hypot(x, z)); put(M, lathe([(r * .92, -.12 * r), (r, .06 * r), (r * .985, .3 * r), (r * .90, .75 * r), (r * .74, 1.1 * r), (r * .50, 1.32 * r), (r * .22, 1.42 * r), (.001, 1.44 * r)], 36), 4, BRIGHT[k % 7], rot(rng.uniform(0, 6)), (x, y, z), a=r)
    bean = tube(np.stack([.16 * np.sin(np.linspace(-1, 1, 14) * 1.15) / .9, .045 * np.cos(np.linspace(-1, 1, 14) * 1.5), 0 * np.linspace(0, 1, 14)], 1), .098 * np.sqrt(np.maximum(1 - np.linspace(-1, 1, 14) ** 6, .02)), 16)
    for k, (x, y, z) in enumerate(spots(110, 3.6, 30, .22, 2.0)): put(M, bean, 11, (PASTEL + BRIGHT)[k % 13], rot(rng.uniform(0, 6.3), rng.normal(0, .3), rng.normal(0, .3)), (x, y + .075, z), rng.uniform(.8, 1.5))
    for k, (x, y, z) in enumerate(spots(26, 5, 34, .5, 2.8)):                                                    # marshmallows
        r = rng.uniform(.22, .48); h = r * 1.35; q = np.linspace(0, PI / 2, 6); b = .22 * r; g = lathe([(r - b + b * np.sin(t), b - b * np.cos(t)) for t in q] + [(r - b + b * np.sin(t), h - b + b * np.cos(t)) for t in q[::-1]], 32); side = rng.random() < .35
        put(M, g, 8, [(.97, .93, .92), (.98, .74, .82), (.80, .90, .98)][k % 3], rot(rng.uniform(0, 6), PI / 2 * side + rng.normal(0, .06)), (x, y - .03 + r * .95 * side, z))
    for k, (x, y, z) in enumerate(spots(13, 6, 40, .9, 3.4)):                                                    # snapped chocolate bar pieces
        nx, nz = rng.integers(1, 4), rng.integers(1, 3); s = rng.uniform(.45, .85); R = rot(rng.uniform(0, 6.3), rng.normal(0, .20), rng.normal(0, .2)); put(M, rbox(nx * s, .16 * s, nz * s, .02), 5, CHOC, R, (x, y - .05, z))
        for i in range(nx):
            for j in range(nz): u, v = (i - (nx - 1) / 2) * s, (j - (nz - 1) / 2) * s; b = [(.46, .0), (.45, .10), (.36, .20), (.34, .215)]; sq = lambda h, y0: np.array([(cx * h * s, y0 * s, cz * h * s) for cx, cz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]); put(M, loft([sq(*b0) for b0 in b]), 5, CHOC, R, np.array((x, y - .05, z)) + R @ np.array((u, .15 * s, v)), smooth=False)
    for k, (x, y, z) in enumerate(spots(16, 5, 30, .55, 2.8)):                                                   # macarons
        r = rng.uniform(.30, .55); c = PASTEL[k % 6]; R = rot(rng.uniform(0, 6), rng.normal(0, .15), (1.25 if k % 4 == 0 else rng.normal(0, .1))); t0 = np.array((x, y + (.75 * r if k % 4 == 0 else 0), z)); top = [(r * .93, 0), (r * 1.03, .05 * r), (r * 1.02, .12 * r), (r * .97, .17 * r), (r * .93, .28 * r), (r * .75, .45 * r), (r * .4, .55 * r), (.001, .57 * r)]
        ruf = lambda a: 1 + .012 * np.sin(31 * a) + .010 * np.sin(17 * a + 1); put(M, lathe([(q, h) for q, h in top], 60, ruf), 1, c, R, t0 + R @ np.array([0, .62 * r, 0]), a=1.); put(M, lathe([(q, -h) for q, h in top[::-1]], 60, ruf), 1, c, R, t0 + R @ np.array([0, .42 * r, 0]), a=1.); put(M, lathe([(r * .86, .40 * r), (r * .95, .52 * r), (r * .86, .64 * r)], 40), 2, WHITE, R, t0)
    for k, (x, y, z) in enumerate(spots(30, 4, 26, .35, 2.4)):                                                   # peppermint and lolly flowers
        H = rng.uniform(.35, 1.0); r = rng.uniform(.10, .20); code = 1 + rng.random() * .99; pv = (x, y - .02, z); yaw = np.arctan2(-x, -z) + rng.normal(0, .5); put(L, tube([(0, 0, 0), (.02, H / 2, 0), (0, H, 0)], .010, 6), 11, (.45, .85, .40), t=pv, code=code); put(L, disc(.22, 26, 7), 10, [RED, PINK, SKY, GRAPE, ORANGE][k % 5], rot(yaw, -.35), (x, y - .02 + H + r * .6, z), r, piv=pv, code=code, a=1.)
    for k in range(1500):                                                                                       # sprinkles spilled over the sugar
        r = 2.9 + 11 * rng.random() ** 1.7; a = rng.uniform(0, 2 * PI); x, z = r * np.sin(a), r * np.cos(a)
        if river_d(x, z) > river_w(z) + 1: put(M, sprinkle(), 11, (BRIGHT + PASTEL)[k % 13], rot(rng.uniform(0, 6.3), PI / 2 + rng.normal(0, .25)), (x, gy(x, z) + .008, z), rng.uniform(1, 1.9))
    s = np.linspace(-1, 1, 40); BW = 5.6; dx = np.array([1, 0, 0]); dz = np.array([0, 0, 1.]); yc = lambda u: WATER_Y + .85 + 1.15 * (1 - u * u)              # waffle bridge
    P = [np.array([(BRX + u * BW, yc(u) + h, BRZ + w) for w, h in ((-.95, 0), (-.97, .10), (-.93, .16), (.93, .16), (.97, .10), (.95, 0))]) for u in s]; p, t, uv = loft(P); put(M, (p, t, np.stack([(p[:, 0] - BRX) * 2.2, (p[:, 2] - BRZ) * 2.2], 1)), 6, BISC, piv=(BRX, WATER_Y, BRZ))
    for sd in (-1, 1):
        for u in np.linspace(-.88, .88, 7): put(M, cane(.62, .0001, .045), 3, RED, t=(BRX + u * BW, yc(u) + .1, BRZ + sd * .86)); put(M, sphere(r=.095, a=16, b=10), 4, BRIGHT[int(abs(u * 9)) % 7], t=(BRX + u * BW, yc(u) + .78, BRZ + sd * .86), a=.1)
        q = np.linspace(-.88, .88, 30); put(M, tube(np.stack([BRX + q * BW, yc(q) + .60, 0 * q + BRZ + sd * .86], 1), .032, 8), 5, CHOC, piv=(BRX, 0, BRZ))
    boats = []
    for k, z in enumerate((9., 24., 36., -9., 52.)):                                                             # donut boats, some with a bear aboard
        x = float(river_x(z)) + rng.uniform(-.5, .5); code = 4 + (k * .37 + .11) % .99; r = .95 if k != 1 else 1.25; pv = (x, WATER_Y + .16, z); boats.append((x, WATER_Y + .16, z, r, code)); g = torus((0, 0, 0), r * .68, r * .32, 1, 64, 20, .85); put(M, g, 1, (.90, .62, .30), t=pv, code=code)
        p, t, uv = torus((0, .012, 0), r * .68, r * .335, 1, 96, 24, .87); a = np.arctan2(p[:, 2], p[:, 0]); lim = .05 * r + .045 * r * np.sin(a * 7 + k) + .03 * r * np.sin(a * 13); keep = (p[t][:, :, 1].mean(1) > lim[t].mean(1)); put(M, (p, t[keep], uv), 2, [PINK, CHOC, MINT, LILAC, WHITE][k], t=pv, code=code, orient=False, a=0)
        for j in range(46):
            a, b = rng.uniform(0, 2 * PI), rng.uniform(.9, 2.2); d = np.array([np.cos(a), 0, np.sin(a)]); put(M, sprinkle(), 11, BRIGHT[j % 7], rot(rng.uniform(0, 6.3), PI / 2 + rng.normal(0, .3)), np.array(pv) + d * r * (.68 + .33 * np.cos(b)) + [0, .30 * r * np.sin(b) + .012, 0], 1.4, piv=pv, code=code)
    np.save("../build/mesh/boats.npy", np.array(boats))
    for k, (x, y, z, r) in enumerate(((-26, 17, 44, 3.4), (30, 22, 58, 4.0), (38, 15, -22, 3.2), (-40, 24, 6, 3.8))):         # hot air balloons
        code = 3 + (k * .29 + .07); pv = (x, y, z); q = np.linspace(0, 1, 40); prof = [(r * (np.sin(PI * (.06 + .94 * u) ** .80) ** .75 if u < .999 else .001), r * (-1.25 + 2.3 * u)) for u in q]; wb = lambda a: 1 + .035 * np.abs(np.cos(a * 8)) - .02; p, t, uv = lathe(prof, 128, wb); put(L, (p, t, uv), 12, [RED, SKY, LILAC, ORANGE][k], t=pv, code=code)
        put(L, lathe([(.42, -.45), (.52, -.40), (.62, .35), (.60, .36), (.50, .30), (.05, -.30)], 32), 6, BISC, t=(x, y - r * 1.95, z), piv=pv, code=code)
        for a in np.arange(6) * PI / 3: put(L, tube([(.6 * np.cos(a), -r * 1.95 + .3, .6 * np.sin(a)), (r * .30 * np.cos(a), -r * 1.2, r * .30 * np.sin(a))], .022, 5), 5, CHOC, t=pv, code=code)
    M.save("props"); L.save("lollies")

def grass():
    M = Mesh(); n = 0
    for (x, y, z) in spots(85, 3.7, 26, .30, 2.2):                                                               # tufts of sour candy straws
        for j in range(rng.integers(12, 24)):
            h = rng.uniform(.16, .46); a = rng.uniform(0, 6.3); l = rng.uniform(.05, .35) * h; o = np.array([rng.normal(0, .11), 0, rng.normal(0, .11)]); r = rng.uniform(.007, .012); p, t, uv = tube(catmull([(0, -.05, 0), (l * .3 * np.cos(a), h * .55, l * .3 * np.sin(a)), (l * np.cos(a), h, l * np.sin(a))], 6), np.array([1, 1, 1, 1, .95, .85]) * r, 5); c = [(.42, .86, .30), (.55, .92, .40), (.30, .80, .55)][j % 3] if j % 7 else (.98, .45, .62)
            put(M, (p, t, uv), 13, c, t=np.array((x, gy(x + o[0], z + o[2]), z)) + o, code=1 + rng.random() * .99); n += 1
    print("straws", n); M.save("grass")

def house():
    M = Mesh(); R0 = rot(HYAW); T0 = HOUSE; P = lambda *a, **k: put(M, *a[:3], R=R0 @ k.pop("R", np.eye(3)), t=T0 + R0 @ np.array(k.pop("t", (0, 0, 0)), float), **k); W, D, H, RH = 4.0, 3.4, 2.3, 2.1
    P(rbox(W + 1.5, .5, D + 1.5, .08), 6, BISC, t=(0, -.38, 0), uv=None)
    for sx in (-1, 1): P(rbox(.16, H, D, .03), 7, GING, t=(sx * (W / 2 - .08), .1, 0))
    for sz in (-1, 1):                                                                                             # gable walls: extruded pentagon
        o = np.array([(-W / 2, 0), (W / 2, 0), (W / 2, H), (0, H + RH), (-W / 2, H)]); f = lambda ins, z: np.array([(x * (1 - ins / 2), max(ins * .5, y - (ins if y > 0 else 0)), z) for x, y in o]); P(loft([f(.03, -.08), f(0, -.05), f(0, .05), f(.03, .08)]), 7, GING, t=(0, .1, sz * (D / 2 - .08)), smooth=False)
    sl = np.hypot(W / 2 + .45, RH * (W / 2 + .45) / (W / 2)); ang = np.arctan2(RH, W / 2)
    for sx in (-1, 1):
        RR = rot(0, 0, -sx * ang); c = np.array([sx * (W / 2 + .45) / 2, H + .1 + RH - RH * (W / 2 + .45) / W + .06, 0]); P(rbox(sl, .13, D + .9, .04), 7, (.55, .26, .10), R=RR, t=c)
        n1, n2 = 60, 70; u, v = np.meshgrid(np.linspace(0, 1, n1), np.linspace(-1, 1, n2)); drip = .10 + .10 * np.sin(v * 17 + sx) + .07 * np.sin(v * 31 + 2); Lx = sl * .97 + drip; X = -sl / 2 * sx * -1 * 0 + (u * Lx - sl / 2) * sx; th = .13 + .085 * (1 - np.abs(v) ** 14) * (1 - u ** 18) + .012 * np.sin(u * 13 + v * 9) + .01 * np.sin(v * 21); Y = th - .16 * sstep(.965, 1, u) - .10 * sstep(.97, 1, np.abs(v)); P((np.stack([X, Y, v * (D / 2 + .47)], -1).reshape(-1, 3), grid_tris(n2, n1), np.stack([u * 3, v * 3], -1).reshape(-1, 2)), 2, WHITE, R=RR, t=c, a=0.)
        for i in range(5):
            for j in range(6): P(sphere(r=(.13, .085, .13), a=16, b=10), 11 if (i + j) % 2 else 4, BRIGHT[(i * 3 + j) % 7], R=RR, t=c + RR @ np.array([sx * ((i + .6) / 5.2 * sl - sl / 2), .235, (j - 2.5) * (D + .5) / 6]), a=.13)
        for sz in (-1, 1): P(cane(H + .35, .0001, .10, 14), 3, RED, t=(sx * (W / 2 + .06), .1, sz * (D / 2 + .06)))
    for j in range(11): P(sphere(r=(.17, .15, .17), a=20, b=12), 4, BRIGHT[j % 7], t=(0, H + .1 + RH + .23, (j - 5) * (D + .7) / 11), a=.17)
    zf = D / 2 + .01
    a = np.linspace(0, PI, 16); arch = np.vstack([[(-.46, 0)], np.stack([-.46 * np.cos(a), 1.15 + .46 * np.sin(a)], 1), [(.46, 0)]]); P(loft([np.c_[arch, 0 * arch[:, :1]], np.c_[arch, 0 * arch[:, :1] + .07], np.c_[arch * [.93, .98], 0 * arch[:, :1] + .09]]), 5, CHOC, t=(0, .12, zf), smooth=False); P(tube(np.c_[arch * [1.10, 1.05], 0 * arch[:, :1] + .05], .055, 8), 2, WHITE, t=(0, .12, zf)); P(sphere(r=.05, a=12, b=8), 11, LEMON, t=(.30, .85, zf + .10))
    for x, y, r in ((-1.25, 1.35, .36), (1.25, 1.35, .36), (0, 2.75, .34)):
        P(lathe([(r, 0), (r, .05), (.001, .055)], 32), 9, (1., .74, .34), R=rot(0, PI / 2), t=(x, y, zf)); P(torus((0, 0, 0), r, .065, 2, 40, 10), 2, WHITE, t=(x, y, zf + .05))
        for q in (0, PI / 2): P(tube([(-r * np.cos(q), -r * np.sin(q), 0), (r * np.cos(q), r * np.sin(q), 0)], .026, 6), 2, WHITE, t=(x, y, zf + .07))
    for x in np.linspace(-1.75, 1.75, 9): P(sphere(r=(.09, .09, .05), a=14, b=8), 11, BRIGHT[int(x * 4 + 9) % 7], t=(x, H + .02, zf + .02))
    cw = np.array([1.15, H + RH - .55, -.5]); P(rbox(.62, 1.45, .62, .04), 6, BISC, t=cw - [0, .4, 0]); P(rbox(.78, .20, .78, .08), 2, WHITE, t=cw + [0, 1.0, 0], a=0.); np.save("../build/mesh/chimney.npy", T0 + R0 @ (cw + [0, 1.25, 0]))
    for k in range(9): z = zf + .75 + k * .62; w = T0 + R0 @ np.array([.25 * np.sin(k * 1.3), 0, z]); M2 = disc(.16, 32, 7); put(M, M2, 10, [RED, PINK, GREEN][k % 3], rot(rng.uniform(0, 6)) @ rot(0, PI / 2), (w[0], gy(w[0], w[2]) + .02, w[2]), .30, a=1.) if k > 0 else None
    save("house", **subdivide(M.arrays(), .17))

def terra():
    R = np.r_[np.linspace(0, 14, 170), 14 * (120 / 14) ** np.linspace(0, 1, 230)[1:]]; A = np.linspace(0, 2 * PI, 641); r, a = np.meshgrid(R, A, indexing="ij"); x, z = r * np.sin(a), r * np.cos(a); y = terrain(x, z); p = np.stack([x, y, z], -1).reshape(-1, 3); t = grid_tris(len(R), len(A)); c = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); t = t if c[:, 1].sum() > 0 else t[:, ::-1]; M = Mesh(); d = river_d(p[:, 0], p[:, 2]) - river_w(p[:, 2]); M.add(p, t, p[:, [0, 2]], u1=(.95, .72, .82, 0), col=np.stack([1 + 0 * d, 1 + 0 * d, 1 + 0 * d, np.clip(d, -4, 12)], 1), orient=False); M.save("terrain")
    zz = np.linspace(-120, 120, 420); u = np.linspace(-1, 1, 25); xs = river_x(zz); tn = river_x.derivative()(zz); nn = np.stack([np.ones_like(tn), -tn], 1) / np.sqrt(1 + tn * tn)[:, None]; w = river_w(zz) + 1.4; p = np.stack([xs[:, None] + nn[:, :1] * w[:, None] * u, np.full((420, 25), WATER_Y), zz[:, None] + nn[:, 1:] * w[:, None] * u], -1); bed = terrain(p[..., 0], p[..., 2]); s = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(zz)))]
    t = grid_tris(420, 25); q = p.reshape(-1, 3); c = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); t = t if c[:, 1].sum() > 0 else t[:, ::-1]; M = Mesh(); fl = np.stack([tn, np.ones_like(tn)], 1) / np.sqrt(1 + tn * tn)[:, None]; M.add(q, t, np.stack([np.repeat(s, 25), np.tile(u, 420)], 1), u1=np.concatenate([np.repeat(fl, 25, 0), (WATER_Y - bed).reshape(-1, 1), 0 * bed.reshape(-1, 1)], 1), orient=False); M.save("river")

if __name__ == "__main__":
    taken.extend((float(x), float(z), 1.2) for x, z in np.load("../build/mesh/bearspots.npy")) if len(sys.argv) > 1 and sys.argv[1] == "all" else None
    terra(); platform(); house(); props(); grass()
    np.save("../build/mesh/taken.npy", np.array(taken))
