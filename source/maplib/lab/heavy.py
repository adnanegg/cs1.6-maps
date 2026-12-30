"""heavy.py <map> [seconds]: looks for the heaviest views where players walk (bomb sites, starts and about 110 spots of the bots' plan, eight directions each) and prints
the six heaviest, at least 500 units apart, and a typical one, as lines for testing/real_game/spots.csv. Then the fps to expect there (slowest 1 %, the formula in cost.py)."""
import sys
import time
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
src = (R / "source/maplib/lab/cost.py").read_text()
limit, sys.argv = float((sys.argv[2:] or [70])[0]), sys.argv[:2]
exec(src[:src.index("meta = json")])
from flow import Flow  # noqa: E402

m = sys.argv[1]
f = Flow(B / f"{m}.bsp")
marks, rnd = b.lump(11, "H"), np.random.default_rng(2)
PN = np.array([[v * (-1 if F[1] else 1) for v in b.planes[F[0]][:4]] for F in b.faces])
LO, HI = np.array([q.min(0) for q in b.polys]), np.array([q.max(0) for q in b.polys])
w = np.where(np.isfinite(f.T + f.CT), f.size, 0)
spots = [f.near(p) for p in f.sites] + [int(np.argmin(f.T)), int(np.argmin(f.CT))] + list(rnd.choice(len(w), min(110, (w > 0).sum()), p=w / w.sum(), replace=False))
t0, out, done = time.time(), [], 0
for i in spots:
    if time.time() - t0 > limit:
        break
    p = f.mid[i] + (0, 0, 54)
    if b.leaves[b.leaf(p)][0] != -1:
        continue
    done += 1
    s = pvs(p)
    V = [j for j, e in enumerate(E) if e[3] in s]
    F = np.fromiter({q[0] for k in s for q in marks[b.leaves[k][8]:b.leaves[k][8] + b.leaves[k][9]]}, int)
    F = F[PN[F, :3] @ p > PN[F, 3]]
    for yaw in range(0, 360, 45):
        a = np.radians(yaw)
        fw, rt, k = np.array((np.cos(a), np.sin(a), 0)), np.array((np.sin(a), -np.cos(a), 0)), np.ones(len(F), bool)
        for n in (fw + rt, fw - rt):
            k &= (np.where(n > 0, HI[F], LO[F]) - p) @ n > 0
        t, c = sum(E[j][1] for j in view(V, p, yaw)), int(k.sum())
        out.append((3.54 + 4.83e-3 * c + .321e-3 * t, c, t, yaw, p))
out.sort(key=lambda r: -r[0])
top = []
for r in out:
    if len(top) < 6 and all(np.linalg.norm(r[4] - q[4]) > 500 for q in top):
        top.append(r)
print(f"{done} spots looked at")
for n, (ms, c, t, yaw, p) in enumerate(top + [out[len(out) // 2]], 1):
    print(f"{m},{'heavy' if n <= len(top) else 'typical'},{n},{','.join(str(round(float(v))) for v in p)},{yaw},{c},{t}    slowest 1%: {1000 / ms:.0f}")
