"""Write AbyssConfig.cginc / config.txt from the layout in abysslib."""
from abysslib import *
d = LAMP_AIM - LAMP_POS; d /= np.linalg.norm(d); B = basis(d); f = lambda v: "float3(%.6f, %.6f, %.6f)" % tuple(v)
t = "#ifndef ABYSS_CFG\n#define ABYSS_CFG\n"
for n, v in (("LAMP_POS", LAMP_POS), ("LAMP_DIR", d), ("LAMP_R", B[:, 0]), ("LAMP_U", B[:, 1]), ("SUB_POS", SUB_POS), ("SUB_X", SUB_ROT[:, 0]), ("SUB_Y", SUB_ROT[:, 1]), ("SUB_Z", SUB_ROT[:, 2])): t += f"static const float3 {n} = {f(v)};\n"
t += "#define SHADOW_TAN 0.95\n#endif\n"; open(os.path.join(ROOT, "unity", "Assets", "Abyss", "Shaders", "AbyssConfig.cginc"), "w").write(t)
open(os.path.join(ROOT, "build", "config.txt"), "w").write("\n".join(" ".join(f"{x:.6f}" for x in v) for v in (LAMP_POS, d, B[:, 1]))); print(t)
