#!/bin/bash
# prev.sh out cam tgt fov meshes (repeat groups of 5)   processor-only look previews, 3 at a time side by side
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 4.3/blender.exe}"; D="$(cd "$(dirname "$0")" && pwd -W)"; S="$D/build/prev"; export CPU=1; o=()
while [ $# -ge 5 ]; do o+=("$S/$1.png"); nice -n 10 timeout 100 "$B" -b -P "$D/blender/preview.py" -- "$S/$1.png" "$2" "$3" "$4" "$5" > "$S/$1.log" 2>&1 & shift 5; done; wait; grep -hE "Error|Traceback" "$S"/*.log | sort | uniq -c | head -5
$PY - "$S/sheet.png" "${o[@]}" <<'P'
import sys; from PIL import Image
n = sys.argv[2:]; s = Image.new("RGB", (1920, 640 * ((len(n) + 1) // 2)))
for i, f in enumerate(n): s.paste(Image.open(f).convert("RGB"), (960 * (i % 2), 640 * (i // 2)))
s.save(sys.argv[1])
P
