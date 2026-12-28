"""faces.py <map> x,y,z ...: which textures the visible world polygons at a spot (world position of the eye) belong to, and how large they are."""
import sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "maplib"))
from bspcheck import Bsp  # noqa: E402

b = Bsp(next((ROOT / sys.argv[1] / "build").glob("*.bsp")))


def area(q):
    return np.linalg.norm(sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1))) / 2


for a in sys.argv[2:]:
    F = list(b.visible_faces(tuple(float(v) for v in a.split(","))))
    n, s, small, where = Counter(), Counter(), Counter(), Counter()
    for i in F:
        t = b.textures[b.texinfo[b.faces[i][4]][8]]
        t = t[0] if isinstance(t, tuple) else t
        k = area(b.polys[i])
        where[tuple(int(v // 512 * 512) for v in b.polys[i].mean(0)[:2])] += 1
        n[t] += 1
        s[t] += k
        small[t] += k < 700
    print(a, len(F), "polygons;", ", ".join(f"{t} {c} (mean {s[t] / c:.0f}, {small[t]} tiny)" for t, c in n.most_common(14)))
    print("  where (512-unit squares, lower corner):", ", ".join(f"{q} {c}" for q, c in where.most_common(16)))
    print("  height: ", dict(sorted(Counter(int(b.polys[i].mean(0)[2] // 100 * 100) for i in F).items())))
