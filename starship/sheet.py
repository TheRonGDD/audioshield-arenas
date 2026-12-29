import sys
from PIL import Image
n = sys.argv[2:]; s = Image.new("RGB", (1920, 720 * ((len(n) + 1) // 2)))
for i, x in enumerate(n): s.paste(Image.open("build/shots/%s.png" % x).resize((960, 720)), (960 * (i % 2), 720 * (i // 2)))
s.save("build/shots/%s.png" % sys.argv[1])
