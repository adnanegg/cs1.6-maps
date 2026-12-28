"""Checks, renders and the floor plan picture of a big.py map. bigcheck.py <map folder> [render]"""
import json
import math
import sys
import time
from multiprocessing import get_context
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import bspcheck
from bspcheck import Bsp
from checks import Checker, vec

STATE = {}


class Near(Bsp):
    """Bsp that only walks the columns inside the plan's rooms."""
    def column(self, x, y, lo, hi, hull):
        return super().column(x, y, lo, hi, hull) if self.inside(x, y) else []

    def inside(self, x, y):
        return (x, y) in self.cells

    def rooms(self, zones, lo):
        self.cells = set()
        x0, y0 = int(lo[0]) + 8, int(lo[1]) + 8
        for q in zones:
            for x in range(x0 + math.ceil((q[0] - x0) / 16) * 16, q[2], 16):
                for y in range(y0 + math.ceil((q[1] - y0) / 16) * 16, q[3], 16):
                    self.cells.add((x, y))


def _draw(v):
    name, eye, yaw, pitch = v
    return name, *STATE["b"].render(eye, yaw, pitch)


def best_yaw(b, eye):
    """The direction with the most to see."""
    ds = []
    for a in range(0, 360, 15):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
        pts = np.array(eye) + d * np.arange(16, 1600, 16)[:, None]
        hit = np.flatnonzero(b.solid(pts))
        ds.append(hit[0] if len(hit) else 100)
    ds = np.array(ds, float)
    return 15 * int(np.argmax(sum(np.roll(np.minimum(ds, 70), k) for k in (-2, -1, 0, 1, 2))))


def plan(graph, meta, seen, path):
    xs = [n[0] for n in graph]
    ys = [n[1] for n in graph]
    x0, y1, s = min(xs), max(ys), 12
    img = Image.new("RGB", ((max(xs) - x0) // s + 40, (y1 - min(ys)) // s + 40), (24, 26, 32))
    d = ImageDraw.Draw(img)
    zs = [n[2] for n in seen["T"]]
    lo, hi = min(zs), max(zs) + 1
    for n in sorted(seen["T"], key=lambda n: n[2]):
        t = (n[2] - lo) / max(hi - lo, 160)
        x, y = (n[0] - x0) // s + 20, (y1 - n[1]) // s + 20
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(int(90 + 150 * t), int(120 + 80 * t), int(150 - 60 * t)))

    def dot(p, text, c):
        x, y = (p[0] - x0) // s + 20, (y1 - p[1]) // s + 20
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=c)
        d.text((x, y), text, fill="white", anchor="mm")
    for k, v in meta["starts"].items():
        dot(v, k, (200, 120, 30) if k == "T" else (40, 90, 200))
    for k, v in meta["sites"].items():
        dot(v["spot"], k, (200, 30, 40))
    for h in meta["hostages"]:
        dot(h, "h", (150, 50, 160))
    for h in meta["rescue"]:
        dot(h, "R", (30, 140, 60))
    img.save(path)


