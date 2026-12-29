"""Bake the soft light only: planet and sky glow, windows, engines, and sunlight bounced between plates. Direct sun is done live with the shadow maps. blender -b -P bake.py -- samples"""
import time; import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scn import *
obs = {n: load(n)[0] for n in ("ship", "pad")}; S = sun(); sky(1.); cycles(int(sys.argv[-1])); sc.render.bake.target = "VERTEX_COLORS"; sc.cycles.max_bounces = 4; sc.render.bake.use_pass_color = False
for n, o in obs.items():
    t = time.time(); nv = len(o.data.vertices); tot = np.zeros((nv, 3)); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    for sunlit in (False, True):
        S.hide_render = not sunlit; sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0. if sunlit else 1.; sc.render.bake.use_pass_direct = not sunlit; sc.render.bake.use_pass_indirect = True
        for m in bpy.data.materials: m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0. if sunlit else 1.
        bpy.ops.object.bake(type="DIFFUSE"); a = np.empty(nv * 4, "f4"); o.data.color_attributes["bake"].data.foreach_get("color", a); tot += np.clip(np.nan_to_num(a.reshape(-1, 4)[:, :3]), 0, 6)
    f = os.path.join(D, n + ".amesh"); b = bytearray(open(f, "rb").read()); off = 12 + nv * 64; c = np.frombuffer(bytes(b[off:off + nv * 16]), "<f4").reshape(-1, 4).copy(); c[:, :3] = tot; b[off:off + nv * 16] = c.astype("<f4").tobytes(); open(f, "wb").write(b); print("BAKE", n, tot.mean(0).round(3), "p99", np.percentile(tot, 99).round(2), round(time.time() - t, 1), "s", flush=True)
