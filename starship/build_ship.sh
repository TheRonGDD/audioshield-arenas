#!/bin/bash
# build_ship.sh [all|previews]   compile the bundle with Unity 2017.4.33f1 and render preview shots
D="$(cd "$(dirname "$0")" && pwd -W)"; P="${UNITY_PROJECTS:-$HOME/UnityEditors/projects}/StarshipDeck"; U="${UNITY:-$HOME/UnityEditors/2017.4.33f1/Editor/Unity.exe}"; mkdir -p "$P/Assets/Ship" "$P/Assets/GameStubs"; export SHIP_SRC="$D"
cp -ru "$D/unity/Assets/Ship/Shaders" "$D/unity/Assets/Ship/Editor" "$P/Assets/Ship/"; cp -u "$D/unity/Assets/GameStubs/"*.cs "$P/Assets/GameStubs/"
M=All; [ "$1" = previews ] && M=Previews
"$U" -batchmode -projectPath "$(cygpath -w "$P")" -buildTarget Win -force-d3d11 -executeMethod BuildShip.$M -logFile "$D/build/unity.log"; R=$?
grep -E "SHIP|error CS|Shader error|SHADER ERROR|License|activated" "$D/build/unity.log" | sort -u | head -30; echo "unity exit $R"; exit $R
