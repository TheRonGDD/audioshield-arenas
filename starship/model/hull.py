"""The cruiser: hull, dorsal decks, landing pad, command tower, engine nacelles, turrets.
Materials: 0 painted panel 1 gunmetal 2 squadron red 3 pad non-slip 4 bare metal 5 window 6 light strip (uv.x metres along, spare = band)
           7 engine plasma 8 beacon 9 bridge glass 10 radiator 11 shoe-print glow 12 gold foil.  Modes: 0 still 1 turret yaw 2 dish spin 3 fan spin 4 drone"""
from shiplib import *
rng = np.random.default_rng(2024); GREY, LIGHT, DARK, RED, STEEL, GOLD = (.475, .49, .52), (.63, .64, .65), (.17, .18, .20), (.50, .085, .050), (.62, .60, .57), (.95, .62, .25)
WARM, COOL, CYAN, AMBER = (1., .74, .42), (.62, .82, 1.), (.18, .72, 1.), (1., .50, .12); LIGHTS = []; DENS = 1.
def lamp(p, c, s, kind=0, ph=0.): LIGHTS.append((*p, *c, s, kind + min(ph, .99)))                       # soft glow sprite. kind 0 steady 1 beacon blink 2 engine 3 chase
_F = [((0, 1, 0), 0), ]
def boxes(M, c, s, mat, col, R=None, bev=.03, code=0., piv=None):
    """many bevelled boxes at once: c centre of the base, s sizes (x, y up, z)"""
    c = np.atleast_2d(np.asarray(c, float)); n = len(c); s = np.broadcast_to(np.asarray(s, float), (n, 3)); mat = np.broadcast_to(mat, n); col = np.broadcast_to(np.asarray(col, float), (n, 3)); b = np.minimum(bev, s.min(1) * .3)[:, None]
    h = s / 2; sg = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1.)]); lo = np.stack([sg[None, :, 0] * h[:, :1], 0 * h[:, :1] + np.zeros(4), sg[None, :, 1] * h[:, 2:]], -1); mi = lo.copy(); mi[..., 1] = s[:, 1:2] - b; hi = np.stack([sg[None, :, 0] * (h[:, :1] - b), s[:, 1:2] + np.zeros(4), sg[None, :, 1] * (h[:, 2:] - b)], -1)
    q = [hi]
    for k in range(4): j = (k + 1) % 4; q += [np.stack([lo[:, k], lo[:, j], mi[:, j], mi[:, k]], 1), np.stack([mi[:, k], mi[:, j], hi[:, j], hi[:, k]], 1)]
    P = np.stack(q, 1).reshape(n, 36, 3); P = P if R is None else np.einsum("nij,nkj->nki" if np.ndim(R) == 3 else "ij,nkj->nki", R, P); P = P + c[:, None]; t = np.array([(k * 4, k * 4 + a, k * 4 + b_) for k in range(9) for a, b_ in ((1, 2), (2, 3))]); T = (np.arange(n)[:, None, None] * 36 + t).reshape(-1, 3); p = P.reshape(-1, 3)
    g = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); cen = np.repeat(P.mean(1), 18, 0); fl = np.einsum("ij,ij->i", g, p[T].mean(1) - cen) < 0; T[fl] = T[fl][:, ::-1]; g[fl] *= -1; N = np.zeros_like(p); N[T[:, 0]] = N[T[:, 1]] = N[T[:, 2]] = g; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    M.add(p, T, 0 * p[:, :2], u1=np.concatenate([np.repeat(col, 36, 0), np.repeat(mat, 36)[:, None]], 1), u2=(*(piv if piv is not None else (0, 0, 0)), code), col=(1, 1, 1, 0), n=N, orient=False)
def frust(M, b0, y0, b1, y1, mat, col, bev=.18, **k):
    """b = (x0, x1, z0, z1) bottom and top rectangles with a chamfered top edge"""
    r = lambda b, y: np.array([(b[0], y, b[2]), (b[1], y, b[2]), (b[1], y, b[3]), (b[0], y, b[3])]); i = (b1[0] + bev, b1[1] - bev, b1[2] + bev, b1[3] - bev); put(M, loft([r(b0, y0), r(b1, y1 - bev), r(i, y1)]), mat, col, smooth=False, **k)
def chunk(M, poly, y0, y1, mat, col, bev=.08, **k):
    P = np.asarray(poly, float); c = P.mean(0); d = P - c; ins = c + d * (1 - bev / np.linalg.norm(d, axis=1, keepdims=True)); R = lambda q, y: np.stack([q[:, 0], 0 * q[:, 0] + y, q[:, 1]], 1); put(M, loft([R(P, y0), R(P, y1 - bev), R(ins, y1)]), mat, col, smooth=False, **k)
def pick(n, kinds): r = rng.random(n); o = np.zeros(n, int); c = np.cumsum([k[0] for k in kinds]); i = np.searchsorted(c / c[-1], r).clip(0, len(kinds) - 1); return np.array([kinds[j][1] for j in i]), np.array([np.array(kinds[j][2]) * rng.uniform(.82, 1.12) for j in i])
MIX = ((.50, 0, GREY), (.18, 0, LIGHT), (.26, 1, DARK), (.03, 4, STEEL), (.015, 12, GOLD), (.02, 2, RED))
def greeble(M, O, U, V, lu, lv, n, hmax, smax=1.6, smin=.18, keep=None, mix=MIX):
    """scatter machinery on a flat patch: origin O, unit axes U and V, extents lu lv"""
    n = max(1, int(n * DENS))
    U, V = unit(U), unit(V); N = unit(np.cross(V, U)); N = N if N @ np.array([0, 1, 0]) > -.2 else -N; s = np.exp(rng.uniform(np.log(smin), np.log(smax), (n, 1))) * np.exp(rng.normal(0, .55, (n, 2))); u, v = rng.uniform(0, lu, n), rng.uniform(0, lv, n); h = np.exp(rng.uniform(np.log(.05), np.log(hmax), n)) * np.clip(s.mean(1), .3, 1.3); al = rng.random(n) < .3; s[al, 0] *= 2.6; s = np.round(s / .06) * .06 + .06
    ok = (u - s[:, 0] / 2 > 0) & (u + s[:, 0] / 2 < lu) & (v - s[:, 1] / 2 > 0) & (v + s[:, 1] / 2 < lv); c = np.asarray(O) + u[:, None] * U + v[:, None] * V
    if keep is not None: ok &= keep(c, h, s.max(1) / 2)
    m, col = pick(n, mix); R = np.stack([U, N, V], 1); S = np.stack([s[:, 0], h, s[:, 1]], 1)[ok]; c, m, col = c[ok], m[ok], col[ok]; boxes(M, c, S, m, col, R=R, bev=.035)
    big = np.where((S[:, 0] * S[:, 2] > .45) & (m < 3))[0]                                                    # detail on top of every large block
    if len(big) and DENS >= 1:
        k = np.repeat(big, np.clip(S[big, 0] * S[big, 2] * 5, 3, 16).astype(int)); q = np.exp(rng.uniform(np.log(.07), np.log(.42), (len(k), 2))); q = np.minimum(q, S[k][:, [0, 2]] * .6); d = (rng.random((len(k), 2)) - .5) * (S[k][:, [0, 2]] - q - .1); hh = rng.choice([.02, .035, .06, .10, .16], len(k)); m2, c2 = pick(len(k), ((.35, 0, GREY), (.12, 0, LIGHT), (.40, 1, DARK), (.09, 4, STEEL), (.02, 2, RED), (.02, 12, GOLD))); boxes(M, c[k] + d[:, :1] * U + d[:, 1:] * V + S[k][:, 1:2] * N, np.stack([q[:, 0], hh, q[:, 1]], 1), m2, c2, R=R, bev=.012)
