"""Does W take a player down every ladder? python3 maplib/lab/descend.py <map>
From each side of its top where one can stand, a real player walks at the ladder with W held, looking down. Good: he arrives below without harm. Stuck: something unseen holds him up. Fell: he missed the ladder and it hurt.
Uses the reading of the compiled map in ladders.py; also writes <map>/build/descend.json."""
import contextlib, io, json, math, pathlib, re, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import world
LAB = pathlib.Path(__file__).resolve().parent
name = sys.argv[1]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(str(LAB / "ladders.py"))
hit, models, ladders = G["hit"], G["models"], G["ladders"]
tests = []
for i, e in enumerate(ladders):
    m = models[int(e["model"][1:])]
    lo, hi = np.array(m["lo"], float), np.array(m["hi"], float)
    c, top = (lo + hi) / 2, hi[2]
    for k in range(8):
        d = np.array((math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)))
        r = min(((hi[a] - lo[a]) / 2) / abs(d[a]) for a in (0, 1) if abs(d[a]) > .01) + 16
        for far in (60, 36):
            x, y = c[:2] + d * (r + far)
            z = next((z for z in np.arange(top + 60, top - 70, -2) if not hit(np.array((x, y, z + 37))) and hit(np.array((x, y, z + 34)))), None)
            if z is not None and all(not hit(np.array((*(c[:2] + d * (r + t)), z + 37 + 18))) for t in range(8, far, 8)):
                tests.append((i, (round(x), round(y), z + 2), round(math.degrees(math.atan2(-d[1], -d[0]))) % 360, lo[2], top))
                break


def run(part):
    out = ["r_norefresh 1"]
    for n, (_, p, yaw, lo, top) in part:
        out += [f"body {p[0]} {p[1]} {p[2]} 0 {yaw}", "pause 16", f"look 60 {yaw}", f"where a{n}", "+forward", "pause 40", f"where b{n}", f"pause {int((top - lo) / 90 * 60) + 40}", f"where c{n}", "-forward", "pause 30", f"where d{n}"]
    t = pathlib.Path(tempfile.mkdtemp())
    (t / "s").write_text("\n".join(out) + "\n")
    r = subprocess.run([str(LAB / "drive.sh"), name, str(t / "o.jpg"), str(t / "s")], capture_output=True, text=True, env={**__import__("os").environ, "LIM": "100", "FPS": "1000", "SIZE": "-width 320 -height 200"})
    return {q[1]: (float(q[2]), float(q[3]), float(q[4]), float(q[5])) for q in re.finditer(r"WHERE (\w+) (\S+) (\S+) (\S+) hp (\S+)", r.stdout)}


T = list(enumerate(tests))
W = {}
with ThreadPoolExecutor(int(__import__("os").environ.get("POOL", 3))) as pool:
    for g in pool.map(run, [T[k:k + 14] for k in range(0, len(T), 14)]):
        W.update(g)
rows, by = [], {}
for n, (i, p, yaw, lo, top) in T:
    q = [W.get(f"{t}{n}") for t in "abcd"]
    if None in q:
        s = "no answer"
    else:
        low, hurt = min(v[2] for v in q[1:]), q[0][3] - q[3][3]
        s = "fell, -%d" % hurt if low < top - 60 and hurt > 4 else "good" if low < lo + 60 or low < top - min(70, (top - lo) * .5) else "walks past" if math.dist(q[2][:2], p[:2]) > 170 else f"stuck at {q[2][:3]}"
    by.setdefault(i, []).append((yaw, s))
    rows.append((i, p, yaw, s))
json.dump(rows, open(LAB.parents[1] / name / "build" / "descend.json", "w"), default=float)
bad = 0
for i, e in enumerate(ladders):
    m = models[int(e["model"][1:])]
    r = by.get(i, [])
    if all(s in ("good", "walks past") for _, s in r) and r:
        continue
    if any(k == "ladder" and world.same(q, (m["lo"] + m["hi"]) / 2, 12) for k, _, q in world.explained(name)):
        continue
    bad += not any(s == "good" for _, s in r)
    print(f"ladder {[round(float(v)) for v in (m['lo'] + m['hi']) / 2]} from {m['lo'][2]:.0f} to {m['hi'][2]:.0f}:", "; ".join(f"walking {y}: {s}" for y, s in r) or "no place to stand at its top")
print(f"{name}: {len(ladders)} ladders, {bad} that W does not take you down from any side")
