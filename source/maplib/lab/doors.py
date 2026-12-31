"""doors.py <map> [count]: cameras for lab/shots.sh, each looking at a narrow passage (doorway, gate, gap) from in front. Turn a line round to see the other side."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import world  # noqa: E402

B = Path(__file__).resolve().parents[2] / sys.argv[1] / "build"
b, most = world.Bsp(str(B / f"{sys.argv[1]}.bsp")), int((sys.argv[2:] or [12])[0])
T = world.tight(b, str(B / f"{sys.argv[1]}.nav"))
random.seed(4)
random.shuffle(T)
out = []
for one, two, low in T:
    if low:
        continue
    for a, c in ((one, two), (two, one)):
        a, c = np.array(a, float), np.array(c, float)
        m, d, z = (a + c) / 2, (a - c)[:2], max(a[2], c[2]) + 44
        d /= np.hypot(*d)
        way = [(*(m[:2] + d * r), z) for r in range(20, 215, 8)]
        wide = [(*(m[:2] + d * r + np.array((-d[1], d[0])) * q), z) for q in (-55, 55) for r in (140, 180)]
        if b.solid(way).any() or b.solid(wide).any():
            continue
        p = m[:2] + d * 190
        if all(math.dist(p, q) > 300 for q in out):
            out.append(p)
            print(f'"{round(p[0])} {round(p[1])} {round(z + 14)} -3 {round(math.degrees(math.atan2(-d[1], -d[0]))) % 360}"')
            break
    if len(out) >= most:
        break
