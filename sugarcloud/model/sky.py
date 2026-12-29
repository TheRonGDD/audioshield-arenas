"""Pastel golden-hour sky radiance (Unity directions). Writes the light source image used by Blender."""
import numpy as np
from candylib import SUN, sstep
def sky(d):
    y = d[..., 1:2]; s = np.clip(d @ SUN, -1, 1)[..., None]; hz, md, zn, lo = (np.array(c) for c in ((1.22, .80, .56), (1.02, .56, .70), (.24, .46, .98), (.86, .62, .60)))
    c = hz + (md - hz) * sstep(.0, .26, y); c = c + (zn - c) * sstep(.16, .85, y); c = np.where(y < 0, hz + (lo - hz) * sstep(0, -.5, y), c)
    g = np.clip(s, 0, 1); c = c + (np.array([1.42, .92, .50]) - c) * np.clip(.62 * g**5 + .25 * g**30, 0, .9); return c * .92 + np.array([1., .62, .28]) * (.10 * g**6 + .7 * g**40) + np.array([1, .85, .6]) * 3. * g**700 * 1.5
if __name__ == "__main__":
    W, H = 2048, 1024; u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); a = -(u - .5) * 2 * np.pi; e = (v - .5) * np.pi; b = np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], -1); np.save("../build/tex/sky_world.npy", np.dstack([sky(b[..., [0, 2, 1]]), np.ones((H, W))]).astype("f4")); print("sky ok")
