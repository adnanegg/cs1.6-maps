"""walks.py <map> [part of a name]: steers a real player through every doorway, window, ladder and flight of steps, and says which attempt did not arrive.

Doorways and windows come from build/meta.json ("gaps": name, box, floor heights on both sides, written by Town.finish).
<map>/walks.py may add UNIT, MID (plan position of the middle of the world) and
    TESTS = [(name, (x, y, z), [step, ...], (x, y, z))]      None in the goal = any; goal numbers are met within 40 units, a goal ("<", v) or (">", v) within its side
("land", x0, y0, x1, y1, z) instead of a goal: he must first come down inside this field at this height, without being hurt
steps: ("go", yaw, seconds) ("jump", yaw, seconds) running jump, crouched in the air; ("climb", yaw, seconds) ladder; ("wait", seconds)"""
import ast
import json
import math
import re
import runpy
import shutil
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import world

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[1]
MAP = sys.argv[1]
HIGH = Path(tempfile.gettempdir()) / f"{MAP}_high_{__import__('os').getpid()}.bsp"           # the tide in (lab/hightide.py), for tests whose name begins with "high "
f = lambda s: round(s * 60)  # noqa: E731


def script(tests):
    """The player's place is noted every tenth of a second: he has arrived when he passes the goal, however long he runs on afterwards.
    The last step therefore goes on a good while longer than written."""
    out = ["r_norefresh 1", "god"]                                                # one test must not leave the next one dead
    for i, (_, (x, y, z), steps, goal) in enumerate(tests):
        yaw = next((s[1] for s in steps if len(s) > 2), 0)
        hold = lambda sec: [q for _ in range(max(1, round(sec * 10))) for q in ("pause 5", f"where t{i}")]  # noqa: E731
        out += [f"body {x:.0f} {y:.0f} {z + 1:.0f} 0 {yaw}", "pause 10"]
        for k, s in enumerate(steps):
            if k == len(steps) - 1 or all(q[0] == "wait" for q in steps[k + 1:]):
                out += [f"where last{i}"]                       # only from here on does a passed goal count
            more = lambda sec: sec * 1.5 + .4 if k == len(steps) - 1 and goal != "away" else sec  # noqa: E731
            if s[0] == "wait":
                out += hold(s[1])
            elif s[0] in ("go", "swim", "climb"):
                out += [f"look {dict(go=0, climb=-55).get(s[0], s[-1])} {s[1]}", "+forward", *hold(more(s[2])), "-forward", "pause 6"]
            elif s[0] == "crawl":
                out += ["+duck", "pause 12", f"look 0 {s[1]}", "+forward", *hold(more(s[2])), "-forward", "-duck", "pause 12"]
            elif s[0] == "jump":
                out += [f"look 0 {s[1]}", "+forward", f"pause {f(s[3]) if len(s) > 3 else 2}", "+jump", "pause 5", "+duck", *hold(more(s[2])), "-jump", "-forward", "pause 4", "-duck", "pause 14"]
        out += ["pause 12", f"where t{i}", f"where end{i}"]
    return "\n".join(out) + "\n"


def waits(tests):
    """The script as drive.sh hands it to the engine."""
    return "".join("wait\n" * int(q[6:]) if q.startswith("pause") else q + "\nwait\n" for q in script(tests).splitlines())


def boxes(*kinds):
    b = (ROOT / MAP / "build" / f"{MAP}.bsp").read_bytes()
    at = lambda i: struct.unpack_from("<2i", b, 4 + 8 * i)  # noqa: E731
    out = []
    for e in re.findall(r"\{[^}]*\}", b[at(0)[0]:sum(at(0))].decode("latin1")):
        d = dict(re.findall(r'"([^"]*)" "([^"]*)"', e))
        if d.get("classname") in kinds and d.get("model", "")[:1] == "*":
            v = struct.unpack_from("<6f", b, at(14)[0] + 64 * int(d["model"][1:]))
            out.append((v[:3], v[3:]))
    return out


