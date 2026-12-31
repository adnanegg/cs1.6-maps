"""longlines.py <map> [more than]: every long open line of the last build, not only the longest: one of each bundle. Mend them all, then build once."""
import os
import runpy
import sys
from pathlib import Path
import numpy as np
LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent))
import checks

more = float(sys.argv[2]) if len(sys.argv) > 2 else 2900
C = next(v for v in vars(checks).values() if isinstance(v, type) and hasattr(v, "sight"))


def sight(self, a="T", b="CT", spacing=80, longest=2000):
    cell = {}
    for n in self.seen[a]:
        cell.setdefault((n[0] // spacing, n[1] // spacing, n[2] // 64), (n[0], n[1], n[2] + 60))
    p = np.array(sorted(cell.values()))
    i, j = np.triu_indices(len(p), 1)
    d = np.linalg.norm(p[i] - p[j], axis=1)
    o = np.flatnonzero(d > more)
    o = o[np.argsort(-d[o])]
    o = np.concatenate([q[self.b.sees(p[i[q]], p[j[q]])] for q in np.array_split(o, len(o) // 20000 + 1)])
    o = o[self.b.sees(p[i[o]], p[j[o]], step=3)] if len(o) else o
    kept = []
    for k in o:
        A, B = p[i[k]], p[j[k]]
        for q in kept:
            if min(max(np.linalg.norm(A - q[0]), np.linalg.norm(B - q[1])), max(np.linalg.norm(A - q[1]), np.linalg.norm(B - q[0]))) < 420:
                q[2] += 1
                break
        else:
            kept.append([A, B, 1, d[k]])
    for A, B, n, L in kept:
        print(f"LINE {L:.0f}: {A.astype(int)} to {B.astype(int)}, {n} like it")
    return 0


C.sight = sight
os.chdir(LAB.parents[1] / sys.argv[1])
sys.argv = ["bigcheck.py", "."]
runpy.run_path(str(LAB.parent / "bigcheck.py"), run_name="__main__")
