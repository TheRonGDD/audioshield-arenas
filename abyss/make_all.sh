#!/bin/bash
# From nothing to a finished arena bundle in build/. Needs Python (numpy scipy pillow scikit-image OpenEXR requests), Blender 4.3 and Unity 2017.4.33f1.
# Set PY, BLENDER and UNITY if they are not in the default places. SPP=16 gives a quick, noisy draft of the baked light.
set -e; cd "$(dirname "$0")"; export PY="${PY:-py}"; mkdir -p build/{mesh,tex,prev,shots}
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 4.3/blender.exe}"
$PY fetch_assets.py                                        # CC0 rock scans and sand from Poly Haven
"$B" -b -P blender/export_scans.py | grep -E "Error|Trace" || true
(cd model; for f in config textures terrain_mesh nautilus creatures monsters scenery; do $PY $f.py; done)
"$B" -b -P blender/bake_ao.py | grep -E "^AO|Error"
./build_abyss.sh
