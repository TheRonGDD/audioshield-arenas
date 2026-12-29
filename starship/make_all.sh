#!/bin/bash
# From nothing to a finished arena bundle in build/. Needs Python (numpy scipy pillow scikit-image OpenEXR requests), Blender 4.3 and Unity 2017.4.33f1.
# Set PY, BLENDER and UNITY if they are not in the default places. SPP=16 gives a quick, noisy draft of the baked light.
set -e; cd "$(dirname "$0")"; export PY="${PY:-py}"; mkdir -p build/{mesh,tex,prev,shots}
(cd model; $PY config.py; $PY textures.py; $PY space.py planet rings moon nebula; $PY space.py world; $PY hull.py; $PY extras.py)   # extras after hull
./make_light.sh shadow bake env
./build_ship.sh
