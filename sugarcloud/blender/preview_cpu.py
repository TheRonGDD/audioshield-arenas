"""clay preview: blender -b -P preview.py -- out.png camx,y,z tgtx,y,z fov mesh[,mesh...]   (Unity coordinates)"""
import bpy, sys, os, struct, numpy as np, mathutils
a = sys.argv[sys.argv.index("--") + 1:]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def load(n):
    b = open(os.path.join(R, "build", "mesh", n + ".amesh"), "rb").read(); nv, ni = struct.unpack("<ii", b[4:12])
    p = np.frombuffer(b, "<f4", nv * 3, 12).reshape(-1, 3)[:, [0, 2, 1]]; i = np.frombuffer(b, "<i4", ni, 12 + nv * 80).reshape(-1, 3)[:, ::-1]
    c = np.frombuffer(b, "<f4", nv * 4, 12 + nv * 32).reshape(-1, 4).copy(); pv = np.frombuffer(b, "<f4", nv * 4, 12 + nv * 48).reshape(-1, 4)
    if n == "bears" or n == "crystals":
        a = c[:, 3]; q = p[:, [0, 2, 1]]; x = np.cos(a) * q[:, 0] + np.sin(a) * q[:, 2]; z = -np.sin(a) * q[:, 0] + np.cos(a) * q[:, 2]; q = np.stack([x, q[:, 1], z], 1) + pv[:, :3]; p = q[:, [0, 2, 1]]
    c[:, :3] = c[:, :3] ** 1.6; c[:, 3] = 1
    m = bpy.data.meshes.new(n); m.from_pydata(p.tolist(), [], i.tolist()); m.update(calc_edges=True); m.validate(verbose=False); m.shade_smooth(); m.update()
    at = m.color_attributes.new("c", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", c.reshape(-1)); o = bpy.data.objects.new(n, m); sc.collection.objects.link(o)
    mt = bpy.data.materials.new(n); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = .55
    v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "c"; nt.links.new(v.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .4; m.materials.append(mt)
for n in a[4].split(","): load(n)
f = lambda s: [float(x) for x in s.split(",")]; c, t = f(a[1]), f(a[2]); C = mathutils.Vector((c[0], c[2], c[1])); T = mathutils.Vector((t[0], t[2], t[1]))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location = C; cam.rotation_euler = (T - C).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = np.radians(float(a[3])); sc.camera = cam
cam.data.clip_end = 1000; cam.data.clip_start = .01
l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 3; l.rotation_euler = (C - T).to_track_quat("Z", "Y").to_euler(); l.rotation_euler.x += .5; l.rotation_euler.z += .5; sc.collection.objects.link(l)
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .42, .5, 1)
sc.render.engine = "CYCLES"; bpy.context.preferences.addons["cycles"].preferences.compute_device_type = "NONE"; bpy.context.preferences.addons["cycles"].preferences.get_devices(); sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = 9; sc.cycles.samples = 10; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1100, 700; sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
