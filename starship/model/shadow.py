"""Turns Blender's two depth renders from the sun into 16 bit shadow maps + the matching shader constants."""
import sys, json, numpy as np; sys.path.insert(0, "../../sugarcloud/model")
from post import rd
o = "#ifndef SHADOW_CFG\n#define SHADOW_CFG\n"
for k, n in enumerate(("near", "far")):
    j = json.load(open("../build/tex/sh_%s.json" % n)); _, z = rd("../build/tex/sh_%s.exr" % n); z = z[::-1]; d = np.clip(z / j["depth"], 0, 1); (d * 65535).astype("<u2").tofile("../build/tex/sh_%s.r16" % n); print(n, z.shape, "covered", round(float((z < 1e5).mean()), 3), "texel mm", round(j["w"] / z.shape[1] * 1000, 1), round(j["h"] / z.shape[0] * 1000, 1))
    f = lambda a: "float3(%.7f, %.7f, %.7f)" % tuple(a); o += "".join("static const float3 SH%s%d = %s;\n" % (a, k, f(j[b])) for a, b in (("O", "origin"), ("X", "right"), ("Y", "up"))) + "static const float3 SHS%d = %s;\n" % (k, f((1 / j["w"], 1 / j["h"], 1 / j["depth"])))
open("../unity/Assets/Ship/Shaders/ShadowConfig.cginc", "w", newline="\n").write(o + "#define SHN %d.0\n#endif\n" % z.shape[0])
