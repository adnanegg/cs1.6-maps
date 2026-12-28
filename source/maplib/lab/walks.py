"""walks.py <map> [part of a name]: steers a real player through every doorway, window, ladder and flight of steps, and says which attempt did not arrive.

Doorways and windows come from build/meta.json ("gaps": name, box, floor heights on both sides, written by Town.finish).
<map>/walks.py may add UNIT, MID (plan position of the middle of the world) and
    TESTS = [(name, (x, y, z), [step, ...], (x, y, z))]      None in the goal = any; goal numbers are met within 40 units, a goal ("<", v) or (">", v) within its side
steps: ("go", yaw, seconds) ("jump", yaw, seconds) running jump, crouched in the air; ("climb", yaw, seconds) ladder; ("wait", seconds)"""
import ast
import json
import math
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
    for i, (_, (x, y, z), steps, goal) in enumerate(tests):
        yaw = next((s[1] for s in steps if len(s) > 2), 0)
        out += [f"body {x:.0f} {y:.0f} {z + 1:.0f} 0 {yaw}", "pause 10"]
        for s in steps:
            if s[0] == "wait":
                out += [f"pause {f(s[1])}"]
            elif s[0] == "go" and goal[0] == "near":             # a player on a busy machine runs too far: look where he passes
                out += [f"look 0 {s[1]}", "+forward", *[q for _ in range(int(f(s[2]) / 6) + 1) for q in ("pause 6", f"where t{i}")], "-forward", "pause 6"]
            elif s[0] == "go":
                out += [f"look 0 {s[1]}", "+forward", f"pause {f(s[2])}", "-forward", "pause 6"]
            elif s[0] == "swim":                                # yaw, seconds, pitch (down is positive)
                out += [f"look {s[3]} {s[1]}", "+forward", f"pause {f(s[2])}", "-forward", "pause 6"]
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
            k = int(p[0][1:])
            v = [float(v) for v in p[1:4]]
            if tests[k][3][0] == "near" and p[0] in got and met(tests[k][3], got[p[0]]):
                continue
            got[p[0]] = v
    return [(t, got.get(f"t{i}")) for i, t in enumerate(tests)]


def met(goal, p):
    if goal[0] == "near":
        return math.dist(goal[1:3], p[:2]) < 90 and abs(p[2] - goal[3]) < 60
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
                tests.append((f"{n} {'xy'[axis]}{'+-'[s < 0]} at {round(cx)} {round(cy)} {round(z0)}", (*p, a + (24 if a > z0 + 4 else 0)), [("go", yaw, (2 * half + 90) / 250 + .25)] if z0 - a < 20 else [("jump", yaw, (2 * half + 60) / (250 if half < 20 else 95) + .45)], goal))
    own = ROOT / MAP / "walks.py"
    if own.exists():
        q = runpy.run_path(str(own))
        u, (mx, my) = q.get("UNIT", 1), q.get("MID", (0, 0))
        side = lambda g, m: None if g is None else (g[0], g[1] * u - m) if isinstance(g, tuple) else g * u - m  # noqa: E731
        for n, (x, y, z), steps, g in q["TESTS"]:
            tests.append((n, (x * u - mx, y * u - my, z), steps, (side(g[0], mx), side(g[1], my), g[2])))
    for x, y, z0, z1, yaw in meta.get("ladders", ()):            # from its foot, or swimming when that is under water, to the top
        a = math.radians(yaw)
        z = max(z0, min(z1 - 110, meta.get("water", -9999) - 50)) if z0 < meta.get("water", -9999) - 60 else z0
        tests.append((f"ladder at {round(x)} {round(y)} up to {z1}", (x + 34 * math.cos(a), y + 34 * math.sin(a), z), [("climb", (yaw + 180) % 360, .5 + (z1 - z) / 250)], (None, None, (">", z1 - 8))))
    for n, (a, b) in enumerate(meta.get("boards", ())):          # boardwalks, leg by leg and a step beyond their ends
        for a, b in ((a, b), (b, a)):
            L, yaw = math.dist(a[:2], b[:2]), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360
            c = [q + (r - q) * 50 / L for q, r in zip(a[:2], b[:2])]
            e = [r + (r - q) * 40 / L for q, r in zip(a[:2], b[:2])]
            tests.append((f"boards {n} to {round(b[0])} {round(b[1])} {b[2]}", (*c, a[2] + max(6, (b[2] - a[2]) * 60 / L + 3)), [("go", round(yaw, 1), max(.2, (L - 50 + 20) / 250 + .05))], ("near", *e, b[2])))
    checks = ROOT / MAP / "build" / "checks.txt"
    for line in (checks.read_text().splitlines() if checks.exists() else ()):
        if "no way out: [(" in line and "spots" not in line:    # corners that the checker calls traps: does a player get out by running and jumping about?
            for x, y, z in ast.literal_eval(line.split(": ", 1)[1]):
                tests.append((f"trap {x} {y} {z}", (x, y, z), [("jump", a, .5, .3) for a in (0, 90, 180, 270)], "away"))
    if len(sys.argv) > 2:
        tests = [t for t in tests if sys.argv[2] in t[0]]
    dur = lambda t: 1.0 + sum({"jump": lambda: s[2] + 1, "wait": lambda: s[1]}.get(s[0], lambda: s[2])() for s in t[2])  # noqa: E731
    groups, cur, tot = [], [], 0
    for t in tests:
        cur.append(t)
        tot += dur(t)
        if tot > 42:
            groups.append(cur)
            cur, tot = [], 0
    groups += [cur] if cur else []
    miss = lambda res: [(t, q) for t, q in res if q is None or not (math.dist(t[1][:3], q[:3]) > 60 if t[3] == "away" else met(t[3], q))]  # noqa: E731
    with ThreadPoolExecutor(2) as ex:
        bad = [m for res in ex.map(run, groups, range(len(groups))) for m in miss(res)]
    left = []
    for i, (t, q) in enumerate(bad):                             # two games at once stutter: whoever failed gets two more tries alone
        for k in range(2):
            again = miss(run([t], 100 + 2 * i + k))
            if not again:
                print("only at the second try:", t[0])
                break
        else:
            left.append(t)
            q = again[0][1]
            print("FAIL", t[0], "from", [round(v) for v in t[1]], "ended at", q and [round(v) for v in q], "goal", t[3])
    print(f"{len(tests)} walks, {len(left)} did not arrive")


if __name__ == "__main__":
    main()