def windows(M, O, U, V, nu, nv, du, dv, w, h, on=.62, col=None):
    U, V = unit(U), unit(V); N = np.cross(U, V); O = np.asarray(O, float); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) / 2; i, j = np.meshgrid(np.arange(nu), np.arange(nv)); i, j = i.ravel(), j.ravel(); keep = rng.random(len(i)) < .94; i, j = i[keep], j[keep]; c = O + (i * du)[:, None] * U + (j * dv)[:, None] * V; p = (c[:, None] + (q[:, 0] * w)[None, :, None] * U + (q[:, 1] * h)[None, :, None] * V + .012 * N).reshape(-1, 3); n = len(i); lit = np.where(rng.random(n) < on, rng.uniform(.45, 1.15, n), .015)
    a = np.array(WARM if col is None else col) * np.exp(rng.normal(0, .10, (n, 1))); cool = rng.random(n) < .16; a[cool] = COOL; t = (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); g = np.cross(p[t[0, 1]] - p[t[0, 0]], p[t[0, 2]] - p[t[0, 0]]); t = t if g @ N > 0 else t[:, ::-1]
    M.add(p, t, np.tile(q, (n, 1)), u1=np.concatenate([np.repeat(a, 4, 0), np.full((4 * n, 1), 5.)], 1), col=np.concatenate([np.ones((4 * n, 3)), np.repeat(lit, 4)[:, None]], 1), n=np.broadcast_to(N, p.shape), orient=False)
def strip(M, a, b, w, col, band, up=(0, 1, 0)):
    """flat glowing light strip from a to b; uv.x = metres along"""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); f = (b - a) / L; s = np.cross(f, unit(up)); s = unit(s) * w / 2; n = max(1, int(L / 1.)); q = np.linspace(0, 1, n + 1)[:, None]; c = a + (b - a) * q; p = np.concatenate([c - s, c + s]); t = np.array([(k, k + 1, k + n + 2) for k in range(n)] + [(k, k + n + 2, k + n + 1) for k in range(n)]); N = unit(np.cross(s, f)); N = N if N @ unit(up) > 0 else -N; g = np.cross(p[t[0, 1]] - p[t[0, 0]], p[t[0, 2]] - p[t[0, 0]]); t = t if g @ N > 0 else t[:, ::-1]
    M.add(p, t, np.stack([np.tile(q[:, 0] * L, 2), np.repeat([0, 1.], n + 1)], 1), u1=(*col, 6), col=(1, 1, 1, band), n=np.broadcast_to(N, p.shape), orient=False)
def pipes(M, pts, r, n, gap, mat=4, col=STEEL, m=7):
    P = np.asarray(pts, float); f = unit(P[-1] - P[0]); s = unit(np.cross([0, 1, 0], f))
    for k in range(n): put(M, tube(P + s * (k - (n - 1) / 2) * gap, r, m), mat, np.array(col) * rng.uniform(.8, 1.1))
