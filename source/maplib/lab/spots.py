"""spots.py <map> [x,y,z,yaw ...]: the views of testing/real_game/spots.csv (or these) in the present build: polygons, what fills the picture, and the fps to expect
on the player's laptop, median and slowest 1 %, from the formula fitted on its measurements. NAMES=20: how many kinds of models to list. TEX=8: also which textures the
world polygons carry: each with the count, and the mean width of a polygon (the compiler splits a face every 240 units of texture: a bigger scale means fewer)."""
import csv
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[3]
src = (R / "source/maplib/lab/cost.py").read_text()
args, sys.argv = sys.argv[2:], sys.argv[:2]
exec(src[:src.index("meta = json")])
marks = b.lump(11, "H")
PN = np.array([[v * (-1 if F[1] else 1) for v in b.planes[F[0]][:4]] for F in b.faces])
LO, HI = np.array([q.min(0) for q in b.polys]), np.array([q.max(0) for q in b.polys])
views = [("asked", *map(float, a.split(","))) for a in args] or [(r["nr"], *(float(r[k]) for k in ("x", "y", "z", "yaw"))) for r in csv.DictReader(open(R / "testing/real_game/spots.csv")) if r["map"] == sys.argv[1]]
for n, x, y, z, yaw in views:
    p = np.array((x, y, z))
    s = pvs(p)
    V = view([j for j, e in enumerate(E) if e[3] in s], p, yaw)
    F = np.fromiter({q[0] for k in s for q in marks[b.leaves[k][8]:b.leaves[k][8] + b.leaves[k][9]]}, int)
    F = F[PN[F, :3] @ p > PN[F, 3]]
    a = np.radians(yaw)
    f, r, k = np.array((np.cos(a), np.sin(a), 0)), np.array((np.sin(a), -np.cos(a), 0)), np.ones(len(F), bool)
    for q in (f + r, f - r):
        k &= (np.where(q > 0, HI[F], LO[F]) - p) @ q > 0
    c, many = Counter(), Counter()
    for j in V:
        c[E[j][0]] += E[j][1]
        many[E[j][0]] += 1
    t, w = sum(c.values()), int(k.sum())
    print(f"{n}: world {w} models {t}  median {1000 / (1.93 + 3.61e-3 * w + .21e-3 * t):.0f}  slowest 1% {1000 / (3.54 + 4.83e-3 * w + .321e-3 * t):.0f}   " + ", ".join(f"{q[:-4]} {v}" + (f"/{many[q]}" if many[q] > 1 else "") for q, v in c.most_common(int(os.environ.get("NAMES", 9)))))
    if os.environ.get("TEX"):
        T, W = Counter(), Counter()
        for i in F[k]:
            q = b.textures[b.texinfo[b.faces[i][4]][8]][0]
            T[q] += 1
            W[q] += float(np.linalg.norm(HI[i] - LO[i]))
        print("   " + ", ".join(f"{q} {v} ({W[q] / v:.0f})" for q, v in T.most_common(int(os.environ["TEX"]))))
