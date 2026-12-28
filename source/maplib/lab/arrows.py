"""arrows.py <map>: follows the shortest walk from every street plate and compares its first 150 to 650 units with the arrow. Prints the plates that mislead.
Reads build/meta.json: "plates" (written by streets.Dress.sign) and "lead" {second line of a plate: name of a place}; plates with a site letter lead to that site."""
import heapq  # noqa: F401
import json
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bigcheck import Near  # noqa: E402

M = Path(sys.argv[1])
b, meta = Near(M / "build" / f"{M.name}.bsp"), json.loads((M / "build" / "meta.json").read_text())
b.sky = tuple(meta["sky"])
lo, hi = b.models[0][:3], b.models[0][3:6]
b.rooms(meta["zones"], lo)
g = {n: [e for e in o if e[0][2] - n[2] >= -260] for n, o in b.routes(lo, hi, max_drop=600).items()}
near = lambda p: min(g, key=lambda n: abs(n[0] - p[0]) + abs(n[1] - p[1]) + 2 * abs(n[2] - p[2]))  # noqa: E731
rev, D, bad, count = b.reverse(g), {}, 0, 0
for rows, x, y, deg, z in meta.get("plates", ()):
    st = min((n for n in g if math.dist(n[:2], (x, y)) < 40), key=lambda n: abs(n[2] - (z - 90)))
    for _, low, letter, arrow in rows:
        goal = meta["sites"][letter]["spot"] if letter else {**meta["places"], **meta["starts"]}[meta["lead"][low]]
        if low not in D:
            D[low] = b.times(rev, near(goal))
        d, n, walked, turns = D[low], st, 0, {}
        while n in d and d[n] > 0 and walked < 700:
            k = min((e for e in g[n] if e[0] in d), key=lambda e: e[1] + d[e[0]])[0]
            walked += math.dist(k[:2], n[:2])
            n = k
            for q in (150, 300, 450, 650):
                if walked >= q and q not in turns:
                    turns[q] = (round(math.degrees(math.atan2(n[1] - st[1], n[0] - st[0])) - deg + 180) % 360) - 180
        count += 1
        ok = [abs(v) <= 60 if arrow == 2 else 20 <= v if arrow == -1 else v <= -20 for v in turns.values()]
        if not ok or sum(ok) * 2 < len(ok):
            bad += 1
            print(f"CHECK {low} at {(x, y)}, seen towards {deg}: arrow {({-1: 'left (+)', 1: 'right (-)', 2: 'ahead (0)'})[arrow]}, the way goes {turns}, {d.get(st, -1):.1f} s")
print(f"{count} arrows, {bad} to look at")
