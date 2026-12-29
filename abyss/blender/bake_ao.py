"""Bake ambient occlusion for the static scene into colour.r of each mesh."""
import bpy, os, struct, glob, time, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "build", "mesh"); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
names = ["terrain", "bones", "vents", "nautilus", "flora"] + sorted(os.path.basename(f)[:-6] for f in glob.glob(os.path.join(D, "rk_*.amesh"))); obs = {}
for n in names:
    b = open(os.path.join(D, n + ".amesh"), "rb").read(); nv, ni = struct.unpack("<ii", b[4:12]); p = np.frombuffer(b, "<f4", nv * 3, 12).reshape(-1, 3)[:, [0, 2, 1]]; i = np.frombuffer(b, "<i4", ni, 12 + nv * 80).reshape(-1, 3)[:, ::-1]
    m = bpy.data.meshes.new(n); m.from_pydata(p.tolist(), [], i.tolist()); m.update(calc_edges=True); m.validate(); m.shade_smooth(); m.color_attributes.new("ao", "FLOAT_COLOR", "POINT"); m.color_attributes.active_color_index = 0
    o = bpy.data.objects.new(n, m); sc.collection.objects.link(o); mt = bpy.data.materials.new(n); mt.use_nodes = True; m.materials.append(mt); obs[n] = o
sc.world = bpy.data.worlds.new("w"); sc.world.light_settings.distance = 1.6; sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); sc.cycles.device = "GPU"; sc.cycles.samples = 96
sc.render.bake.target = "VERTEX_COLORS"
for n, o in obs.items():
    t = time.time(); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="AO")
    a = np.empty(len(o.data.vertices) * 4, "f4"); o.data.color_attributes["ao"].data.foreach_get("color", a); a = a.reshape(-1, 4)[:, 0]; f = os.path.join(D, n + ".amesh"); b = bytearray(open(f, "rb").read()); nv = len(a); off = 12 + nv * 64
    c = np.frombuffer(bytes(b[off:off + nv * 16]), "<f4").reshape(-1, 4).copy(); c[:, 0] = np.clip(a, 0, 1); b[off:off + nv * 16] = c.astype("<f4").tobytes(); open(f, "wb").write(b); print("AO", n, round(float(a.mean()), 3), round(time.time() - t, 1), "s", flush=True)
