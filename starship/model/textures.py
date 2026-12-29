"""Tileable hull textures. panel: rg = normal, b = cavity, a = tone of each plate. wear: r smears, g scratches, b fine grain, a blotches. tread: non-slip deck."""
import numpy as np
from scipy.ndimage import gaussian_filter as gf
from PIL import Image, ImageDraw
rng = np.random.default_rng(7); N = 2048; T = "../build/tex/"
def nrm(h, k): x = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k; y = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; s = 1 / np.sqrt(1 + x * x + y * y); return x * s * .5 + .5, y * s * .5 + .5
def out(n, *c): Image.fromarray((np.clip(np.dstack(c), 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(T + n)
def panel():
    H = np.zeros((N, N), "f4"); tone = np.zeros((N, N), "f4"); cav = np.ones((N, N), "f4"); R = []
    def cut(x, y, w, h, d):
        if d > 0 and max(w, h) > 150 and (rng.random() < .93 or max(w, h) > 700):
            q = rng.uniform(.28, .72)
            if w > h * rng.uniform(.75, 1.3): k = int(w * q) // 16 * 16; k = max(k, 48); cut(x, y, k, h, d - 1); cut(x + k, y, w - k, h, d - 1)
            else: k = int(h * q) // 16 * 16; k = max(k, 48); cut(x, y, w, k, d - 1); cut(x, y + k, w, h - k, d - 1)
        else: R.append((x, y, w, h))
    cut(0, 0, N, N, 8)
    for x, y, w, h in R:
        t = rng.uniform(0, 1); lv = rng.choice([0, 0, 0, .5, 1.]); g = 3; H[y:y + h, x:x + w] = lv; tone[y:y + h, x:x + w] = t
        for a, b, c, d in ((x, y, w, g), (x, y + h - g, w, g), (x, y, g, h), (x + w - g, y, g, h)): H[b:b + d, a:a + c] = -3; cav[b:b + d, a:a + c] = .12
        k = rng.random()
        if min(w, h) > 90 and k < .75:                                                                          # rivets just inside the edge
            for u in range(x + 14, x + w - 10, 30):
                for v in (y + 13, y + h - 14): H[v - 2:v + 3, u - 2:u + 3] += .9; cav[v - 4:v + 5, u - 4:u + 5] = np.minimum(cav[v - 4:v + 5, u - 4:u + 5], .72)
            for v in range(y + 14, y + h - 10, 30):
                for u in (x + 13, x + w - 14): H[v - 2:v + 3, u - 2:u + 3] += .9; cav[v - 4:v + 5, u - 4:u + 5] = np.minimum(cav[v - 4:v + 5, u - 4:u + 5], .72)
        if min(w, h) > 130 and k > .35:                                                                         # inset hatch, vent or raised cover
            a, b = int(w * rng.uniform(.25, .5)), int(h * rng.uniform(.2, .45)); u, v = x + int((w - a) * rng.uniform(.2, .8)), y + int((h - b) * rng.uniform(.2, .8)); z = rng.random()
            if z < .4:
                for q in range(v, v + b, 12): H[q:q + 6, u:u + a] = -2.4; cav[q:q + 6, u:u + a] = .22
            else: H[v:v + b, u:u + a] += 1.2 if z < .7 else -1.0; tone[v:v + b, u:u + a] = np.clip(t + rng.uniform(-.35, .35), 0, 1); cav[v:v + 3, u:u + a] = cav[v + b - 3:v + b, u:u + a] = .3; cav[v:v + b, u:u + 3] = cav[v:v + b, u + a - 3:u + a] = .3
    h = gf(H, 1.1, mode="wrap"); nx, ny = nrm(h, .55); out("panel.png", nx, ny, np.minimum(gf(cav, .8, mode="wrap"), .55 + .45 * gf(cav, 7, mode="wrap") ** 1.5), tone); print("panel plates", len(R))
def wear():
    f = lambda s, k=(1, 1): (lambda a: (a - a.mean()) / a.std())(gf(rng.normal(0, 1, (1024, 1024)), (s * k[0], s * k[1]), mode="wrap")); sm = f(3, (14, .6)) * .5 + f(10, (6, 1)) * .6 + f(30) * .6; im = Image.new("L", (3072, 3072)); d = ImageDraw.Draw(im)
    for _ in range(900): x, y = rng.uniform(1024, 2048, 2); a = rng.uniform(0, 6.28); l = rng.exponential(60) + 8; c = int(rng.uniform(60, 255)); [d.line([(x + ox, y + oy), (x + ox + l * np.cos(a), y + oy + l * np.sin(a))], fill=c, width=1) for ox in (-1024, 0, 1024) for oy in (-1024, 0, 1024)]
    sc = np.asarray(im)[1024:2048, 1024:2048] / 255.; out("wear.png", .5 + .2 * sm, sc, .5 + .18 * f(.9), .5 + .2 * (f(40) + .6 * f(12) + .3 * f(4))); print("wear")
def tread():
    y, x = np.mgrid[0:512, 0:512] / 512.; u, v = x * 8, y * 8; i, j = np.floor(u), np.floor(v); a, b = u - i - .5, v - j - .5; o = (i + j) % 2; p = np.where(o > 0, a + b, a - b) / 1.414; q = np.where(o > 0, a - b, a + b) / 1.414; h = np.clip((1 - np.hypot(p / .44, q / .115)) * 2.2, 0, 1); nx, ny = nrm(gf(h, 1., mode="wrap"), 2.4); out("tread.png", nx, ny, .6 + .4 * h, h); print("tread")
panel(); wear(); tread()