# --- main hull ---
ST = np.array([(-100, 15, 21, 13, -8.2, -13, -20), (-92, 18, 26, 16, -6.9, -13, -21), (-40, 20, 30, 18, -6.6, -13, -22), (20, 20, 30, 17, -6.9, -13, -21.5), (80, 16, 25, 13, -8.4, -13.6, -20.5), (140, 11, 17.5, 9, -10.4, -14.4, -19), (190, 6.5, 10.5, 5, -12.4, -15.2, -18), (225, 2.4, 4.4, 2, -14.2, -16, -17.4)], float)
hs = lambda z: [np.interp(z, ST[:, 0], ST[:, k]) for k in range(1, 7)]
def mainhull(M):
    Z = np.unique(np.r_[ST[:, 0], np.arange(-90, 225, 15)]); R = []
    for z in Z: wt, wm, wb, yt, ym, yb = hs(z); R.append([(-wt, yt, z), (wt, yt, z), (wm, ym + .7, z), (wm, ym - .7, z), (wb, yb, z), (-wb, yb, z), (-wm, ym - .7, z), (-wm, ym + .7, z)])
    put(M, loft(R), 0, GREY, smooth=False)
    # raised armour plates over the top and the sloping flanks
    for z0 in np.arange(-88, 214, 7.5):
        L = 7.5; wt, wm, wb, yt, ym, yb = hs(z0 + L / 2); w2, m2, _, y2, _, _ = hs(z0 + L); w1, m1, _, y1, _, _ = hs(z0); F = unit([0, y2 - y1, L])
        for sx in (-1, 1):
            n = max(1, int(wt / 3.4)); e = np.sort(np.r_[0, wt, (np.arange(1, n) + rng.uniform(-.25, .25, n - 1)) * wt / n]) 
            for a, b in zip(e[:-1], e[1:]):
                if rng.random() < .16: continue
                split = rng.random() < .45; zz = [(0, L)] if not split else [(0, L * .5), (L * .5, L)]
                for q0, q1 in zz: h = rng.choice([.12, .2, .32, .5]); m, c = pick(1, ((.68, 0, GREY), (.22, 0, LIGHT), (.07, 1, DARK), (.045, 2, RED))); boxes(M, [[sx * (a + b) / 2, yt + (q0 + q1 - L) / 2 * F[1] / F[2] - .05, z0 + (q0 + q1) / 2]], [b - a - .16, h, q1 - q0 - .16], m, c, R=basis(F), bev=.06)
            O = np.array([sx * wt, yt, z0 + L / 2]); D = unit([sx * (wm - wt), ym + .7 - yt, 0]); lw = np.hypot(wm - wt, ym + .7 - yt); B = np.stack([D, unit(np.cross([0, 0, 1.], D)) * (1 if np.cross([0, 0, 1.], D)[1] > 0 else -1), [0, 0, 1.]], 1)
            for a, b in ((0, .46), (.46, 1)):
                if rng.random() < .15: continue
                m, c = pick(1, ((.72, 0, GREY), (.18, 0, LIGHT), (.10, 1, DARK))); boxes(M, [O + D * lw * (a + b) / 2], [(b - a) * lw - .16, rng.choice([.15, .25, .4]), L - .16], m, c, R=B, bev=.06)
    for sx in (-1, 1):                                                                                      # side trench full of machinery and lit decks
        for z0 in np.arange(-90, 200, 10.):
            _, m0, _, _, ym, _ = hs(z0); m1 = hs(z0 + 10)[1]; F = unit([sx * (m1 - m0), hs(z0 + 10)[4] - ym, 10]); O = np.array([sx * (m0 + .02), ym - .65, z0]); greeble(M, O, F, [0, 1, 0], 10, 1.3, 34, .5, .9, .15); windows(M, O + [sx * .05, 1.05, .4], F * sx, [0, 1, 0], 12, 1, .8 * sx, 1, .34, .16, .7)
            windows(M, np.array([sx * (hs(z0 + 5)[0] + (hs(z0 + 5)[1] - hs(z0 + 5)[0]) * .75), 0, z0]) * [1, 0, 1] + [0, -90, 0], F * sx, [0, 1, 0], 1, 1, 1, 1, .1, .1) if False else None
    for z in (-60, -20, 60, 110, 160, 200):
        for sx in (-1, 1): x = hs(z)[1] * sx; y = hs(z)[4]; put(M, sphere((x + sx * .2, y, z), .16, 10, 6), 8, (1, .10, .05) if sx < 0 else (.10, 1, .35), a=(z % 7) / 8); lamp((x + sx * .4, y, z), (1, .10, .05) if sx < 0 else (.10, 1, .35), 1.5, 1, (z % 7) / 8)
# --- dorsal decks: step down towards the bow so the whole ship can be seen ---
def decks(M):
    D = [((-13.5, 13.5, -46, 19), -7.2, (-12, 12, -45, 16.5), -2.0), ((-10.5, 10.5, 16, 76), -8.4, (-9, 9, 17, 73), -4.7), ((-8, 8, 72, 134), -10.4, (-6.8, 6.8, 73, 130), -7.6), ((-5.4, 5.4, 130, 188), -12.8, (-4.4, 4.4, 131, 183), -10.9)]
    for b0, y0, b1, y1 in D: frust(M, b0, y0, b1, y1, 0, GREY, .25)
    clear = lambda c, h, r: (np.hypot(c[:, 0], c[:, 2]) - r > 3.7) & ~((np.abs(c[:, 0]) - r < 1.7) & (c[:, 2] < 0)) & (h < .25 + .085 * np.maximum(np.hypot(c[:, 0], c[:, 2]) - 3.5, 0))
    for z0 in np.arange(-44, 16, 4.):                                                                          # plates on the flight deck
        for x0 in np.arange(-12, 12, 4.):
            if rng.random() < .12: continue
            m, c = pick(1, ((.6, 0, GREY), (.22, 0, LIGHT), (.14, 1, DARK), (.05, 2, RED))); h = rng.choice([.06, .10, .16]); boxes(M, [[x0 + 2, -2.03, z0 + 2]], [3.86, h, 3.86], m, c, bev=.05)
    greeble(M, (-11.8, -1.93, -44), (1, 0, 0), (0, 0, 1), 23.6, 60, 900, .5, .8, .10, keep=clear); kit(M)
    for (b1, y1, n) in (((-9, 9, 17, 73), -4.7, 1300), ((-6.8, 6.8, 73, 130), -7.6, 900), ((-4.4, 4.4, 131, 183), -10.9, 520)):
        for sx in (-1, 1):
            w = b1[1] - 1.7; z = b1[2] + .4
            while z < b1[3] - 3:                                                                                   # long armour blocks either side of a central light channel
                L = min(rng.uniform(5, 12), b1[3] - .4 - z); h = rng.choice([.5, .8, 1.1]); x = sx * (1.7 + w * .5); m, c = pick(1, ((.72, 0, GREY), (.2, 0, LIGHT), (.09, 2, RED))); boxes(M, [[x, y1 - .05, z + L / 2]], [w - .35, h, L - .3], m, c, bev=.14); greeble(M, (x - w / 2 + .3, y1 - .07 + h, z + .3), (1, 0, 0), (0, 0, 1), w - .7, L - .8, int(n * L / 130), 1.0, 1.7, .16); z += L
            strip(M, (sx * 1.35, y1 + .03, b1[2] + .6), (sx * 1.35, y1 + .03, b1[3] - .5), .13, CYAN, 1)
            greeble(M, (b1[1] * sx, y1 - 2.4, b1[2]), (0, 0, 1), (sx * .35, 1, 0), b1[3] - b1[2], 2.1, int(n * .35), .5, 1.5, .16); windows(M, (sx * (b1[1] + .95), y1 - 1.9, b1[2] + 1.2), (0, 0, sx), (-sx * .37, 1, 0), int((b1[3] - b1[2] - 2) / .85), 2, .85 * sx, .75, .36, .2, .55)
        pipes(M, [(0, y1 + .14, b1[2] + .3), (0, y1 + .14, (b1[2] + b1[3]) / 2), (0, y1 + .14, b1[3] - .3)], .10, 4, .30); [boxes(M, [[0, y1, z]], [1.9, .34, .35], 1, DARK) for z in np.arange(b1[2] + 3, b1[3] - 1, 4.5)]
    for z, y in ((16.6, -2.0), (73.3, -4.7), (130.3, -7.6)):                                                   # step faces
        for x in np.arange(-6, 6.1, 1.5): boxes(M, [[x, y - 2.3, z + .7]], [1.1, 1.5, .6], 1, DARK, bev=.06)
    for sx in (-1, 1): strip(M, (sx * 11.6, -1.72, -43), (sx * 11.6, -1.72, 16), .12, AMBER, 2); boxes(M, [[sx * 11.6, -2.05, -13.5]], [.34, .32, 59.4], 1, DARK)
    for sx, z, y in ((-6.3, 12.2, -2.), (6.3, 12.2, -2.), (-5.6, 45, -3.7), (5.6, 45, -3.7), (-4.4, 100, -6.6), (4.4, 100, -6.6)): turret(M, (sx, y, z), .95 if z < 20 else 1.5)
    put(M, tube([(0, -10.9, 176), (0, -6.5, 176.5), (0, -4.6, 176.6)], [.16, .07, .03], 8), 4, STEEL); lamp((0, -4.5, 176.6), (1, .2, .1), 1.6, 1, .1); put(M, sphere((0, -4.5, 176.6), .12, 8, 6), 8, (1, .1, .05), a=.1)
    for k in range(7): x, z = rng.uniform(-9.5, 9.5), rng.uniform(-9, 12); h = rng.uniform(1.0, 1.9); (np.hypot(x, z) > 7 and abs(np.arctan2(x, z)) > 1.0) and put(M, tube([(x, -2, z), (x, -2 + h, z), (x, -1.6 + h * 1.35, z)], [.05, .022, .012], 6), 4, STEEL)
