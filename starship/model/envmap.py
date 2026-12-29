import numpy as np, OpenEXR
from PIL import Image
c = OpenEXR.File("../build/tex/envr.exr").channels(); k = next(iter(c)); a = c[k].pixels if c[k].pixels.ndim == 3 else np.dstack([c[q].pixels for q in "RGB"]); a = np.nan_to_num(a[..., :3].astype("f4")); Image.fromarray((np.sqrt(np.clip(a / 4, 0, 1)) * 255 + .5).astype(np.uint8)).save("../build/tex/env.png"); print("env", a.shape, a.mean((0, 1), dtype="f8").round(3))
