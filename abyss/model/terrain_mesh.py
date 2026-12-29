import numpy as np, os
from PIL import Image
from abysslib import *
# polar grid: 8 mm rings under the player (real shoe-print relief for stereo vision), widening to 150 m
A = 420
r = [0.0]
while r[-1] < 150: r.append(r[-1] + max(.0075, min(3.2, .0075 if r[-1] < .42 else (r[-1] - .42) * .047 + .009)))
r = np.array(r); th = np.linspace(0, 2 * np.pi, A + 1)
x = r[:, None] * np.sin(th); z = r[:, None] * np.cos(th); y = ground(x, z)
p = np.stack([x, y, z], -1).reshape(-1, 3); t = grid_tris(len(r), A + 1)[:, ::1]
n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
if n[:, 1].sum() < 0: t = t[:, ::-1]
d = z - ledge_edge(x)
s = np.gradient(y, axis=0) / np.maximum(np.gradient(r)[:, None], 1e-6)
rock = np.clip(sstep(-2.0, .2, d + .9 * fbm(x * .8, z * .8, 4, 90)) + sstep(.55, 1.1, np.abs(s)) * (np.hypot(x, z) > 2), 0, 1)
dep, rim, _ = footprints(x, z)
col = np.stack([np.ones_like(y), rock, dep, rim], -1).reshape(-1, 4)
m = Mesh(); m.add(p, t, np.stack([x, z], -1).reshape(-1, 2), col=col, orient=False); m.save("terrain")
# crisp tread detail for the print, 1024 px across 1 m: height -> normal (rg) + occlusion (b) + mask (a)
N = 1024; g = (np.arange(N) + .5) / N - .5; X, Z = np.meshgrid(g, g); dep, rim, tr = footprints(X, Z)
grain = np.random.default_rng(1).normal(0, 1, (N, N)); h = (-.024 * dep + .006 * rim * (1 - dep) + .0065 * tr * dep) + .00022 * grain * (.4 + dep)
gz, gx = np.gradient(h, 1 / N); nn = np.stack([-gx, -gz], -1); nn /= np.sqrt(1 + (nn**2).sum(-1, keepdims=True))
occ = 1 - dep * (.38 + .34 * (1 - tr)); mask = np.clip(dep + rim, 0, 1)
im = np.stack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, occ, mask], -1)
os.makedirs(os.path.join(ROOT, "build", "tex"), exist_ok=True)
Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)[::-1]).save(os.path.join(ROOT, "build", "tex", "footprint.png"))
# height field for crabs (48 m square, sampled in the vertex shader)
H = 512; g = ((np.arange(H) + .5) / H - .5) * 48; X, Z = np.meshgrid(g, g)
terrain(X, Z).astype("<f4").tofile(os.path.join(ROOT, "build", "tex", "height.r32"))
print("edge ahead at", ledge_edge(0.), "lamp", LAMP_POS, "range", np.linalg.norm(LAMP_POS - LAMP_AIM))