def decks_far(M):
    for b0, y0, b1, y1 in (((-13.5, 13.5, -46, 19), -7.2, (-12, 12, -45, 16.5), -2.0), ((-10.5, 10.5, 16, 76), -8.4, (-9, 9, 17, 73), -4.7), ((-8, 8, 72, 134), -10.4, (-6.8, 6.8, 73, 130), -7.6), ((-5.4, 5.4, 130, 188), -12.8, (-4.4, 4.4, 131, 183), -10.9)): frust(M, b0, y0, b1, y1, 0, GREY, .25); greeble(M, (b1[0] + .3, y1 - .05, b1[2] + .3), (1, 0, 0), (0, 0, 1), b1[1] - b1[0] - .6, b1[3] - b1[2] - .6, 900, 2.2, 5., 1.); [windows(M, (sx * (b1[1] + .75), y1 - 1.5, b1[2] + 1.2), (0, 0, sx), (-sx * .37, 1, 0), int((b1[3] - b1[2] - 2) / 1.7), 1, 1.7 * sx, 1, .9, .4, .7) for sx in (-1, 1)]
def turret(M, p, s):
    p = np.asarray(p, float); ph = 1 + rng.random() * .95; put(M, lathe([(1.35 * s, 0), (1.35 * s, .25 * s), (1.15 * s, .42 * s)], 24), 1, DARK, t=p, smooth=False); k = dict(piv=tuple(p), code=ph)
    put(M, lathe([(1.0 * s, .40 * s), (1.05 * s, .62 * s), (.86 * s, 1.02 * s), (.45 * s, 1.18 * s), (.01, 1.2 * s)], 10), 0, LIGHT, t=p, smooth=False, **k); boxes(M, [p + [0, .5 * s, .55 * s]], [.9 * s, .5 * s, 1.1 * s], 0, GREY, piv=tuple(p), code=ph)
    for sx in (-.27, .27): put(M, tube([p + s * np.array(q) for q in ((sx, .78, .8), (sx, .86, 1.9), (sx, .87, 1.92), (sx, 1.0, 3.3))], [.13 * s, .12 * s, .075 * s, .07 * s], 10), 4, STEEL, **k); put(M, tube([p + s * np.array(q) for q in ((sx, .97, 3.0), (sx, 1.0, 3.35))], .10 * s, 10), 1, DARK, **k)
# --- a kit of detailed deck machinery ---
def kit(M):
    P = []; T = 0
    while len(P) < 74 and T < 9000:
        T += 1; x, z = rng.uniform(-11, 11), rng.uniform(-11.5, 15.5); d = np.hypot(x, z); rad = rng.uniform(.55, .95)
        if d - rad < 3.75 or (abs(x) < 1.6 and z < 0) or abs(x) > 10.9 - rad or any(np.hypot(x - a, z - b) < rad + c + .12 for a, b, c in P) or np.hypot(abs(x) - 6.3, z - 12.2) < 2.3: continue
        P.append((x, z, rad)); R = rot(rng.integers(0, 4) * PI / 2 + (rng.normal(0, .02))); p = np.array([x, -1.90, z]); KIT[len(P) % len(KIT)](M, p, R, rad / .8 * min(1, .62 + d * .05))
def bx(M, p, R, L, mat, col, bev=.02): L = np.asarray(L, float); boxes(M, p + L[:, :3] @ R.T, L[:, 3:], mat, col, R=R, bev=bev)
def k_vent(M, p, R, s):
    bx(M, p, R, [(0, 0, 0, 1.3 * s, .42 * s, 1.0 * s)], 0, GREY, .05); bx(M, p, R, [(0, .42 * s, 0, 1.1 * s, .012, .8 * s)], 1, (.05, .05, .055)); B = R @ rot(0, .75); boxes(M, p + np.array([(0, .44 * s, (k - 4) * .088 * s) for k in range(9)]) @ R.T, [1.08 * s, .010, .10 * s], 4, STEEL, R=B, bev=.002); bx(M, p, R, [(sx * .6 * s, 0, 0, .07, .5 * s, 1.02 * s) for sx in (-1, 1)], 1, DARK)
def k_tank(M, p, R, s):
    for k in (-1, 0, 1): c = p + R @ np.array([k * .42 * s, .27 * s, 0]); g = lathe([(.01, -.62), (.10, -.61), (.17, -.55), (.19, -.45), (.19, .45), (.17, .55), (.10, .61), (.01, .62)], 20); put(M, g, 0 if k else 12, LIGHT if k else GOLD, R @ AXZ, c, s); [put(M, torus((0, 0, z), .195, .016, 2, 24, 6), 1, DARK, R, c, s) for z in (-.32, .32)]; put(M, tube([(0, .19, .2), (0, .34, .2), (.0, .38, .1), (0, .38, -.5), (0, .1, -.8), (0, -.2, -.82)], .028, 8), 4, STEEL, R, c, s)
    bx(M, p, R, [(0, 0, z * s, 1.35 * s, .12 * s, .14 * s) for z in (-.34, .34)], 1, DARK)
