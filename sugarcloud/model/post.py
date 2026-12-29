"""Turns the raw ray-traced panorama into the game images: haze by distance, rainbow, colour grading (same curve as the shaders)."""
import sys, numpy as np, OpenEXR
from PIL import Image
from candylib import SUN, sstep
def rd(f):
    c = OpenEXR.File(f).channels(); k = list(c); z = next((q for q in k if q.endswith("Depth.Z") or q.endswith(".Z")), None); g = next(q for q in k if "Combined" in q); a = c[g].pixels
    if a.ndim == 2: b = g.rsplit(".", 1)[0]; a = np.dstack([c[b + "." + q].pixels for q in "RGB"])
    return a[..., :3].astype("f4"), c[z].pixels.astype("f4")
def dirs(H, W): u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); a = (u - .5) * 2 * np.pi; e = (.5 - v) * np.pi; return np.stack([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)], -1).astype("f4")
def tone(c): c = np.maximum(c, 0) * .56; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); return np.clip(c, 0, 1) ** .454545
def grade(a, z):
    H, W = z.shape; d = dirs(H, W); hz = np.array([1.14, .78, .60], "f4") + np.array([1., .60, .30], "f4") * (.38 * np.clip(d @ SUN, 0, 1)[..., None] ** 5); far = z > 5000; T = np.exp(-np.minimum(z, 5000) * (.00075))[..., None]; T = np.where(far[..., None], 1, T); a = a * T + hz * .92 * (1 - T)
    anti = -SUN * [1, 1, 1]; ang = np.degrees(np.arccos(np.clip(d @ anti, -1, 1))); q = (ang - 54) / 5.5; ins = (q > 0) & (q < 1); hue = np.stack([np.exp(-((q - c) / .20) ** 2) for c in (.86, .52, .20)], -1); fade = np.exp(-((q - .5) / .42) ** 4)[..., None] * sstep(-.02, .10, d[..., 1:2]) * np.where(z < 420, .15, 1)[..., None]; a = a + hue * fade * np.array([.40, .34, .52]) * .80; a = a + (.05 * sstep(1, -6, q) * (q < 0))[..., None] * sstep(-.02, .10, d[..., 1:2]) * np.where(z < 420, .1, 1)[..., None]
    return a.astype("f4")
if __name__ == "__main__":
    kind, src, dst = sys.argv[1:4]; a, z = rd(src); g = grade(a, z)
    if kind == "env": Image.fromarray((np.sqrt(np.clip(g / 4, 0, 1)) * 255).astype(np.uint8)).save(dst)
    else: t = tone(g); Image.fromarray((np.clip(t + (np.random.default_rng(0).random(t.shape) - .5) / 255, 0, 1) * 255 + .5).astype(np.uint8)).save(dst)
    print(dst, g.shape, "mean", g.mean((0, 1), dtype="f8").round(2), "z", np.percentile(z, [5, 50, 95]).round(0))
