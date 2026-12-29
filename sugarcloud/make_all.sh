#!/bin/bash
# From nothing to a finished arena bundle in build/. Needs Python (numpy scipy pillow scikit-image OpenEXR requests), Blender 4.3 and Unity 2017.4.33f1.
# Set PY, BLENDER and UNITY if they are not in the default places. SPP=16 gives a quick, noisy draft of the baked light.
set -e; cd "$(dirname "$0")"; export PY="${PY:-py}"; mkdir -p build/{mesh,tex,prev,shots}
(cd model; $PY config.py; $PY textures.py; $PY sky.py; $PY gummy.py; $PY bears.py spots; $PY scenery.py all; $PY bears.py go; $PY fluff.py; $PY far.py)
./make_light.sh bake far env
./build_sugar.sh
