"""Tileable detail textures: sugar grain, biscuit crumb, cotton-candy fibres, water ripples. rg = normal, b = height, a = extra."""
import numpy as np
from scipy.ndimage import gaussian_filter as gf, zoom
from PIL import Image
rng = np.random.default_rng(3)
def nrm(h, k): return np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k], -1)
def out(name, h, k, a=None):
    h = (h - h.min()) / np.ptp(h); n = nrm(h, k); n = n / np.sqrt(1 + (n**2).sum(-1, keepdims=True)); a = np.ones_like(h) if a is None else (a - a.min()) / np.ptp(a); im = np.dstack([n * .5 + .5, h, a]); Image.fromarray((np.clip(im, 0, 1)[::-1] * 255).astype(np.uint8)).save("../build/tex/%s.png" % name)
W = lambda n, s: gf(rng.normal(0, 1, (n, n)), s, mode="wrap") * s
N = 1024
pts = np.zeros((N, N)); pts[rng.integers(0, N, 26000), rng.integers(0, N, 26000)] = rng.uniform(.4, 1, 26000); from scipy.ndimage import maximum_filter; g = gf(maximum_filter(pts, 5, mode="wrap"), .9, mode="wrap"); out("grain", g + .10 * W(N, 6), 1.6, rng.random((N, N)))      # sugar crystals
cr = W(N, 2) * .5 + W(N, 6) + 1.4 * W(N, 18); pit = np.zeros((N, N)); pit[rng.integers(0, N, 700), rng.integers(0, N, 700)] = 1; pit = np.clip(gf(maximum_filter(pit, 9, mode="wrap"), 3, mode="wrap") * 1.6, 0, 1); out("crumb", cr * .35 - pit * 1.3, 5., W(N, 40) + .5 * W(N, 12))                          # biscuit
f = np.zeros((N, N)); 
for k in range(5200):                                                                                           # spun sugar: thousands of fine curved strands
    n = 150; th = rng.uniform(0, 2 * np.pi) + np.cumsum(rng.normal(0, .045, n)) + np.linspace(0, rng.normal(0, 1.4), n); x = (rng.uniform(0, N) + np.cumsum(np.cos(th)) * 1.3) % N; y = (rng.uniform(0, N) + np.cumsum(np.sin(th)) * 1.3) % N; f[y.astype(int), x.astype(int)] = np.maximum(f[y.astype(int), x.astype(int)], rng.uniform(.3, 1) * np.sin(np.linspace(0, np.pi, n)) ** .4)
f = gf(f, .8, mode="wrap"); clump = W(N, 34) + .6 * W(N, 14); clump = (clump - clump.min()) / np.ptp(clump); f = np.clip(f / np.percentile(f, 99), 0, 1); hh = np.argsort(np.argsort((f * .62 + clump * .75 + .1 * W(N, 3)).reshape(-1))).reshape(N, N) / N ** 2; out("fibre", hh, 1.2, clump)        # height is equalised so 'covers h' is exact
fx = np.fft.fftfreq(N)[None] * N; fy = np.fft.fftfreq(N)[:, None] * N; k = np.hypot(fx, fy); S = np.where((k > 1.5) & (k < 90), k ** -2.1, 0); h = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(0, 1, (N, N))) * S)); out("ripple", h, 9.)
print("textures ok")
