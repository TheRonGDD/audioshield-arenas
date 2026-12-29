"""Compile every Starship Deck shader with the Windows D3D compiler (no Unity licence needed). Reports errors with line numbers."""
import ctypes, os, re, sys, glob
from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unity", "Assets", "Ship", "Shaders"); INC = os.environ.get("CGINCLUDES", os.path.expanduser("~/UnityEditors/2017.4.33f1/Editor/Data/CGIncludes")); dll = ctypes.WinDLL("d3dcompiler_47.dll")
class Macro(ctypes.Structure): _fields_ = [("n", ctypes.c_char_p), ("d", ctypes.c_char_p)]
def inline(src, seen):
    out = []
    for l in src.splitlines():
        m = re.match(r'\s*#\s*include\s+"([^"]+)"', l)
        if not m: out.append(l); continue
        for d in (D, INC):
            p = os.path.join(d, m[1])
            if os.path.exists(p): out += ['#line 1 "%s"' % m[1], inline(open(p, encoding="utf8", errors="replace").read(), seen)]; break
        else: raise SystemExit("missing include " + m[1])
    return "\n".join(out)
def msg(b):
    if not b: return ""
    vt = ctypes.cast(ctypes.cast(b, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p)); f = ctypes.WINFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p)(vt[3]); return ctypes.string_at(f(b)).decode(errors="replace")
def comp(j):
    f, st = j; s = open(f).read(); body = s[s.index("CGPROGRAM") + 9:s.index("ENDCG")]; off = s[:s.index("CGPROGRAM")].count("\n") + 1; src = ("#define UNITY_VERSION 201743\n#define SHADER_API_D3D11 1\n#define SHADER_TARGET 50\n#define UNITY_COMPILER_HLSL 1\n#define %s 1\n" % ("SHADER_STAGE_VERTEX" if st == "vs" else "SHADER_STAGE_FRAGMENT") + '#line 1 "HLSLSupport.cginc"\n' + inline(open(INC + "/HLSLSupport.cginc", encoding="utf8", errors="replace").read(), set()) + '\n#line 1 "UnityShaderVariables.cginc"\n' + inline(open(INC + "/UnityShaderVariables.cginc", encoding="utf8", errors="replace").read(), set()) + '\n#line %d "%s"\n' % (off, os.path.basename(f)) + inline(body, set())).encode()
    c, e = ctypes.c_void_p(), ctypes.c_void_p(); hr = dll.D3DCompile(src, ctypes.c_size_t(len(src)), None, None, None, b"vert" if st == "vs" else b"frag", (st + "_5_0").encode(), 1 << 12, 0, ctypes.byref(c), ctypes.byref(e)); t = msg(e); errs = [l for l in t.splitlines() if "error" in l]; return os.path.basename(f), st, hr, errs[:4]
bad = 0
with ThreadPoolExecutor(12) as T:
    for n, st, hr, errs in T.map(comp, [(f, s) for f in sorted(glob.glob(D + "/*.shader")) for s in ("vs", "ps")]):
        if hr: bad += 1; print("FAIL", n, st, *errs, sep="\n   ")
        else: print("ok  ", n, st)
sys.exit(bad > 0)