def k_hatch(M, p, R, s):
    put(M, lathe([(.80, 0), (.80, .10), (.74, .16), (.60, .16), (.58, .11), (.01, .13)], 40), 0, LIGHT, R, p, s, smooth=False); put(M, torus((0, .21, 0), .26, .022, 1, 28, 8), 2, RED, R, p, s); [put(M, tube([(0, .13, 0), (.25 * np.cos(a), .21, .25 * np.sin(a))], .016, 6), 4, STEEL, R, p, s) for a in np.arange(3) * 2.094]; bx(M, p, R, [(.67 * s * np.cos(a), .155 * s, .67 * s * np.sin(a), .055 * s, .035 * s, .055 * s) for a in np.arange(12) * PI / 6], 4, STEEL, .006); bx(M, p, R, [(.66 * s, 0, 0, .34 * s, .22 * s, .30 * s)], 1, DARK)
def k_rad(M, p, R, s):
    bx(M, p, R, [(0, 0, 0, 1.25 * s, .16 * s, 1.1 * s)], 1, DARK, .03); bx(M, p, R, [((k - 8) * .068 * s, .16 * s, 0, .014, .42 * s, .98 * s) for k in range(17)], 10, (.07, .08, .11), .003); bx(M, p, R, [(0, .20 * s, z * s, 1.2 * s, .06 * s, .05 * s) for z in (-.4, 0, .4)] + [(0, .46 * s, z * s, 1.2 * s, .05 * s, .05 * s) for z in (-.4, .4)], 4, STEEL)
def k_crate(M, p, R, s):
    for x, z, w, h, d, c in ((-.33, -.2, .58, .46, .72, GREY), (.34, -.28, .52, .34, .5, LIGHT), (.32, .32, .56, .52, .48, GREY), (-.34, .42, .5, .26, .34, RED)):
        q = p + R @ np.array([x * s, 0, z * s]); bx(M, q, R, [(0, 0, 0, w * s, h * s, d * s)], 2 if c is RED else 0, c, .03); bx(M, q, R, [(a * w * .5 * s, .02, b * d * .5 * s, .06 * s, h * s, .06 * s) for a in (-1, 1) for b in (-1, 1)] + [(0, h * .62 * s, b * d * .5 * s, w * .5 * s, .05 * s, .03 * s) for b in (-1, 1)], 1, DARK, .008); bx(M, q, R, [(0, h * s, 0, w * .55 * s, .025, d * .55 * s)], 1, DARK, .008)
def k_junc(M, p, R, s):
    bx(M, p, R, [(0, 0, 0, .62 * s, .62 * s, .62 * s), (0, .62 * s, 0, .46 * s, .10 * s, .46 * s)], 0, GREY, .05)
    for a in range(4): B = R @ rot(a * PI / 2); [put(M, tube([(x, .42 - .1 * abs(x) * 4, .30), (x, .42, .46), (x, .30, .60), (x, .05, .64), (x, -.05, .64)], .040, 8), 4 if a % 2 else 12, STEEL if a % 2 else GOLD, B, p, s) for x in (-.18, 0, .18)]; bx(M, p, B, [(0, 0, .64 * s, .56 * s, .07 * s, .16 * s)], 1, DARK)
def k_dome(M, p, R, s):
    put(M, lathe([(.62, 0), (.62, .14), (.56, .20)], 32), 1, DARK, R, p, s, smooth=False); a = np.linspace(0, PI / 2, 9); put(M, lathe([(.52 * np.cos(t) + .004, .20 + .46 * np.sin(t)) for t in a], 32), 0, LIGHT, R, p, s); put(M, torus((0, .21, 0), .535, .03, 1, 40, 8), 4, STEEL, R, p, s); put(M, tube([(0, .64, 0), (0, .98, 0)], [.02, .008], 6), 4, STEEL, R, p, s); lamp(p + [0, .99 * s, 0], (1, .3, .1), .5, 1, rng.random() * .9); put(M, sphere((0, 1.0, 0), .022, 8, 6), 8, (1, .3, .1), R, p, s, a=.3)
def k_cable(M, p, R, s):
    for k in range(5): x = (k - 2) * .13; put(M, tube(catmull([(x, .05, -1.0), (x, .08, -.6), (x + .05 * np.sin(k), .10, -.2), (x * 1.5, .09, .3), (x * 1.9, .08, .7), (x * 2.1, .02, 1.0)], 26), .045 if k % 2 else .058, 8), 1 if k % 2 else 4, DARK if k % 2 else STEEL, R, p, s)
    bx(M, p, R, [(0, 0, z * s, (.85 + .5 * max(z, 0)) * s, .17 * s, .10 * s) for z in (-.8, -.2, .45)], 0, GREY); bx(M, p, R, [(0, 0, -1.02 * s, .9 * s, .30 * s, .22 * s), (0, 0, 1.0 * s, 1.35 * s, .24 * s, .22 * s)], 1, DARK, .04)
def k_rcs(M, p, R, s):
    bx(M, p, R, [(0, 0, 0, .55 * s, .5 * s, .55 * s)], 0, LIGHT, .09); 
    for a in range(4): B = R @ rot(a * PI / 2); put(M, lathe([(.05, .26), (.07, .30), (.12, .40), (.16, .50), (.15, .50), (.10, .38), (.01, .30)], 20), 1, DARK, B @ AXZ, p + np.array([0, .28 * s, 0]), s); bx(M, p, B, [(.22 * s, 0, .36 * s, .10 * s, .30 * s, .22 * s)], 12, GOLD, .015)
def k_lamp(M, p, R, s):
    for x, z in ((-.5, -.5), (.5, .5)): q = p + R @ np.array([x * s, 0, z * s]); put(M, lathe([(.13, 0), (.11, .07), (.06, .09), (.05, .42), (.085, .44), (.085, .47)], 16), 1, DARK, R, q); put(M, lathe([(.07, .47), (.07, .56), (.05, .60), (.01, .61)], 16), 6, AMBER, R, q, a=0.); lamp(q + [0, .54, 0], AMBER, .75, 3, .3)
    k_grate(M, p, R, s * .8)
