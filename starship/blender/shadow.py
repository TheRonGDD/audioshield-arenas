"""Depth of the parked ship seen from the sun: a sharp map around the pad and one of the whole ship. blender -b -P shadow.py -- near|far size"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scn import *
kind, W = sys.argv[-2], int(sys.argv[-1]); P = []
for n in ("ship", "pad"):
    p, u1, c0, i = read(n); b = open(os.path.join(D, n + ".amesh"), "rb").read(); nv = len(p); mode = np.floor(np.frombuffer(b, "<f4", nv * 4, 12 + nv * 48).reshape(-1, 4)[:, 3]); i = i[mode[i[:, 0]] < 2]; m = bpy.data.meshes.new(n); m.from_pydata(p[:, [0, 2, 1]].tolist(), [], i[:, ::-1].tolist()); o = bpy.data.objects.new(n, m); sc.collection.objects.link(o); P.append(p[np.unique(i)])
P = np.concatenate(P); f = -SUN; r = np.cross([0, 1, 0], f); r /= np.linalg.norm(r); u = np.cross(f, r); a, b, c = P @ r, P @ u, P @ f
if kind == "near": cen = np.array([0, -1., 1.]); ca, cb, w, h = cen @ r, cen @ u, 34., 26.
else: ca, cb, w, h = (a.min() + a.max()) / 2, (b.min() + b.max()) / 2, np.ptp(a) + 1, np.ptp(b) + 1
c0 = c.min() - 2; dep = np.ptp(c) + 4; O = r * ca + u * cb + f * c0; B = lambda v: mathutils.Vector((v[0], v[2], v[1])); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.data.type = "ORTHO"; cam.data.ortho_scale = w; cam.data.clip_start = .001; cam.data.clip_end = dep + 5
M = mathutils.Matrix((B(r), B(u), -B(f))).transposed().to_4x4(); M.translation = B(O); cam.matrix_world = M; sc.camera = cam; sc.render.pixel_aspect_x = 1; sc.render.pixel_aspect_y = (h / W) / (w / W) if h > w else 1
if h <= w: sc.render.pixel_aspect_x = 1; sc.render.pixel_aspect_y = h / w
else: sc.render.pixel_aspect_x = w / h; sc.render.pixel_aspect_y = 1; cam.data.ortho_scale = h
if h <= w: sc.render.pixel_aspect_y, sc.render.pixel_aspect_x = 1, w / h                                       # Blender wants aspects >= 1
else: sc.render.pixel_aspect_x, sc.render.pixel_aspect_y = 1, h / w
cam.data.sensor_fit = "HORIZONTAL"; cam.data.ortho_scale = w; cycles(1, 6); sc.cycles.pixel_filter_type = "BOX"; sc.cycles.filter_width = .01; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.view_layers[0].use_pass_z = True; sc.render.resolution_x = sc.render.resolution_y = W; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"; sc.render.image_settings.color_depth = "32"; sc.render.filepath = os.path.join(R, "build", "tex", "sh_%s.exr" % kind); bpy.ops.render.render(write_still=True)
json.dump(dict(origin=O.tolist(), right=r.tolist(), up=u.tolist(), w=w, h=h, depth=dep), open(os.path.join(R, "build", "tex", "sh_%s.json" % kind), "w")); print("SHADOW", kind, round(w), round(h), round(dep))
