"""brushat.py <map> x,y,z ...: which blocks of the .map file hold a world point, with their size, textures and the smallest angle between two of their sides."""
import math
import re
import sys
from pathlib import Path
import numpy as np
M = sys.argv[1]
T = (Path(__file__).resolve().parents[2] / M / "build" / f"{M}.map").read_text()
B, ent, cls = [], None, ""
rx = re.compile(r"\( (\S+) (\S+) (\S+) \) \( (\S+) (\S+) (\S+) \) \( (\S+) (\S+) (\S+) \) (\S+)")
cur = None
for line in T.splitlines():
    if line.startswith('"classname"'):
        cls = line.split('"')[3]
    if line.startswith("{"):
        cur = []
    q = rx.match(line)
    if q and cur is not None:
        v = np.array([float(x) for x in q.groups()[:9]]).reshape(3, 3)
        n = np.cross(v[2] - v[0], v[1] - v[0])
        n = n / np.linalg.norm(n)
        cur.append((n, n @ v[0], q.group(10)))
    if line.startswith("}") and cur:
        B.append((cls, cur))
        cur = None
for a in sys.argv[2:]:
    p = np.array([float(v) for v in a.split(",")])
    for c, f in B:
        s = 1 if f[0][0] @ np.mean([k[0] * k[1] for k in f], 0) - f[0][1] < 1e9 else -1
        if all(n @ p - d <= .1 for n, d, _ in f) or all(n @ p - d >= -.1 for n, d, _ in f):
            ang = min(math.degrees(math.acos(min(1, max(-1, f[i][0] @ f[j][0])))) for i in range(len(f)) for j in range(i))
            print(a, c, len(f), "sides, smallest angle %.2f" % ang, sorted({k[2] for k in f}))
