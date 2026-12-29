#!/bin/bash
# build_sugar.sh [all|previews]   compile the bundle with Unity 2017.4.33f1 and render preview shots
D="$(cd "$(dirname "$0")" && pwd -W)"; P="${UNITY_PROJECTS:-$HOME/UnityEditors/projects}/SugarCloud"; U="${UNITY:-$HOME/UnityEditors/2017.4.33f1/Editor/Unity.exe}"; mkdir -p "$P/Assets/Sugar" "$P/Assets/GameStubs"; export SUGAR_SRC="$D"
cp -ru "$D/unity/Assets/Sugar/Shaders" "$D/unity/Assets/Sugar/Editor" "$P/Assets/Sugar/"; cp -u "$D/unity/Assets/GameStubs/"*.cs "$P/Assets/GameStubs/"
M=All; [ "$1" = previews ] && M=Previews
"$U" -batchmode -projectPath "$(cygpath -w "$P")" -buildTarget Win -force-d3d11 -executeMethod BuildSugar.$M -logFile "$D/build/unity.log"; R=$?
grep -E "SUGAR|error CS|Shader error|SHADER ERROR|License|activated" "$D/build/unity.log" | sort -u | head -30; echo "unity exit $R"; exit $R
