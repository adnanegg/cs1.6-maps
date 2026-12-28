"""drawn.py <map> [name=x,y,z …]: what the engine draws in the most expensive direction of a spot: polygons by picture and by distance. No spots: the five worst of the map's places."""
import json
import math
import sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "maplib"))
from bspcheck import Bsp  # noqa: E402
B = ROOT / sys.argv[1] / "build"
b = Bsp(next(B.glob("*.bsp")))
meta = json.loads((B / "meta.json").read_text())
spots = {a.split("=")[0]: [float(v) for v in a.split("=")[1].split(",")] for a in sys.argv[2:]} or {k: (v[0], v[1], v[2] + 64) for k, v in {**meta["starts"], **meta["places"]}.items()}
rows = sorted(((b.drawn(p), k, p) for k, p in spots.items()), reverse=True)[:5 if len(sys.argv) < 3 else None]
name = [(lambda t: str(t[0] if isinstance(t, (tuple, list)) else t))(b.textures[b.texinfo[f[4]][8]]) for f in b.faces]
for _, k, p in rows:
    p = np.array(p, float)
    ids = np.array(sorted(b.visible_faces(p)))
    ids = ids[b.fn[ids] @ p > b.fd[ids]]
    rel, best = b.mid[ids] - p, None
    for a in range(8):
        keep = np.ones(len(ids), bool)
        for s in (math.pi * a / 4 + math.pi / 4, math.pi * a / 4 - math.pi / 4):
            keep &= rel[:, 0] * math.cos(s) + rel[:, 1] * math.sin(s) > -b.rad[ids]
        if best is None or keep.sum() > best[1].sum():
            best = (a * 45, keep)
    I, d = ids[best[1]], np.linalg.norm(rel[best[1]], axis=1)
    print(f"{k}: {len(I)} towards {best[0]}; by distance {np.histogram(d, (0, 500, 1000, 2000, 3000, 4000, 9000))[0].tolist()}")
    print("   ", ", ".join(f"{t} {n}" for t, n in Counter(name[i] for i in I).most_common(16)))
