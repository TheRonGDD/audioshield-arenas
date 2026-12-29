"""Riveted plate texture for the Nautilus (tiles 4 x 2 m): normal xy, cavity, plate tint."""
import numpy as np, os
from scipy.ndimage import gaussian_filter
from PIL import Image
from abysslib import ROOT, fbm
W, H = 2048, 1024; ppm = W / 4.; h = np.zeros((H, W)); tint = np.zeros((H, W)); rng = np.random.default_rng(4); Y, X = np.mgrid[0:H, 0:W] / ppm
for r in range(2):
    off = r * .67
    for c in range(3):
        x0 = c * 4 / 3 + off; u = (X - x0) % 4; v = Y - r * 1.0; ins = (u < 4 / 3) & (v >= 0) & (v < 1.0); e = np.minimum(np.minimum(u, 4 / 3 - u), np.minimum(v, 1 - v))
        h = np.where(ins, .010 * np.clip(e / .012, 0, 1) + .004 * np.sin(np.pi * np.clip(u / 1.3333, 0, 1)) * np.sin(np.pi * np.clip(v, 0, 1)) + rng.uniform(0, .004), h); tint = np.where(ins, rng.random(), tint)
        for k in range(16):
            for q in (.055, 1 - .055): d = np.hypot((u - (k + .5) / 12), v - q); h = np.where(ins & (d < .017), h + .009 * np.sqrt(np.clip(1 - (d / .017) ** 2, 0, 1)), h)
            for q in (.055, 4 / 3 - .055): d = np.hypot(u - q, v - (k + .5) / 9); h = np.where(ins & (d < .017), h + .009 * np.sqrt(np.clip(1 - (d / .017) ** 2, 0, 1)), h)
h = gaussian_filter(h, 1.1, mode="wrap"); h += .0009 * gaussian_filter(rng.normal(0, 1, (H, W)), 9, mode="wrap") * 30; gy, gx = np.gradient(h, 1 / ppm); n = np.stack([-gx, -gy], -1) * .9; n /= np.sqrt(1 + (n**2).sum(-1, keepdims=True))
cav = np.clip(1 + (h - gaussian_filter(h, 7, mode="wrap")) * 130, 0, 1)
Image.fromarray((np.clip(np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, cav, tint], -1), 0, 1) * 255).astype(np.uint8)[::-1]).save(os.path.join(ROOT, "build", "tex", "plates.png")); print("plates ok")
