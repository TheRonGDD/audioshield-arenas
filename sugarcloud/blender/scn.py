"""Shared Blender scene: meshes with simple candy colours, golden sun, pastel sky. Blender = Unity with y and z swapped."""
import bpy, os, struct, numpy as np, mathutils
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "build", "mesh"); SUN = np.array([.663, .5, .557]); SUN /= np.linalg.norm(SUN); SUNCOL = np.array([2.55, 1.86, 1.28])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def read(n):
    b = open(os.path.join(D, n + ".amesh"), "rb").read(); nv, ni = struct.unpack("<ii", b[4:12]); g = lambda o, w: np.frombuffer(b, "<f4", nv * w, 12 + nv * o).reshape(-1, w); return g(0, 3), g(32, 4).copy(), g(48, 4), np.frombuffer(b, "<i4", ni, 12 + nv * 80).reshape(-1, 3)
def load(n, gummy=False, ray=True):
    p, u1, u2, i = read(n)
    if gummy: a = u1[:, 3]; p = np.stack([np.cos(a) * p[:, 0] + np.sin(a) * p[:, 2], p[:, 1], -np.sin(a) * p[:, 0] + np.cos(a) * p[:, 2]], 1) + u2[:, :3]
    m = bpy.data.meshes.new(n); m.from_pydata(p[:, [0, 2, 1]].tolist(), [], i[:, ::-1].tolist()); m.update(calc_edges=True); m.validate(); m.shade_smooth(); at = m.color_attributes.new("alb", "FLOAT_COLOR", "POINT"); c = u1.copy(); mat = c[:, 3].copy(); c[:, :3] = np.clip(c[:, :3], 0, 1) ** 1.9
    if n == "lollies": c[mat == 10, :3] = c[mat == 10, :3] * .5 + .43
    c[:, 3] = 0 if gummy else mat / 20; at.data.foreach_set("color", c.reshape(-1).astype("f4")); m.color_attributes.new("bake", "FLOAT_COLOR", "POINT"); m.color_attributes.active_color_index = 1; o = bpy.data.objects.new(n, m); sc.collection.objects.link(o)
    mt = bpy.data.materials.new(n); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "alb"; bs.inputs["Roughness"].default_value = .55; nt.links.new(v.outputs[0], bs.inputs["Base Color"])
    if gummy:
        t = nt.nodes.new("ShaderNodeBsdfTransparent"); l = nt.nodes.new("ShaderNodeBsdfTranslucent"); d = nt.nodes.new("ShaderNodeMixShader"); d.inputs[0].default_value = .45; nt.links.new(v.outputs[0], t.inputs[0]); nt.links.new(v.outputs[0], l.inputs[0]); nt.links.new(t.outputs[0], d.inputs[1]); nt.links.new(l.outputs[0], d.inputs[2]); nt.links.new(d.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.materials.append(mt); return o, nt, bs, v
def light():
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = float(SUNCOL.max() * np.pi); s.data.color = (SUNCOL / SUNCOL.max()).tolist(); s.data.angle = .035; s.rotation_euler = mathutils.Vector((SUN[0], SUN[2], SUN[1])).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(s)
    a = np.load(os.path.join(R, "build", "tex", "sky_world.npy")); im = bpy.data.images.new("sky", a.shape[1], a.shape[0], float_buffer=True, alpha=False); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(a.reshape(-1)); im.update(); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image = im; w.node_tree.links.new(e.outputs[0], w.node_tree.nodes["Background"].inputs[0])
def cycles(spp, gpu=True):
    gpu = gpu and not os.environ.get("CPU")
    if not gpu: sc.render.threads_mode = "FIXED"; sc.render.threads = 10
    sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX" if gpu else "NONE"; pr.get_devices(); sc.cycles.device = "GPU" if gpu else "CPU"; sc.cycles.samples = spp; sc.view_settings.view_transform = "Raw"
