# Three custom arenas for Audioshield

**[Look around in 360 degrees and read how they were made](https://therongdd.github.io/audioshield-arenas/)**

| Abyss | Sugar Cloud | Starship Deck |
|---|---|---|
| ![Submarine with a searchlight in dark water](docs/img/abyss_behind_nautilus.jpg) | ![Candy valley with gummy bears](docs/img/sugar_cloud_forward.jpg) | ![Bridge tower over a dark deck](docs/img/starship_behind_bridge_tower.jpg) |
| [Download](https://github.com/TheRonGDD/audioshield-arenas/releases/latest/download/Abyss.zip) | [Download](https://github.com/TheRonGDD/audioshield-arenas/releases/latest/download/Sugar-Cloud.zip) | [Download](https://github.com/TheRonGDD/audioshield-arenas/releases/latest/download/Starship-Deck.zip) |

## Install

1. Unzip the arena into `Audioshield\skins` (Steam: right-click Audioshield, Manage, Browse local files).
2. Run `finish_install.cmd` in the arena's folder. It copies four orb files that belong to the game (`Sphere_32x16.obj`, `CornerSpheresFat.obj`, `DuckTriangle1.obj`, `White.png`) from `skins\Stage Dive`. You can also copy them by hand.
3. Restart Audioshield and pick the arena.

Settings such as brightness are at the top of each arena's `.lua` file. Save and restart the song to see a change.

## Build from source

You need Windows with Git Bash, Python 3.12, Blender 4.3 and Unity 2017.4.33f1 (free Personal licence).

```bash
py -m pip install numpy scipy pillow scikit-image OpenEXR requests
./abyss/make_all.sh            # or sugarcloud, or starship. SPP=16 in front gives a quick draft of the baked light
AUDIOSHIELD="C:/Program Files (x86)/Steam/steamapps/common/Audioshield" py abyss/install.py
```

Starship Deck uses a few helpers from `sugarcloud/model` and `scripts`, so keep the folders together.

| Variable | Default |
|---|---|
| `PY` | `py` |
| `BLENDER` | `/c/Program Files/Blender Foundation/Blender 4.3/blender.exe` |
| `UNITY` | `~/UnityEditors/2017.4.33f1/Editor/Unity.exe` |
| `UNITY_PROJECTS` | `~/UnityEditors/projects` (generated projects go here) |

| Folder | What is in it |
|---|---|
| `<arena>/model` | Python that builds the meshes, textures and sky |
| `<arena>/blender` | Light baking with Cycles |
| `<arena>/unity/Assets` | Shaders and the script that builds the bundle and renders previews |
| `<arena>/lua` | The Lua file and menu card the game reads |
| `scripts/orbpath.py` | Lists scenery that would hide incoming orbs |

After the first build, `./build_abyss.sh previews` (or `build_sugar.sh`, `build_ship.sh`) renders the views listed in `shots.txt` to `build/shots`.

## Notes for making your own

* **Folder.** An arena is a folder in `skins` with a Lua file of the same name, a 256 x 128 `uigraphic.jpg`, and `tooltip_EN.txt` and `tooltip_micro_EN.txt`.
* **Space.** The player is at the origin facing +Z, the floor is Y = 0, and one unit is one metre.
* **Bundles.** `CreateObject` with `assetBundle` loads the bundle's `mainAsset`, so build it with the old `BuildPipeline.BuildAssetBundle`. Set `prefabKeepExistingMaterial = true` and put every child on layer 13.
* **Rendering.** The game runs Direct3D 11 in Gamma colour space with multi-pass stereo.
* **Music.** Add stub classes named `FFT_GPUSender` and `SetMaterialColor` with the same fields as the game's (see `unity/Assets/GameStubs`). In the game the real components run and feed your material.
* **Settings from Lua.** `UpdateMaterial` cannot reach materials in a bundle. Linear fog ignores `fogdensity`, so it can carry numbers to your shaders in `unity_FogParams.y`.
* **Sky.** `SetSkybox{skysphere=...}` turns on a real sphere with a 20 km radius that writes depth. Draw your own sky nearer than that or it will be hidden.
* **Orbs.** From the player they fill about 47 degrees to each side and 3 to 28 degrees above the horizon, out past 240 m. Keep big, close things out of that area, including things that move.
* **Orb colours.** Beyond roughly 9 to 17 m the game draws orbs as flat sprites and forces the colour to full brightness, so a dark orb arrives bright and then pops dark. A colour with one channel at 255 does not change. `SugarFarOrbs.shader` in Sugar Cloud shows how to darken the far ones from inside a bundle.
* **Shaders in Unity 2017.** `CGPROGRAM` must not be on line 1 of a `.shader` file, and `ReadPixels` returns garbage for `RFloat`, so use `RGBAFloat`.

## Credits

Directed and play tested by TheRonGDD. Code written by Claude (Anthropic). Rock scans, shell and ground textures in Abyss are CC0 from [Poly Haven](https://polyhaven.com). The web page uses the [Barlow](https://github.com/jpt/barlow) typeface under the SIL Open Font License.

The orb and shield setup in the Lua files follows the game's own Stage Dive arena. This is a fan project. Audioshield is made by Dylan Fitterer, who has no part in it.

Code is under the [MIT licence](LICENSE).
