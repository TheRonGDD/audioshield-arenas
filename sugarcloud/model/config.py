from candylib import *
v = lambda a: "float3(%.6f, %.6f, %.6f)" % tuple(a)
open("../unity/Assets/Sugar/Shaders/CandyConfig.cginc", "w", newline="\n").write("#ifndef CANDY_CFG\n#define CANDY_CFG\nstatic const float3 SUN = %s;\n#define WATER_Y %.4f\n#endif\n" % (v(SUN), WATER_Y))
