"""look preview. blender -b -P preview.py -- out.png cam tgt fov mesh[,mesh]   (Unity coordinates)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scn import *
a = sys.argv[sys.argv.index("--") + 1:]; [load(n) for n in a[4].split(",")]; sun(); sky(); cycles(int(os.environ.get("SPP", 20)), 5); sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = .3; f = lambda s: [float(x) for x in s.split(",")]; c, t = f(a[1]), f(a[2]); C = mathutils.Vector((c[0], c[2], c[1])); T = mathutils.Vector((t[0], t[2], t[1]))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location = C; cam.rotation_euler = (T - C).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = np.radians(float(a[3])); cam.data.clip_end = 3000; cam.data.clip_start = .02; sc.camera = cam
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.resolution_x, sc.render.resolution_y = 960, 640; sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