def k_grate(M, p, R, s): bx(M, p, R, [(0, 0, 0, 1.3 * s, .05, 1.3 * s)], 1, (.06, .065, .07)); bx(M, p, R, [((k - 7) * .083 * s, .05, 0, .02, .035, 1.2 * s) for k in range(15)] + [(0, .045, z * s, 1.25 * s, .03, .03) for z in (-.4, 0, .4)], 4, STEEL, .003); bx(M, p, R, [(a * .64 * s, 0, 0, .08 * s, .11, 1.36 * s) for a in (-1, 1)] + [(0, 0, a * .64 * s, 1.2 * s, .11, .08 * s) for a in (-1, 1)], 0, GREY)
KIT = [k_vent, k_tank, k_hatch, k_rad, k_cable, k_crate, k_grate, k_junc, k_dome, k_rcs, k_lamp, k_vent, k_cable, k_hatch]
# --- landing pad ---
PAD = 2.75
def pad(M):
    s = .36; N = 200; g = np.linspace(-s, s, N); X, Z = np.meshgrid(g, g); D, R, T = footprints(X, Z); Y = -.016 * D + .0028 * T * D; f = lambda o, lit: put(M, (np.stack([X, Y, Z], -1).reshape(-1, 3), grid_tris(N, N), np.stack([X, Z], -1).reshape(-1, 2)), 3, DARK, orient=False, a=np.clip(R * .95 + .0 * T, 0, 1).reshape(-1)); f(0, 0)
    q = np.concatenate([np.stack([g, 0 * g - s], 1)[:-1], np.stack([0 * g + s, g], 1)[:-1], np.stack([g[::-1], 0 * g + s], 1)[:-1], np.stack([0 * g - s, g[::-1]], 1)]); a = np.arctan2(q[:, 1], q[:, 0]); d = np.stack([np.cos(a), np.sin(a)], 1); P = [np.insert(q + (d * PAD - q) * k, 1, 0, 1) for k in np.linspace(0, 1, 26)]; P = np.array(P); pp = P.reshape(-1, 3); t = grid_tris(*P.shape[:2]); c = np.cross(pp[t[:, 1]] - pp[t[:, 0]], pp[t[:, 2]] - pp[t[:, 0]]); t = t if c[:, 1].sum() > 0 else t[:, ::-1]; put(M, (pp, t, pp[:, [0, 2]]), 3, DARK, orient=False, a=0.)
    put(M, lathe([(PAD - .4, -.42), (PAD + .10, -.34), (PAD + .16, -.10), (PAD + .10, -.012), (PAD - .002, 0), (PAD - .03, -.06)], 96), 0, LIGHT, smooth=False); put(M, lathe([(1.7, -2.05), (1.6, -1.2), (PAD - .5, -.42)], 40), 1, DARK, smooth=False)
    for k in range(12): a = k * PI / 6 + PI / 12; R = rot(a); boxes(M, [R @ np.array([0, -1.5, 2.0])], [.22, 1.12, .9], 0, GREY, R=R, bev=.05)
    for k in range(24):                                                                                            # rim lamps, one music band each
        a = (k + .5) * PI / 12; e = PAD + .165; p = np.array([e * np.sin(a), -.22, e * np.cos(a)]); t = np.array([np.cos(a), 0, -np.sin(a)]); strip(M, p - t * .24, p + t * .24, .07, CYAN, 3 + k, up=(np.sin(a), 0, np.cos(a)))
    r = PAD - .20; t = np.linspace(0, 2 * PI, 129)
    for w in ((r, .022), (1.05, .012)): c, h = w; p = np.concatenate([np.stack([(c + x) * np.sin(t), 0 * t + .0022, (c + x) * np.cos(t)], 1) for x in (-h, h)]); T = np.array([(k, k + 1, k + 130) for k in range(128)] + [(k, k + 130, k + 129) for k in range(128)]); n = np.cross(p[T[0, 1]] - p[T[0, 0]], p[T[0, 2]] - p[T[0, 0]])[1]; T = T if n > 0 else T[:, ::-1]; M.add(p, T, np.stack([np.tile(t * c, 2), np.repeat([0, 1.], 129)], 1), u1=(*CYAN, 6), col=(1, 1, 1, 0), n=np.broadcast_to([0, 1., 0], p.shape), orient=False)
    boxes(M, [[0, -.36, -(PAD + 4.9)]], [1.5, .30, 9.9], 3, DARK, bev=.04); [strip(M, (x, -.045, -PAD - .1), (x, -.045, -PAD - 9.7), .05, CYAN, 1) for x in (-.68, .68)]; [boxes(M, [[0, -2.05, z]], [.9, 1.7, .35], 1, DARK) for z in (-5, -8, -11)]
