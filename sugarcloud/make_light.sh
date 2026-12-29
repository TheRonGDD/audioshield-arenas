#!/bin/bash
# make_light.sh [bake] [far] [env]   ray-traced lighting on the GPU (run after changing any mesh). SPP/W override quality.
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 4.3/blender.exe}"; cd "$(dirname "$0")"; D="$(pwd -W)"; PY=${PY:-py}; mkdir -p build/prev
for k in "$@"; do case $k in
 bake) "$B" -b -P blender/bake.py -- ${SPP:-384} > build/prev/bake.log 2>&1; grep -E "BAKE|Error|Trace" build/prev/bake.log; (cd model; $PY shells.py);;
 far) "$B" -b -P blender/pano.py -- far ${W:-8192} ${SPP:-160} "$D/build/tex/far.exr" > build/prev/far.log 2>&1; grep -E "PANO|Error" build/prev/far.log; (cd model; $PY post.py far ../build/tex/far.exr ../build/tex/pano.png);;
 env) "$B" -b -P blender/pano.py -- env ${W:-2048} ${SPP:-96} "$D/build/tex/envr.exr" > build/prev/env.log 2>&1; grep -E "PANO|Error" build/prev/env.log; (cd model; $PY post.py env ../build/tex/envr.exr ../build/tex/env.png);; esac; done
