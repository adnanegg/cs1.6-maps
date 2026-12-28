"""Can a player climb every ladder? python3 maplib/lab/ladders.py <map>
Goes up the free side of each func_ladder with the player's box and names whatever is in the way."""
import json, math, re, sys, pathlib
import numpy as np
name = sys.argv[1]
here = pathlib.Path(__file__).resolve().parents[2] / name / "build"
raw = (here / f"{name}.bsp").read_bytes()
L = [np.frombuffer(raw, "<i4", 2, 4 + 8 * i) for i in range(15)]
planes = np.frombuffer(raw, np.dtype([("n", "<3f4"), ("d", "<f4"), ("t", "<i4")]), L[1][1] // 20, L[1][0])
clip = np.frombuffer(raw, np.dtype([("p", "<i4"), ("c", "<2i2")]), L[9][1] // 8, L[9][0])
models = np.frombuffer(raw, np.dtype([("lo", "<3f4"), ("hi", "<3f4"), ("o", "<3f4"), ("h", "<4i4"), ("v", "<i4"), ("f", "<2i4")]), L[14][1] // 64, L[14][0])
ents = [dict(re.findall(r'"([^"]*)" "([^"]*)"', e)) for e in raw[L[0][0]:L[0][0] + L[0][1]].decode("latin1").split("}")]


def solid(p, m=0):
    n = int(models[m]["h"][1])
    while n >= 0:
        q = planes[clip[n]["p"]]
        n = int(clip[n]["c"][0 if np.dot(q["n"], p) - q["d"] >= 0 else 1])
    return n == -2


walls = [(int(e["model"][1:]), np.array([float(v) for v in e.get("origin", "0 0 0").split()])) for e in ents if e.get("classname") in ("func_wall", "func_breakable") and e.get("model", "").startswith("*")]
hit = lambda p: solid(p) or any(solid(p - o, k) for k, o in walls)  # noqa: E731
bad = 0
known = json.loads((here / "meta.json").read_text()).get("ladders", []) if (here / "meta.json").exists() else []
ladders = [e for e in ents if e.get("classname") == "func_ladder"]
for e in ladders:
    m = models[int(e["model"][1:])]
    lo, hi = m["lo"], m["hi"]
    c = (lo + hi) / 2
    top = hi[2]
    best = None
    front = [q[4] for q in known if len(q) > 4 and math.dist(q[:2], c[:2]) < 24]                    # ladders of ships.ladder know which way they look
    for k in [front[0] / 22.5] if front else range(16):
        d = np.array((math.cos(k * math.pi / 8), math.sin(k * math.pi / 8)))
        r = min(((hi[i] - lo[i]) / 2 + 15) / abs(d[i]) for i in (0, 1) if abs(d[i]) > .01)
        x, y = c[0] + d[0] * r, c[1] + d[1] * r
        zs = np.arange(lo[2] + 40, top + 36, 4)
        stop = [z for z in zs if hit(np.array((x, y, z)))]
        if best is None or len(stop) < len(best[0]):
            best = (stop, k * 22.5)
    if best[0]:
        bad += 1
        print(f"ladder {[round(float(v)) for v in c]} top {top:.0f}: free side {best[1]:.0f} degrees, blocked with the feet at {[round(float(z)) - 36 for z in best[0]][::4]} (foot of the ladder {lo[2]:.0f})")
print(f"{name}: {len(ladders)} ladders, {bad} blocked")