def main(folder):
    build = Path(folder).resolve() / "build"
    meta = json.loads((build / "meta.json").read_text())
    name, tic = meta["name"], time.time()
    b = Near(build / f"{name}.bsp")
    b.sky = tuple(meta["sky"])
    if "render" in sys.argv:
        views = [tuple(v) for v in meta["views"]]
        have = {v[0] for v in views}
        spots = {**{f"site {k}": v["spot"] for k, v in meta["sites"].items()}, **meta["starts"], **meta["places"]}
        for k, p in spots.items():
            if k not in have:
                eye = (p[0], p[1], p[2] + 90)
                yaw = best_yaw(b, eye)
                views.append((k, eye, yaw, -8))
        views = views[:12]
        STATE.update(b=b)
        with get_context("fork").Pool(2) as pool:
            shots = pool.map(_draw, views)
        sheet = Image.new("RGB", (1500, 320 * ((len(shots) + 2) // 3)))
        d = ImageDraw.Draw(sheet)
        for i, (n, img, _) in enumerate(shots):
            sheet.paste(img.resize((500, 312)), (i % 3 * 500, i // 3 * 320))
            d.text((i % 3 * 500 + 6, i // 3 * 320 + 4), n, fill="yellow")
        sheet.save(build / "views.png")
        print("views with holes:", {n: h for n, _, h in shots if h} or "none")
        return False
    c = Checker(b, build, name)
    c.links()
    c.places()
    if b.of("ambient_generic"):
        c.sounds()
    lo, hi = b.models[0][:3], b.models[0][3:6]
    b.rooms(meta["zones"], lo)
    for q in meta.get("core", ()):                      # inside of hills
        b.cells -= {(x, y) for x in range(q[0], q[2]) if (x - int(lo[0]) - 8) % 16 == 0 for y in range(q[1], q[3]) if (y - int(lo[1]) - 8) % 16 == 0}
    full = b.routes(lo, hi, max_drop=600)
    shut = meta["shut"]

    def blocked(n):
        return any(q[0] <= n[0] <= q[2] and q[1] <= n[1] <= q[3] and q[4] <= n[2] <= q[5] for q in shut)
    normal = {n: [e for e in out if e[0][2] - n[2] >= -260] for n, out in full.items()}
    closed = {n: [e for e in out if not blocked(e[0])] for n, out in normal.items() if not blocked(n)}
    c.graph = normal

    def node(g, p):
        n = min(g, key=lambda n: abs(n[0] - p[0]) + abs(n[1] - p[1]) + 2 * abs(n[2] - p[2]))
        c.need(max(abs(n[i] - p[i]) for i in range(3)) < 150, f"nothing to stand on at {p}, nearest {n}")
        return n
    for cls in ("info_player_deathmatch", "info_player_start"):
        for e in b.of(cls):
            c.need(b.contents(vec(e), 1) == -1, f"{cls} stuck at {e['origin']}")
    start = {k: node(closed, p) for k, p in meta["starts"].items()}
    seen = {k: b.times(closed, v) for k, v in start.items()}
    wide = {k: b.times(normal, v) for k, v in start.items()}
    c.seen = {k: dict(v) for k, v in wide.items()}
    spots = {**{f"SITE {k}": v["spot"] for k, v in meta["sites"].items()}, **meta["places"]}
    print(f"{'seconds, doors shut / open':28}   T           CT")
    for k, p in spots.items():
        n = node(normal, p)
        row = [(seen[t].get(n), wide[t].get(n)) for t in ("T", "CT")]
        print(f"{k:28}" + "".join("{:>6} /{:>5}".format(*(f"{v:.1f}" if v is not None else "-" for v in r)) for r in row))
        c.need(all(r[1] is not None for r in row), f"unreachable: {k}")
        if k.startswith("SITE"):
            c.need(all(r[0] is not None for r in row), f"{k} depends on a door")
    for k, v in meta["sites"].items():
        n = node(normal, v["spot"])
        if n in seen["T"] and n in seen["CT"]:
            lead = seen["T"][n] - seen["CT"][n]
            a, z = v["lead"] or meta["lead"]
            c.need(a <= lead <= z, f"CT lead at {k} is {lead:.1f} s, wanted {a} to {z}")
    # CTs must be able to change sites in reasonable time, but never straight across.
    marks = sorted(meta["sites"].items())
    for i, (k, v) in enumerate(marks):
        for j, u in marks[i + 1:]:
            p, q = node(closed, v["spot"]), node(closed, u["spot"])
            sec = b.times(closed, p).get(q)
            line = math.dist(p[:2], q[:2]) / 250
            pts = np.linspace((p[0], p[1], p[2] + 56), (q[0], q[1], q[2] + 56), max(2, int(line * 16)))
            clear = not b.solid(pts).any()
            print(f"from {k} to {j}: {sec or 0:.1f} s, straight line {line:.1f} s{', IN SIGHT' if clear else ''}")
            c.need(sec and sec <= meta.get("rotate", 30), f"rotation {k} to {j} is too long or needs a door")
            c.need(not clear and sec and (sec >= 1.08 * line and sec >= 7 or meta.get("near")), f"{k} to {j} is a straight path")
    back = b.times(b.reverse(full), start["T"])
    traps = [n for n in wide["T"] if n not in back and n[2] > meta.get('water', -9999) - 20 and not any(abs(n[0] - x) < r and abs(n[1] - y) < r for x, y, r in meta["pads"])]
    from collections import Counter
    if traps:
        print("  no way out:", traps[::max(1, len(traps) // 12)])
    c.need(len(traps) < meta.get("tight", 3), f"{len(traps)} spots with no way out: {Counter((n[0] // 128 * 128, n[1] // 128 * 128, n[2]) for n in traps).most_common(6)}")
    near = list(wide["T"])
    arr = np.array(near, float)
    for e in b.of("func_button"):
        if int(e.get("health", 0)):
            continue
        blo, bhi = (np.array(v) for v in b.bounds(e))
        mid = arr + (0, 0, 36)
        dist = np.sqrt((np.maximum(0, np.maximum(blo - mid, mid - bhi)) ** 2).sum(1)).min()
        c.need(dist <= 56, f"button for {e['target']} is {dist:.0f} away")
    # Hostages cannot climb ladders or jump.
    if meta["hostages"]:
        ladders = [b.bounds(e) for e in b.of("func_ladder")]
        walk = {n: [e for e in out if -80 <= e[0][2] - n[2] <= 18] for n, out in closed.items()}
        for h in meta["hostages"]:
            # The engine puts the 32 wide player box over a 20 wide hostage 6 units off centre.
            c.need(all(b.contents((h[0] + 6 + i, h[1] + 6 + j, h[2] + 36 + k), 1) == -1 for i in (-4, 0, 4) for j in (-4, 0, 4) for k in (1, 6)),
                   f"hostage at {h} spawns inside something")
            n = node(closed, h)
            way = b.times(walk, n)
            t = [way.get(node(closed, r)) for r in meta["rescue"]]
            c.need(any(v is not None for v in t), f"hostage at {h} cannot walk to the rescue zone")
            if any(v is not None for v in t):
                ct, tt = seen["CT"].get(n), seen["T"].get(n)
                print(f"  hostage: T {tt:.1f} s, CT {ct:.1f} s, walk to rescue {min(v for v in t if v is not None):.1f} s")
        c.need(b.of("func_hostage_rescue"), "no rescue zone")
    # Sight.
    c.water = meta.get("water", -9999)
    first = c.sight(spacing=128, longest=meta.get("allowed", meta["longest"]))
    c.need(first >= meta["contact"], f"the teams meet after {first:.1f} s")
    rnd = np.random.default_rng(1)
    pick = [near[i] for i in rnd.choice(len(near), min(260, len(near)), replace=False)]
    load = sorted((b.drawn((n[0], n[1], n[2] + 60)), n) for n in pick)
    if c.water > -9999:                                                       # divers are few and look at little: they get their own limit
        deep = [q for q in load if q[1][2] + 60 < c.water]
        load = [q for q in load if q[1][2] + 60 >= c.water]
        if deep:
            print(f"polygons for divers: typical {deep[len(deep) // 2][0]}, worst {deep[-1]}")
            c.need(deep[-1][0] <= meta["budget"] * 2, "too many polygons under water")
    print(f"polygons: typical {load[len(load) // 2][0]}, 90% under {load[len(load) * 9 // 10][0]}, worst {load[-1]}")
    c.need(load[len(load) * 9 // 10][0] <= meta["budget"] and load[-1][0] <= meta["budget"] * 1.4, f"over the budget of {meta['budget']} polygons")
    styled = sum(any(s not in (0, 255) for s in f[5:9]) for f in b.faces)
    c.need(not styled or meta["flicker"], f"{styled} faces have switched light")
    plan(normal, meta, wide, build / "plan.png")
    size = [hi[i] - lo[i] for i in range(2)]
    print(f"size {size[0]:.0f} x {size[1]:.0f}, floor {len(set((n[0], n[1], n[2]) for n in wide['T'])) * 256 / 1e6:.1f} M units², {len(b.faces)} faces, checked in {time.time() - tic:.0f} s")
    return c.report()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
