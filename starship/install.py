"""Copy the finished Starship Deck arena into the live game and into ..\\skins\\Starship Deck."""
import os, shutil
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(os.environ.get("AUDIOSHIELD", r"G:\Games\SteamApps\common\Audioshield"), "skins")
F = [(os.path.join(D, "build", "starship.unity3d"), "starship.unity3d")] + [(os.path.join(D, "lua", n), n) for n in ("Starship Deck.lua", "ship_sky.png", "tooltip_EN.txt", "tooltip_micro_EN.txt", "uigraphic.jpg")] + [(os.path.join(G, "Stage Dive", n), n) for n in ("Sphere_32x16.obj", "CornerSpheresFat.obj", "DuckTriangle1.obj", "White.png")]
miss = [s for s, _ in F if not os.path.exists(s)]
if miss: raise SystemExit("not ready, missing: " + ", ".join(miss))
for t in (os.path.join(G, "Starship Deck"), os.path.join(os.path.dirname(D), "skins", "Starship Deck")):
    os.makedirs(t, exist_ok=True)
    for s, n in F: shutil.copy2(s, os.path.join(t, n))
    print("installed", t, round(sum(os.path.getsize(os.path.join(t, n)) for _, n in F) / 1e6, 1), "MB")
