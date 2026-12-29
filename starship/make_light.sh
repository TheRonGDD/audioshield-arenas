#!/bin/bash
# make_light.sh [shadow] [bake] [env]   run after changing any mesh. SPP overrides quality. CPU=1 THREADS=6 keeps it off the graphics card.
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 4.3/blender.exe}"; cd "$(dirname "$0")"; D="$(pwd -W)"; PY=${PY:-py}
for k in "$@"; do case $k in
 shadow) for m in near far; do "$B" -b -P blender/shadow.py -- $m 4096 > build/prev/sh_$m.log 2>&1 & done; wait; grep -hE "SHADOW|Error" build/prev/sh_*.log; (cd model; $PY shadow.py);;
 bake) "$B" -b -P blender/bake.py -- ${SPP:-256} > build/prev/bake.log 2>&1; grep -E "BAKE|Error|Trace" build/prev/bake.log;;
 env) "$B" -b -P blender/env.py -- 2048 ${SPP:-128} "$D/build/tex/envr.exr" > build/prev/env.log 2>&1; grep -E "ENV|Error" build/prev/env.log; (cd model; $PY envmap.py);; esac; done
