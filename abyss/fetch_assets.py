"""Download the CC0 Poly Haven scans used by the Abyss arena (https://polyhaven.com/license)."""
import os, requests
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "source_assets")
H = {"User-Agent": "asset-fetch/1.0"}
TEX = {"coast_sand_01": "2k", "sand_03": "2k", "rock_face_03": "2k", "rusty_metal_04": "2k"}
MOD = {"boulder_01": "2k", "namaqualand_boulder_02": "2k", "namaqualand_boulder_03": "2k", "namaqualand_boulder_05": "2k",
       "coast_rocks_05": "2k", "rock_07": "1k", "rock_09": "1k", "stone_01": "1k", "moon_rock_01": "1k",
       "rock_moss_set_02": "1k", "lambis_shell": "1k"}
def files(a): return requests.get(f"https://api.polyhaven.com/files/{a}", headers=H, timeout=30).json()
def get(job):
    url, dst = job
    if os.path.exists(dst): return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    r = requests.get(url, headers=H, timeout=60); r.raise_for_status()
    open(dst, "wb").write(r.content)
def jobs(a):
    f = files(a); out = []
    if a in TEX:
        for key in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement"):
            if key in f:
                u = f[key][TEX[a]]["jpg"]["url"]; out.append((u, os.path.join(ROOT, "tex", a, key + ".jpg")))
    else:
        g = f["gltf"][MOD[a]]["gltf"]; d = os.path.join(ROOT, "models", a)
        out.append((g["url"], os.path.join(d, a + ".gltf")))
        out += [(v["url"], os.path.join(d, k)) for k, v in g["include"].items()]
    return out
with ThreadPoolExecutor(12) as t:
    J = [j for js in t.map(jobs, list(TEX) + list(MOD)) for j in js]
    list(t.map(get, J))
print(len(J), "files")