def run(tests, k):
    """[(test, None if he arrived, else where he ended)]"""
    tmp = Path(tempfile.mkdtemp())
    (tmp / "s.txt").write_text(script(tests))
    r = subprocess.run([str(LAB / "drive.sh"), MAP, str(tmp / "o.jpg"), str(tmp / "s.txt")], capture_output=True, text=True,
                       env={**__import__("os").environ, "LIM": "110", "FPS": "1000", "SIZE": "-width 320 -height 200", **({"BSP": str(HIGH)} if tests[0][0].startswith("high ") else {})})        # game time is fixed per frame: same walk, six times as fast
    shutil.rmtree(tmp, ignore_errors=True)
    way, last, end = {}, {}, {}
    for line in r.stdout.splitlines():
        if "WHERE" in line:
            p = line.split("WHERE", 1)[1].split()
            tag, i = re.match(r"([a-z]+)(\d+)", p[0]).groups()
            v = [float(v) for v in p[1:4]]
            if tag == "t":
                way.setdefault(int(i), []).append(v)
            elif tag == "last":
                last[int(i)] = len(way.get(int(i), ()))
            else:
                end[int(i)] = v
    return [(t, None if i in end and arrived(t, way[i][last.get(i, 0):], end[i]) else end.get(i, "no answer")) for i, t in enumerate(tests)]


def arrived(t, way, end):
    if t[3][0] == "land":                                        # where he first comes down after his highest point, and not from so high that it hurts (580 units a second = 210 units)
        _, x0, y0, x1, y1, z = t[3]
        k = max(range(len(way)), key=lambda i: way[i][2])
        p = next((q for w, q in zip(way[k + 1:], way[k + 2:]) if abs(q[2] - w[2]) < 1), end)
        return x0 < p[0] < x1 and y0 < p[1] < y1 and abs(p[2] - z) < 4 and way[k][2] - z < 180
    if t[3] == "away":
        return any(math.dist(t[1][:3], q[:3]) > 60 for q in way)
    if met(t[3], end):
        return True
    high = t[3][0] not in ("near", "way") and t[3][2] is not None             # a height counts when he stands or walks on it, not in the middle of a jump
    return any(met(t[3], q) and (not high or (met(t[3], w) and abs(q[2] - w[2]) < 1)) for q, w in zip(way, way[1:] + [end]))


