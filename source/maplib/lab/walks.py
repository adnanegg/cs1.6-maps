"""walks.py <map> [part of a name]: steers a real player through every doorway, window, ladder and flight of steps, and says which attempt did not arrive.

Doorways and windows come from build/meta.json ("gaps": name, box, floor heights on both sides, written by Town.finish).
<map>/walks.py may add UNIT, MID (plan position of the middle of the world) and
    TESTS = [(name, (x, y, z), [step, ...], (x, y, z))]      None in the goal = any; goal numbers are met within 40 units, a goal ("<", v) or (">", v) within its side
steps: ("go", yaw, seconds) ("jump", yaw, seconds) running jump, crouched in the air; ("climb", yaw, seconds) ladder; ("wait", seconds)"""
import json
import math
import runpy
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[1]
MAP = sys.argv[1]
f = lambda s: round(s * 60)  # noqa: E731


def script(tests):
    out = []
    for i, (_, (x, y, z), steps, _) in enumerate(tests):
        yaw = next((s[1] for s in steps if len(s) > 2), 0)
        out += [f"body {x:.0f} {y:.0f} {z + 1:.0f} 0 {yaw}", "pause 10"]
        for s in steps:
            if s[0] == "wait":
                out += [f"pause {f(s[1])}"]
            elif s[0] == "go":
                out += [f"look 0 {s[1]}", "+forward", f"pause {f(s[2])}", "-forward", "pause 6"]
            elif s[0] == "climb":
                out += [f"look -55 {s[1]}", "+forward", f"pause {f(s[2])}", "-forward", "pause 6"]
            elif s[0] == "jump":
                out += [f"look 0 {s[1]}", "+forward", f"pause {f(s[3]) if len(s) > 3 else 2}", "+jump", "pause 5", "+duck", f"pause {f(s[2])}", "-jump", "-forward", "pause 4", "-duck", "pause 14"]
        out += ["pause 12", f"where t{i}"]
    return "\n".join(out) + "\n"


def run(tests, k):
    tmp = Path(tempfile.mkdtemp())
    (tmp / "s.txt").write_text(script(tests))
    r = subprocess.run([str(LAB / "drive.sh"), MAP, str(tmp / "o.jpg"), str(tmp / "s.txt")], capture_output=True, text=True, env={**__import__("os").environ, "LIM": "110"})
    got = {}
    for line in r.stdout.splitlines():
        if "WHERE" in line:
            p = line.split("WHERE", 1)[1].split()
            got[p[0]] = [float(v) for v in p[1:4]]
    return [(t, got.get(f"t{i}")) for i, t in enumerate(tests)]


def met(goal, p):
    for g, v in zip(goal, p):
        if g is None:
            continue
        if isinstance(g, tuple):
            if (v < g[1]) != (g[0] == "<"):
                return False
        elif abs(g - v) > 40:
            return False
    return True


def main():
    meta = json.loads((ROOT / MAP / "build" / "meta.json").read_text())
    tests = []
    for n, (x0, y0, z0, x1, y1, _), sides in meta.get("gaps", ()):
        for axis, za, zb in sides:                               # both ways
            cx, cy, half = (x0 + x1) / 2, (y0 + y1) / 2, ((x1 - x0) if axis == 0 else (y1 - y0)) / 2
            for s, a, b in ((1, za, zb), (-1, zb, za)):
                yaw = (0 if s > 0 else 180) if axis == 0 else (90 if s > 0 else 270)
                p = [cx, cy]
                p[axis] -= s * (half + (30 if z0 - a < 20 else 34))
                goal = [None, None, None]
                goal[axis] = (">" if s > 0 else "<", (cx, cy)[axis] + s * (half - 14))
                if z0 - a > 64:
                    continue                                    # too high to get in from here
                tests.append((f"{n} {'xy'[axis]}{'+-'[s < 0]} at {round(cx)} {round(cy)} {round(z0)}", (*p, a), [("go", yaw, (2 * half + 90) / 250 + .25)] if z0 - a < 20 else [("jump", yaw, (2 * half + 60) / (250 if half < 20 else 95) + .45)], goal))
    own = ROOT / MAP / "walks.py"
    if own.exists():
        q = runpy.run_path(str(own))
        u, (mx, my) = q.get("UNIT", 1), q.get("MID", (0, 0))
        side = lambda g, m: None if g is None else (g[0], g[1] * u - m) if isinstance(g, tuple) else g * u - m  # noqa: E731
        for n, (x, y, z), steps, g in q["TESTS"]:
            tests.append((n, (x * u - mx, y * u - my, z), steps, (side(g[0], mx), side(g[1], my), g[2])))
    if len(sys.argv) > 2:
        tests = [t for t in tests if sys.argv[2] in t[0]]
    dur = lambda t: 1.0 + sum(s[-1] if s[0] != "jump" else s[2] + 1 for s in t[2])  # noqa: E731
    groups, cur, tot = [], [], 0
    for t in tests:
        cur.append(t)
        tot += dur(t)
        if tot > 42:
            groups.append(cur)
            cur, tot = [], 0
    groups += [cur] if cur else []
    bad = 0
    with ThreadPoolExecutor(2) as ex:
        for res in ex.map(run, groups, range(len(groups))):
            for (n, p, _, g), q in res:
                if q is None or not met(g, q):
                    bad += 1
                    print("FAIL", n, "from", [round(v) for v in p], "ended at", q and [round(v) for v in q], "goal", g)
    print(f"{len(tests)} walks, {bad} did not arrive")


if __name__ == "__main__":
    main()
