"""Decimate the Poly Haven scans and dump them as raw arrays (Unity axes): build/scan/<name>.npz"""
import bpy, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "source_assets", "models"); O = os.path.join(R, "build", "scan"); os.makedirs(O, exist_ok=True)
T = {"boulder_01": 7000, "namaqualand_boulder_02": 6000, "namaqualand_boulder_03": 6000, "namaqualand_boulder_05": 3500, "coast_rocks_05": 14000, "rock_07": 1500, "rock_09": 1200, "stone_01": 1500, "moon_rock_01": 1600, "rock_moss_set_02": 1600, "lambis_shell": 5000}
import sys; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(T)
for n, tgt in [(k, v) for k, v in T.items() if k in A]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(D, n, n + ".gltf")); dg = bpy.context.evaluated_depsgraph_get(); out = {}; k = 0
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        o.data.transform(o.matrix_world); o.matrix_world.identity(); f = tgt / max(1, len(o.data.polygons))
        w = o.modifiers.new("w", "WELD"); w.merge_threshold = 1e-4 * max(o.dimensions)
        if f < 1: m = o.modifiers.new("d", "DECIMATE"); m.ratio = f; m.use_collapse_triangulate = True
        dg.update(); e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); L = len(m.loops)
        vi = np.empty(L, int); m.loops.foreach_get("vertex_index", vi); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        nr = np.empty(L * 3); m.corner_normals.foreach_get("vector", nr); uv = np.empty(L * 2); m.uv_layers[0].data.foreach_get("uv", uv); t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get("loops", t)
        nv = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("normal", nv)
        key = np.concatenate([vi[:, None], np.round(uv.reshape(-1, 2) * 8192)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        p = co[vi[first]]; p = p - np.array([(co[:, 0].min() + co[:, 0].max()) / 2, (co[:, 1].min() + co[:, 1].max()) / 2, co[:, 2].min()])
        out[f"p{k}"] = p[:, [0, 2, 1]]; out[f"n{k}"] = nv.reshape(-1, 3)[vi[first]][:, [0, 2, 1]]; out[f"u{k}"] = uv.reshape(-1, 2)[first]; out[f"i{k}"] = inv[t].reshape(-1, 3)[:, ::-1]; k += 1; e.to_mesh_clear()
    np.savez(os.path.join(O, n + ".npz"), count=k, **out); print("SCAN", n, k, [len(out[f"i{j}"]) for j in range(k)], np.ptp(out["p0"], 0).round(2))