# --- command tower ---
def tower(M):
    F = [((-8.5, 8.5, -38, -12.4), -2.1, (-7.4, 7.4, -37, -14.2), 4.6), ((-5.8, 5.8, -36, -15.4), 4.4, (-4.6, 4.6, -34.5, -17.2), 12.2), ((-11, 11, -33, -16.2), 12.0, (-10.2, 10.2, -32, -16.9), 15.6), ((-6.6, 6.6, -31, -18.0), 15.5, (-5.6, 5.6, -30, -19.0), 17.6)]
    for (b0, y0, b1, y1) in F: frust(M, b0, y0, b1, y1, 0, LIGHT if y0 > 11 else GREY, .3)
    def face(b0, y0, b1, y1, rows, dens, wy, on=.65):
        for sx, (O0, O1, P0, P1) in {0: ((b0[0], b0[3]), (b0[1], b0[3]), (b1[0], b1[3]), (b1[1], b1[3]))}.items(): O = np.array([O0[0], y0, O0[1]]); V = np.array([0, y1 - y0, P0[1] - O0[1]]); lv = np.linalg.norm(V); lu = O1[0] - O0[0]; m = (P0[0] - O0[0]); greeble(M, O + [m + .2, 0, 0], (1, 0, 0), V, lu - 2 * m - .4, lv, int(dens * 1.5), .5, .95, .14, keep=lambda c, h, r: (np.abs(c[:, 0]) - r > .2) & np.all([np.abs((c - O) @ unit(V) - w) - r > .13 for w in wy] + [r < 9], 0)); [windows(M, O + unit(V) * w + [m + .8, 0, 0], (1, 0, 0), V, int((lu - 2 * m - 1.6) / .72) + 1, 1, .72, 1, .40, .24, on) for w in wy]
        for sx in (-1, 1): O = np.array([sx * b0[1], y0, b0[2]]); V = np.array([sx * (b1[1] - b0[1]), y1 - y0, 0]); lv = np.linalg.norm(V); lu = b0[3] - b0[2]; greeble(M, O + [0, 0, 1.6], (0, 0, 1), V, lu - 3.4, lv, int(dens * 1.5), .5, 1.0, .14, keep=lambda c, h, r: np.all([np.abs((c - O) @ unit(V) - w) - r > .13 for w in wy] + [r < 9], 0)); [windows(M, O + unit(V) * w + [0, 0, 2], (0, 0, sx), V, int((lu - 4) / .8), 1, .8 * sx, 1, .42, .24, on) for w in wy]
    face(*F[0], 3, 420, (1.6, 3.0, 4.6, 5.8)); face(*F[1], 5, 330, (1.2, 2.5, 3.8, 5.1, 6.4, 7.4)); face(*F[2], 0, 160, (.75, 2.9)); face(*F[3], 0, 70, (.7,))
    b0, y0, b1, y1 = F[2]; V = unit([0, y1 - y0, b1[3] - b0[3]]); N = unit(np.cross([1, 0, 0], V)); lo, hi = np.array([0, y0, b0[3]]) + V * 1.25, np.array([0, y0, b0[3]]) + V * 2.55                         # the bridge: a wide band of lit glass
    for k in range(15): x = (k - 7) * 1.32; boxes(M, [lo + [x - .66, 0, 0] + N * .0], [.10, .16, 1.42], 1, DARK, R=np.stack([[1, 0, 0], N, V], 1) * np.array([1, 1, 1]), bev=.02); w = .57; p = np.array([lo + [x - w, 0, 0], lo + [x + w, 0, 0], hi + [x + w, 0, 0], hi + [x - w, 0, 0]]) + N * .03; M.add(p, [[0, 1, 2], [0, 2, 3]] if np.cross(p[1] - p[0], p[2] - p[0]) @ N > 0 else [[0, 2, 1], [0, 3, 2]], [(k, 0), (k + 1, 0), (k + 1, 1), (k, 1)], u1=(1, .80, .52, 9), col=(1, 1, 1, rng.random()), n=np.broadcast_to(N, (4, 3)), orient=False)
    boxes(M, [lo - V * .28 + N * .0, hi + V * .02], [19.9, .34, .26], 1, DARK, R=np.stack([[1, 0, 0], N, V], 1), bev=.05); lamp((0, 14.0, -15.6), (1, .72, .40), 9, 0)
    for sx in (-1, 1):
        chunk(M, [(sx * 10, -30), (sx * 15.5, -31.5), (sx * 15.5, -28.5), (sx * 10, -22)], 13.2, 13.9, 0, GREY); put(M, sphere((sx * 15.6, 13.6, -30), .18, 10, 6), 8, (1, .1, .05) if sx < 0 else (.1, 1, .35), a=.5); lamp((sx * 15.8, 13.6, -30), (1, .1, .05) if sx < 0 else (.1, 1, .35), 1.3, 1, .5)
        for q in (0, 1): p = np.array([sx * (3.6 - q * 1.7), 17.6, -21 - 4.5 * q]); ds = 1.25 - .3 * q; ph = 2 + rng.random() * .9; put(M, tube([p, p + [0, 1.1, 0]], .16, 8), 1, DARK); R = rot(rng.uniform(0, 6), -.9); put(M, lathe([(.02, 0), (ds * .5, .07 * ds), (ds * .85, .27 * ds), (ds, .42 * ds), (ds * .97, .44 * ds), (ds * .5, .12 * ds), (.02, .05)], 28), 0, LIGHT, R, p + [0, 1.35, 0], piv=tuple(p), code=ph); put(M, tube([(0, 0, 0), (0, ds * .75, 0)], .03, 6), 4, STEEL, R, p + [0, 1.35, 0], piv=tuple(p), code=ph)
    for x, h in ((0, 9), (.9, 6), (-.8, 5), (5, 4)): put(M, tube([(x, 17.4, -25), (x, 17.4 + h * .6, -25), (x, 17.4 + h, -25)], [.12, .06, .02], 7), 4, STEEL); put(M, sphere((x, 17.5 + h, -25), .10, 8, 6), 8, (1, .12, .05), a=.2 + x / 20); lamp((x, 17.5 + h, -25), (1, .15, .08), 1.4, 1, .2 + x / 20 if x > 0 else .2)
    boxes(M, [[0, -2.0, -12.9]], [2.0, 2.5, 1.0], 1, DARK, bev=.12); p = np.array([(-.62, -.35, -12.38), (.62, -.35, -12.38), (.62, .3, -12.38), (-.62, .3, -12.38)]); M.add(p, [[0, 1, 2], [0, 2, 3]] if True else 0, [(0, 0), (1, 0), (1, 1), (0, 1)], u1=(1, .8, .5, 9), col=(1, 1, 1, .4), n=np.broadcast_to([0, 0, 1.], (4, 3)), orient=False)
