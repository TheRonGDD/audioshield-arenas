import sys, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "prev"); f = sys.argv[2:]; W = 2
s = Image.new("RGB", (W * 1100, (len(f) + W - 1) // W * 700))
for i, n in enumerate(f): s.paste(Image.open(os.path.join(D, n + ".png")).convert("RGB"), (i % W * 1100, i // W * 700))
s.resize((s.width * 4 // 5, s.height * 4 // 5)).save(os.path.join(D, sys.argv[1] + ".png"))
