"""Three giants, built at true scale in local space (nose/mantle tip toward +z). uv1 = part, t along part, index, side."""
from creatures import body, sheet, Mesh, np, tube, sphere, loft, grid_tris, catmull, sstep, fbm, basis
# --- megalodon, 20 m ---------------------------------------------------------------------------------------------------
L = 20.; M = Mesh(); I = np.interp
prof = lambda q: (L * I(q, [0, .03, .1, .2, .35, .55, .75, .9, 1], [.004, .026, .052, .070, .078, .062, .032, .014, .010]), L * I(q, [0, .03, .1, .2, .35, .55, .75, .9, 1], [.004, .022, .046, .070, .088, .066, .034, .015, .011]),
                 L * I(q, [0, .03, .1, .2, .35, .55, .75, .9, 1], [.003, .012, .038, .062, .078, .060, .030, .014, .010]))
p, t, uv = body(L, prof, 60, 28, 2.1); M.add(p, t, uv, u1=np.stack([0 * uv[:, 0], uv[:, 0], 0 * uv[:, 0], 0 * uv[:, 0]], 1), col=(0, 0, 0, 0))
def fin(root, tip, k=0, n=14, m=8):
    P, T, U = sheet(np.array(root) * L, np.array(tip) * L, n, m); P = P.reshape(n, m, 3); th = np.zeros_like(P); u = np.linspace(0, 1, n)[:, None]; w = np.linspace(0, 1, m)[None]
    nn = np.cross(P[-1, 0] - P[0, 0], P[n // 2, -1] - P[n // 2, 0]); nn /= np.linalg.norm(nn); th = (.009 * L * np.sin(np.pi * np.clip(u, .02, .98)) ** .6 * (1 - w) ** .7)[..., None] * nn
    q = np.concatenate([(P + th).reshape(-1, 3), (P - th).reshape(-1, 3)]); T2 = np.concatenate([T, T[:, ::-1] + n * m]); z = .5 - q[:, 2] / L; M.add(q, T2, np.vstack([U, U]), u1=np.stack([0 * z, z, 0 * z + k, 0 * z], 1), col=(.5, 0, 0, 0), orient=False)
fin([(0, .085, .16), (0, .086, .10), (0, .070, .02)], [(0, .195, .035), (0, .200, .022), (0, .185, .008)])
fin([(0, .036, -.24), (0, .032, -.26), (0, .028, -.28)], [(0, .058, -.275), (0, .058, -.282), (0, .054, -.292)])
fin([(0, .010, -.47), (0, .008, -.49), (0, 0, -.505)], [(0, .175, -.605), (0, .182, -.615), (0, .176, -.622)]); fin([(0, .004, -.485), (0, -.004, -.495), (0, -.008, -.50)], [(0, -.115, -.575), (0, -.120, -.583), (0, -.114, -.588)])
for s in (1, -1):
    fin([(.064 * s, -.030, .20), (.066 * s, -.036, .14), (.058 * s, -.036, .09)], [(.215 * s, -.085, .035), (.220 * s, -.088, .020), (.210 * s, -.086, .008)], 1); fin([(.028 * s, -.036, -.16), (.024 * s, -.034, -.19), (.02 * s, -.03, -.21)], [(.068 * s, -.062, -.205), (.068 * s, -.063, -.212), (.062 * s, -.06, -.222)], 1)
    p, t, uv = sphere((.044 * s * L, .012 * L, .40 * L), .0055 * L, 10, 8); M.add(p, t, uv, u1=(0, .1, 0, 0), col=(1, 0, 0, 0))
M.save("shark")
# --- leviathan serpent, 78 m; z is arc length behind the snout (shader bends it along its path) -------------------------------
L = 78.; S = Mesh(); N = 230; m = 20; a = np.linspace(0, 2 * np.pi, m, endpoint=False); s = np.concatenate([np.linspace(0, .10, 46) , np.linspace(.10, 1, N - 45)[1:]])
W = I(s, [0, .006, .02, .038, .052, .065, .09, .35, .7, .92, 1], [.10, .50, .86, 1.30, 1.22, .92, 1.05, 1.55, 1.15, .42, .03]); H = I(s, [0, .006, .02, .038, .052, .065, .09, .35, .7, .92, 1], [.10, .36, .60, 1.10, 1.05, .92, 1.15, 1.85, 1.40, .55, .04])
def belly(k): return np.where(np.cos(a) < 0, .82, 1.)
R = [np.stack([w * np.sin(a), h * np.cos(a) * belly(k), 0 * a - L * q], 1) for k, (w, h, q) in enumerate(zip(W, H, s))]
p, t, uv = loft(R); q = -p[:, 2] / L; S.add(p, t, np.stack([q, 1 - np.abs(uv[:, 0] * 2 - 1)], 1), u1=np.stack([0 * q + 1, q, 0 * q, 0 * q], 1), col=(0, 0, 0, 0))
jw = np.linspace(0, 1, 16); R = [np.stack([w * np.sin(a), -.30 - .75 * j ** 1.2 * 0 + h * np.cos(a) - .55 * (1 - j) - .25, 0 * a - .15 - 3.0 * j], 1) for j, w, h in zip(jw, I(jw, [0, .15, 1], [.08, .42, 1.02]), I(jw, [0, .15, 1], [.05, .17, .55]))]
p, t, uv = loft(R); S.add(p, t, uv, u1=np.stack([0 * p[:, 0] + 1, -p[:, 2] / L, 0 * p[:, 0], 0 * p[:, 0]], 1), col=(0, 0, 0, 0))
for k in range(15):                                                                                        # teeth, uneven
    for sx in (1, -1):
        z = .35 + k * .17; x = sx * I(z / 3.1, [0, .15, 1], [.10, .42, .98]) * .93; h = .30 + .22 * abs(np.sin(k * 1.9)); p, t, uv = tube([(x, -.28, -z), (x * 1.02, -.28 - h * .6, -z + .04), (x * .97, -.28 - h, -z + .12)], [.055, .035, .004], 5); S.add(p, t, uv, u1=np.stack([0 * p[:, 0] + 1, -p[:, 2] / L, 0 * p[:, 0], 0 * p[:, 0]], 1), col=(.8, 0, 0, 0))
n = 420; q = np.linspace(.045, .985, n); top = I(q, s, H); spine = np.abs((q * 95) % 1 - .5) * 2; h = (1.5 * np.sin(np.pi * np.clip((q - .045) / .94, 0, 1)) ** .5) * (.55 + .45 * spine); w = np.linspace(0, 1, 4)    # sail fin with spines
P = np.stack([np.zeros((n, 4)), top[:, None] * .97 + h[:, None] * w, -L * q[:, None] - .9 * w * h[:, None]], -1).reshape(-1, 3); S.add(P, grid_tris(n, 4), np.stack([np.repeat(q, 4), np.tile(w, n)], 1), u1=np.stack([0 * P[:, 0] + 1, -P[:, 2] / L, 0 * P[:, 0], np.tile(w, n)], 1), col=(.5, 0, 0, 0), orient=False)
for sx in (1, -1):
    p, t, uv = sphere((.80 * sx, .55, -2.35), .17, 10, 8); S.add(p, t, uv, u1=(1, 2.35 / L, 0, 0), col=(1, 0, 0, 0))
    for k in range(4): P = catmull([(sx * .9, .5 - .3 * k, -3.4), (sx * (1.7 + .1 * k), .8 - .5 * k, -4.6), (sx * (2.0 + .1 * k), .8 - .75 * k, -6.2)], 10); p, t, uv = tube(P, np.linspace(.10, .01, 10), 6); S.add(p, t, uv, u1=np.stack([0 * p[:, 0] + 1, -p[:, 2] / L, 0 * p[:, 0], 0 * p[:, 0]], 1), col=(.5, 0, 0, 0))
S.save("serpent")
# --- giant squid / kraken: mantle tip +z, arms trail -z. uv1 = 2, t along arm, arm index, long tentacle flag ----------------------
K = Mesh(); a = np.linspace(0, 2 * np.pi, 30, endpoint=False); q = np.linspace(0, 1, 34); r = I(q, [0, .05, .2, .5, .8, .93, 1], [.02, .42, 1.15, 1.85, 1.95, 1.72, 1.45])
p, t, uv = loft([np.stack([w * np.cos(a), w * .92 * np.sin(a), 0 * a + 13 * (1 - k)], 1) for k, w in zip(q, r)]); K.add(p, t, uv, u1=(2, 0, -1, 0), col=(0, 0, 0, 0))
q = np.linspace(0, 1, 16); r = I(q, [0, .15, .5, .85, 1], [1.05, 1.10, 1.45, 1.40, 1.05]); p, t, uv = loft([np.stack([w * np.cos(a), w * .9 * np.sin(a), 0 * a - 3.0 * k + .2], 1) for k, w in zip(q, r)]); K.add(p, t, uv, u1=(2, 0, -1, 0), col=(0, 0, 0, 0))
for sx in (1, -1):
    P, T, U = sheet([(sx * .10, 0, 13), (sx * .9, 0, 10.8), (sx * 1.5, 0, 7.6)], [(sx * .9, 0, 13.3), (sx * 4.6, 0, 10.2), (sx * 1.9, 0, 6.9)], 18, 9); K.add(P, T, U, u1=np.stack([0 * U[:, 0] + 2, U[:, 0], 0 * U[:, 0] - 2, 0 * U[:, 0] + sx], 1), col=(.5, 0, 0, 0), orient=False)
    p, t, uv = sphere((1.30 * sx, .25, -1.6), .52, 18, 12); K.add(p, t, uv, u1=(2, 0, -1, 0), col=(1, 0, 0, 0))
for k in range(10):
    long = k in (3, 8); g = 2 * np.pi * k / 10 + .15; n = 70 if long else 54; s = np.linspace(0, 1, n); LL = 30. if long else 15. + 2.5 * np.sin(k * 2.1); d = np.array([np.cos(g), np.sin(g) * .9, 0]); spread = (.75 + 1.9 * s**1.3) if not long else (.5 + 1.2 * s)
    P = d * spread[:, None] + np.outer(-2.6 - LL * s, [0, 0, 1.]); rad = I(s, [0, .5, 1], [.44, .24, .02]) if not long else I(s, [0, .1, .8, .87, .94, 1], [.26, .15, .11, .42, .36, .03])
    p, t, uv = tube(P, rad, 9); T = np.clip((-p[:, 2] - 2.6) / LL, 0, 1); K.add(p, t, uv, u1=np.stack([0 * T + 2, T, 0 * T + k, 0 * T + float(long)], 1), col=(0, 0, 0, 0))
K.save("kraken")