def met(goal, p):
    if goal[0] == "way":
        (ax, ay, _), bx, by, bz = goal[4], *goal[1:4]            # 4/5 of the way, not far to the side
        L = math.dist((ax, ay), (bx, by))
        on, off = ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L, abs((p[0] - ax) * (by - ay) - (p[1] - ay) * (bx - ax)) / L
        return .8 * L < on < 2 * L and off < 45 and abs(p[2] - bz) < 90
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
                goal[axis] = (">" if s > 0 else "<", (cx, cy)[axis] + s * (half - 16))
                if z0 - a > 64:
                    continue                                    # too high to get in from here
                tests.append((f"{n} {'xy'[axis]}{'+-'[s < 0]} at {round(cx)} {round(cy)} {round(z0)}", (*p, a + (24 if a > z0 + 4 else 0)), [("go", yaw, (2 * half + 90) / 250 + .25)] if z0 - a < 20 else [("jump", yaw, (2 * half + 60) / (250 if half < 20 else 95) + .45)], goal))
    own = ROOT / MAP / "walks.py"
    if own.exists():
        q = runpy.run_path(str(own))
        u, (mx, my) = q.get("UNIT", 1), q.get("MID", (0, 0))
        side = lambda g, m: None if g is None else (g[0], g[1] * u - m) if isinstance(g, tuple) else g * u - m  # noqa: E731
        for n, (x, y, z), steps, g in q["TESTS"]:
            if g[0] == "land":
                tests.append((n, (x * u - mx, y * u - my, z), steps, ("land", g[1] * u - mx, g[2] * u - my, g[3] * u - mx, g[4] * u - my, g[5])))
                continue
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
    nav = ROOT / MAP / "build" / f"{MAP}.nav"
    if nav.exists() and nav.stat().st_size > 100:                # and every narrow way that the bots know, whoever built it
        own_way = boxes("func_ladder", "func_door", "func_door_rotating", "func_button", "func_rot_button", "func_train", "func_tracktrain", "func_plat")
        for a, b, low in world.tight(world.Bsp(ROOT / MAP / "build" / f"{MAP}.bsp"), nav):
            if any(all(lo[k] - 40 < p[k] < hi[k] + 40 for k in (0, 1)) and lo[2] - 4 < p[2] + 36 < hi[2] + 60 for lo, hi in own_way for p in (a, b)):
                continue                                         # what climbs, moves or opens has tests of its own
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360
            tests.append((f"way {round(a[0])} {round(a[1])} {round(a[2])} to {round(b[0])} {round(b[1])}", a, [("crawl" if low else "go", yaw, math.dist(a[:2], b[:2]) / (80 if low else 250) + .2)], ("way", *b, a)))
    checks = ROOT / MAP / "build" / "checks.txt"
    for line in (checks.read_text().splitlines() if checks.exists() else ()):
        if "no way out: [(" in line and "spots" not in line:    # corners that the checker calls traps: does a player get out by running and jumping about?
            for x, y, z in ast.literal_eval(line.split(": ", 1)[1]):
                tests.append((f"trap {x} {y} {z}", (x, y, z), [("jump", a, .5, .3) for a in (0, 90, 180, 270)], "away"))
    if len(sys.argv) > 2:
        tests = [t for t in tests if sys.argv[2] in t[0]]
    names = {t[0] for t in tests}

    def parts(tests):
        tests = sorted(tests, key=lambda t: t[0].startswith("high "))
        groups = [[]]
        for t in tests:                                          # as many as fit: the engine's command buffer holds 32768 bytes, more is lost without a word
            if len(waits(groups[-1] + [t])) > 26000 or (groups[-1] and groups[-1][-1][0].startswith("high ") != t[0].startswith("high ")):
                groups.append([])
            groups[-1].append(t)
        return groups if groups[0] else []

    if any(t[0].startswith("high ") for t in tests):
        subprocess.run([sys.executable, str(LAB / "hightide.py"), str(ROOT / MAP / "build" / f"{MAP}.bsp"), str(HIGH)], check=True)
    with ThreadPoolExecutor(3) as ex:
        go = lambda tests: [(t, q) for res in ex.map(run, parts(tests), range(999)) for t, q in res if q]  # noqa: E731
        bad = go(tests)
        left = go([t for t, _ in bad][::-1])                     # once more, in another order
    HIGH.unlink(missing_ok=True)
    for t, _ in bad:
        if t[0] not in [q[0][0] for q in left]:
            print("only at the second try:", t[0])
    weak = boxes("func_breakable")
    shut = [(t, q) for t, q in left if q != "no answer" and any(all(a - 40 < v < b + 40 for v, a, b in zip(q, lo, hi)) for lo, hi in weak)]
    for t, _ in shut:
        print("closed until it is shot:", t[0], [round(v) for v in _])
    left = [q for q in left if q not in shut]
    lost, gone = {t[0] for t, _ in left}, []
    for t, q in left:                                            # an opening at the end of a wall is noted for both directions; along the wall there is no way, and none is needed
        m = re.match(r"(.*) ([xy])[+-] at (.*)", t[0])
        if m and q != "no answer" and math.dist(q[:2], t[1][:2]) < 3 and all(f"{m[1]} {'yx'[m[2] == 'y']}{s} at {m[3]}" in names - lost for s in "+-"):
            gone.append((t, q))
    left = [q for q in left if q not in gone]
    known = [p for k, n, p in world.explained(MAP) if k == "walk"]
    for t, q in left:
        if any(world.same(p, t[1], 12) for p in known):
            print("looked at before:", t[0])
    left = [(t, q) for t, q in left if not any(world.same(p, t[1], 12) for p in known)]
    for t, q in left:
        print("FAIL", t[0], "from", [round(v) for v in t[1]], "ended at", q, "goal", t[3])
    print(f"{len(tests)} walks, {len(left)} did not arrive")


if __name__ == "__main__":
    main()
