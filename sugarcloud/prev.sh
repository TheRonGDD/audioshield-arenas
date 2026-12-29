#!/bin/bash
# usage: prev.sh out cam tgt fov meshes  (repeat groups of 5; runs them in parallel)
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 4.3/blender.exe}"; D="$(cd "$(dirname "$0")" && pwd -W)"; S="$D/build/prev"; mkdir -p "$S"
while [ $# -ge 5 ]; do timeout 55 "$B" -b -P "$D/blender/preview_cpu.py" -- "$S/$1.png" "$2" "$3" "$4" "$5" > "$S/$1.log" 2>&1 & shift 5; done; wait
grep -hE "^Error|Traceback|Error:" "$S"/*.log | sort | uniq -c | head -5; ls "$S"/*.png
