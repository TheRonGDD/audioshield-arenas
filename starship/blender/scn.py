"""Shared Blender scene: ship meshes, sun, planet-lit sky, glowing windows and engines. Blender = Unity with y and z swapped. Env CPU=1 keeps it off the graphics card."""
import bpy, os, sys, struct, numpy as np, mathutils
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "build", "mesh")
def vec(az, el): a, e = np.radians(az), np.radians(el); return np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
SUN = vec(62, 27); SUNCOL = np.array([3.10, 2.80, 2.42]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
EMI = {5: 2.2, 6: 5.0, 7: 7.0, 8: 6.0, 9: 1.8, 11: 3.0}
def read(n):
    b = open(os.path.join(D, n + ".amesh"), "rb").read(); nv, ni = struct.unpack("<ii", b[4:12]); g = lambda o, w: np.frombuffer(b, "<f4", nv * w, 12 + nv * o).reshape(-1, w); return g(0, 3), g(32, 4).copy(), g(64, 4), np.frombuffer(b, "<i4", ni, 12 + nv * 80).reshape(-1, 3)
def load(n):
    p, u1, c0, i = read(n); m = bpy.data.meshes.new(n); m.from_pydata(p[:, [0, 2, 1]].tolist(), [], i[:, ::-1].tolist()); m.update(calc_edges=True); m.validate(); mat = np.round(u1[:, 3]).astype(int); col = u1.copy(); col[:, :3] = np.clip(col[:, :3], 0, 1) ** 1.9; col[:, 3] = np.select([mat == 4, mat == 12, mat == 1], [.9, .9, .3], 0.)
    em = np.zeros((len(p), 4)); 
    for k, e in EMI.items(): w = mat == k; em[w, :3] = u1[w, :3] ** 1.9 * e * (c0[w, 3:4] if k == 5 else 1)
    if n == "pad": em[(mat == 6) & (c0[:, 3] < .5), :3] = 0                   # the floor rings light the deck in the shader instead
    em[:, 3] = 1; 
    for nm, a in (("alb", col), ("emi", em), ("bake", np.ones((len(p), 4)))): m.color_attributes.new(nm, "FLOAT_COLOR", "POINT").data.foreach_set("color", a.reshape(-1).astype("f4"))
    m.color_attributes.active_color_index = 2; o = bpy.data.objects.new(n, m); sc.collection.objects.link(o); mt = bpy.data.materials.new(n); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]
    v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "alb"; e = nt.nodes.new("ShaderNodeVertexColor"); e.layer_name = "emi"; nt.links.new(v.outputs[0], bs.inputs["Base Color"]); nt.links.new(e.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1; bs.inputs["Roughness"].default_value = .45; m.materials.append(mt); return o, nt, bs, v
def sun():
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = float(SUNCOL.max() * np.pi); s.data.color = (SUNCOL / SUNCOL.max()).tolist(); s.data.angle = .012; s.rotation_euler = mathutils.Vector((SUN[0], SUN[2], SUN[1])).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(s); return s
def sky(k=1.):
    a = np.load(os.path.join(R, "build", "tex", "sky_world.npy")); im = bpy.data.images.new("sky", a.shape[1], a.shape[0], float_buffer=True, alpha=False); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(a.reshape(-1)); im.update(); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image = im; b = w.node_tree.nodes["Background"]; b.inputs[1].default_value = k; w.node_tree.links.new(e.outputs[0], b.inputs[0])
def cycles(spp, threads=8):
    gpu = not os.environ.get("CPU")
    if not gpu: sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", threads))
    sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX" if gpu else "NONE"; pr.get_devices(); sc.cycles.device = "GPU" if gpu else "CPU"; sc.cycles.samples = spp; sc.view_settings.view_transform = "Raw"