# --- engine nacelles on swept pylons ---
NX, NY = 43., -8.
def nacelle(M, sx):
    C = np.array([sx * NX, NY, 0]); R = AXZ; prof = [(3.4, -66), (4.3, -63), (4.9, -56), (5.4, -44), (5.6, -20), (5.6, 4), (5.2, 16), (4.7, 21), (4.35, 22.4), (3.9, 22.0), (3.7, 20.5), (3.6, 17.5)]
    seg = np.array([(np.interp(z, [q[1] for q in prof[:9]], [q[0] for q in prof[:9]]), z) for z in np.arange(-56, 16.1, 6)]); put(M, loft([np.stack([r * np.cos(a), 0 * a + y, r * np.sin(a)], 1) for r, y in prof[:2] + [tuple(q) for q in seg] + prof[7:] for a in [np.linspace(0, 2 * PI, 36, endpoint=False)]], False), 0, GREY, R, C, smooth=False, orient=True)
    for z in np.arange(-56, 14, 6.):                                                                          # armour staves
        for k in range(18):
            if rng.random() < .22: continue
            a = (k + .5) * PI / 9; r = np.interp(z + 3, seg[:, 1], seg[:, 0]) * .985; B = np.stack([[-np.sin(a), np.cos(a), 0], [np.cos(a), np.sin(a), 0], [0, 0, 1.]], 1); m, c = pick(1, ((.6, 0, GREY), (.2, 0, LIGHT), (.14, 1, DARK), (.06, 2, RED))); boxes(M, [C + [r * np.cos(a), r * np.sin(a), z + 3]], [1.72 * r / 5.6, rng.choice([.12, .22, .34]), 5.8], m, c, R=B, bev=.05); O = C + np.array([r * np.cos(a), r * np.sin(a), z + .3]) + B[:, 1] * .3 - B[:, 0] * .7; greeble(M, O, B[:, 0], (0, 0, 1), 1.4, 5.2, 7, .5, .9, .16)
    put(M, lathe([(.01, 17.6), (3.6, 17.5)], 48), 7, CYAN, R, C, a=1.); put(M, lathe([(.01, 21.2), (.5, 20.9), (.95, 20.0), (1.1, 18), (1.1, 17.4)], 24), 1, DARK, R, C)                                   # glowing intake with a slow fan
    for k in range(11): a = k * 2 * PI / 11; put(M, loft([[(1.0 * np.cos(a + u), 1.0 * np.sin(a + u), 18.6 + v) for u, v in ((-.12, 0), (.12, .5), (.12, .58), (-.12, .08))], [(3.62 * np.cos(a + u + .12), 3.62 * np.sin(a + u + .12), 18.3 + v) for u, v in ((-.10, 0), (.10, 1.0), (.10, 1.08), (-.10, .08))]]), 1, DARK, np.eye(3), C, piv=tuple(C), code=3 + (.0 if sx < 0 else .5), smooth=False)
    put(M, lathe([(.01, -63.2), (3.3, -63.4), (3.42, -65.9)], 48), 7, CYAN, R, C, a=2.); lamp(C + [0, 0, -67], (.30, .72, 1.), 30, 2); lamp(C + [0, 0, 22], (.25, .68, 1.), 13, 2)
    for y, s in ((-9.2, 1.), (-7.2, 1.)): pass
    z0, z1 = -44, 2; pl = np.array([(sx * 25, -10, z0 + 8, z1 + 14), (sx * (NX - 4.6), -8.6, z0, z1 - 8)]); th = .85; put(M, loft([[(x, y - t, za), (x, y + t, za + 1.2), (x, y + t, zb - 2.2), (x, y - t * .2, zb), (x, y - t, zb - 1.5)] for (x, y, za, zb) in [pl[0] * (1 - q) + pl[1] * q for q in np.linspace(0, 1, 5)] for t in [th]]), 0, GREY, smooth=False)
    e0, e1 = pl[0], pl[1]; U = np.array([e1[0] - e0[0], e1[1] - e0[1], 0]); Lu = np.linalg.norm(U); U = U / Lu
    for k in range(4):
        for j in range(6):
            if rng.random() < .15: continue
            q = (k + .5) / 4; c = pl[0] * (1 - q) + pl[1] * q; L = (c[3] - c[2] - 5) / 6; m, col = pick(1, ((.55, 0, GREY), (.2, 0, LIGHT), (.12, 10, (.05, .06, .09)), (.12, 2, RED))); V = np.cross([0, 0, 1.], U); V = V if V[1] > 0 else -V; boxes(M, [[c[0], c[1] + th - .05, c[2] + 2.2 + (j + .5) * L]], [Lu / 4 - .2, rng.choice([.15, .25, .35]), L - .2], m, col, R=np.stack([U, V, [0, 0, 1.]], 1), bev=.05)
    strip(M, (e0[0], e0[1] + .3, e0[3] - .2), (e1[0], e1[1] + .3, e1[3] - .2), .16, AMBER if sx < 0 else AMBER, 1, up=(0, .3, 1)); strip(M, C + [-sx * 1.2, 5.95, -52], C + [-sx * 1.2, 5.95, 12], .16, CYAN, 1); boxes(M, [C + [-sx * 1.2, 5.45, -20]], [.5, .47, 65], 1, DARK)
def stern(M):
    for x, y, r in ((0, -14, 4.6), (-10.5, -14.2, 3.4), (10.5, -14.2, 3.4)): put(M, lathe([(r * .8, 0), (r, -3), (r * 1.08, -7), (r * .98, -7.2), (r * .86, -3)], 40), 1, DARK, AXZ, (x, y, -98)); put(M, lathe([(.01, -3.2), (r * .87, -3.4)], 40), 7, CYAN, AXZ, (x, y, -98), a=2.); lamp((x, y, -106), (.3, .72, 1), 26 * r / 4.6, 2)
def drones(M):
    for k, (x, y, z) in enumerate(((-9.4, .6, 3.6), (8.8, .9, 2.6), (-7.8, .3, -4), (6.8, 1.4, -6.5), (11.5, 2.4, -1.5), (-11.5, 2.6, -1))):
        p = np.array([x, y, z]); kw = dict(piv=tuple(p), code=4 + (k * .618) % .98); s = .30; put(M, sphere(p, (s, s * .86, s), 24, 14), 0, LIGHT, **kw); put(M, torus(p, s * 1.18, s * .13, 1, 32, 8), 1, DARK, **kw); put(M, sphere(p + [0, .02, s * .80], (.12, .12, .07), 16, 8), 6, CYAN, a=6., **kw); lamp(p, CYAN, .9, 4, (k * .618) % .98)
        for a in (0, 2.1, 4.2): d = np.array([np.sin(a), 0, np.cos(a)]); put(M, tube([p + d * s * .7 - [0, .1, 0], p + d * s * 1.2 - [0, .3, 0], p + d * s * 1.0 - [0, .5, 0]], [.03, .025, .012], 6), 4, STEEL, **kw)
def ship():
    M = Mesh(); mainhull(M); decks(M); tower(M); [nacelle(M, s) for s in (-1, 1)]; stern(M); a = M.arrays(); P = Mesh(); pad(P); drones(P); b = P.arrays()
    f = lambda p: .55 + .055 * np.linalg.norm(p, axis=1); a = subdivide(a, f); save("ship", **a); save("pad", **subdivide(b, lambda p: .22 + .05 * np.linalg.norm(p, axis=1))); np.save("../build/mesh/lights.npy", np.array(LIGHTS)); print("lamps", len(LIGHTS), "bounds", a["p"].min(0).round(), a["p"].max(0).round())
if __name__ == "__main__": ship()
