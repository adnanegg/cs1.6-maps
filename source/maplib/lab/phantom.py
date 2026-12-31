"""phantom.py <map or .bsp> [grid]: looks for invisible blocks that the compiler left in the air: a standing player is stopped where nothing is drawn, while a crouching one with
the same feet passes. sink.py finds the opposite, floors one falls through. Cure: lab/clip.sh.
CLIP blocks that hang low do the same on purpose. So only places inside a box that the compiler called "Ambiguous leafnode content" in build/make.log count as faults (exit code 1);
"all" as third argument lists the others too."""
import re
import sys
from pathlib import Path

import numpy as np

src = (Path(__file__).resolve().parent / "sink.py").read_text()
exec(src[:src.index("zs = np.arange")])                                          # reads the map, gives solid(points, hull)
crouch = model[12]
X, Y = np.arange(x0 + 8, x1, G), np.arange(y0 + 8, y1, G)
XY = np.array(np.meshgrid(X, Y)).reshape(2, -1).T + .37
box = np.array([(x, y, z) for x in (-16.5, -8, 0, 8, 16.5) for y in (-16.5, -8, 0, 8, 16.5) for z in range(0, 77, 7)], float) + (0, 0, -37.5)
bad = []
for z in np.arange(z0 + 40, z1 - 36, 8):
    p = np.c_[XY, np.full(len(XY), z + .4)]
    p = p[~solid(p, 0)]
    p = p[solid(p, 1)]
    p = p[~solid(p - (0, 0, 18), 1, crouch)]
    p = p[solid(p - (0, 0, 28), 1, crouch)] if len(p) else p                     # his feet are on something
    if len(p):
        free = ~solid((p[:, None] + box).reshape(-1, 3), 0).reshape(len(p), -1).any(1)
        bad += p[free].tolist()
cells = {}
for q in map(np.array, bad):
    cells.setdefault(tuple((q // (2 * G)).astype(int)), []).append(q)
groups = []
while cells:
    todo, g = [next(iter(cells))], []
    while todo:
        c = todo.pop()
        if c in cells:
            g += cells.pop(c)
            todo += [(c[0] + i, c[1] + j, c[2] + k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]
    groups.append(g)
groups = sorted((g for g in groups if len(g) > 2), key=len, reverse=True)
log = f.with_name("make.log")
num = r"\((-?\d+) (-?\d+) (-?\d+)\)"
warned = [np.array(list(map(int, m))) for m in re.findall(r"Ambiguous leafnode content.*? at " + num + "-" + num, log.read_text(errors="ignore"))] if log.exists() else []
if "all" not in sys.argv[3:]:
    groups = [g for g in groups if any(np.all((np.array(g) > w[:3] - 24) & (np.array(g) < w[3:] + 24), 1).any() for w in warned)]
print(f"{a}: {len(warned)} warnings of the compiler, {len(groups)} invisible blocks there")
for g in groups[:12]:
    print("  ", len(g), "points", np.min(g, 0).round().astype(int).tolist(), np.max(g, 0).round().astype(int).tolist())
sys.exit(bool(groups))
