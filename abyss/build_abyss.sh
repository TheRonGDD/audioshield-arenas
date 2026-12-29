#!/bin/bash
# build_abyss.sh [all|previews]   compile the bundle with Unity 2017.4.33f1 and render preview shots
D="$(cd "$(dirname "$0")" && pwd -W)"; P="${UNITY_PROJECTS:-$HOME/UnityEditors/projects}/Abyss"; U="${UNITY:-$HOME/UnityEditors/2017.4.33f1/Editor/Unity.exe}"; mkdir -p "$P/Assets/Abyss" "$P/Assets/GameStubs"; export ABYSS_SRC="$D"
cp -ru "$D/unity/Assets/Abyss/Shaders" "$D/unity/Assets/Abyss/Editor" "$P/Assets/Abyss/"; cp -u "$D/unity/Assets/GameStubs/"*.cs "$P/Assets/GameStubs/"
M=All; [ "$1" = previews ] && M=Previews
"$U" -batchmode -projectPath "$(cygpath -w "$P")" -buildTarget Win -force-d3d11 -executeMethod BuildAbyss.$M -logFile "$D/build/unity.log"; R=$?
grep -E "ABYSS|error CS|Shader error|SHADER ERROR|License|activated" "$D/build/unity.log" | sort -u | head -30; echo "unity exit $R"; exit $R
