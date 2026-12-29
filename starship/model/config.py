"""Writes the constants the shaders share with the models."""
from shiplib import *
v = lambda a: "float3(%.6f, %.6f, %.6f)" % tuple(a); e1 = unit(np.cross(RN, [0, 0, 1.])); e2 = np.cross(e1, RN)
open("../unity/Assets/Ship/Shaders/ShipConfig.cginc", "w", newline="\n").write("#ifndef SHIP_CFG\n#define SHIP_CFG\n" + "".join("static const float3 %s = %s;\n" % (n, v(a)) for n, a in dict(SUN=SUN, SUNCOL=SUNCOL, PC=PC, RN=RN, RE1=e1, RE2=e2, MOON=MOON).items()) + "#define MOONR %.5f\n#include \"ShadowConfig.cginc\"\n#endif\n" % MOONR)
