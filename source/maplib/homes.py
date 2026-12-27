"""Real houses and flats: hall, stairs, two or three floors, furnished rooms, windows, balconies and several street doors.

home(w, x0, y0, x1, y1, ...) builds one in the solid ground between the streets (inside measure, in cells).
fill(w, n) finds room for n of them by itself, best where a house can join two streets.
"""
import random
import numpy as np

FH, RH, WALL = 128, 114, .2            # floor to floor, room height, wall (cells)
PAPER = {"warm": (((226, 200, 160), (150, 90, 60), (200, 120, 80)), ((196, 120, 96), (110, 60, 50), (240, 210, 170)), ((214, 190, 130), (120, 90, 50), (90, 110, 80))),
         "cool": (((170, 196, 210), (70, 96, 120), (230, 230, 230)), ((150, 176, 160), (60, 90, 80), (220, 210, 170)), ((190, 180, 206), (90, 80, 120), (230, 220, 240))),
         "poor": (((176, 170, 150), (110, 104, 90), (140, 130, 110)), ((160, 150, 160), (90, 84, 94), (130, 120, 130)), ((166, 176, 160), (90, 100, 84), (150, 150, 120))),
         "wood": ()}


def kinds(w, style):
    if "hall0" in w.kinds:
        return
    p = PAPER[style]
    boards = (124, 84, 52) if style != "poor" else (110, 96, 80)
    for i in range(3):
        wall = ("wall", *p[i]) if p else ("plank", ((156, 108, 66), (134, 92, 58), (170, 124, 80))[i])
        w.kinds[f"hall{i}"] = (wall, ("plank", tuple(int(v * (1 - .1 * i)) for v in boards)), (188, 180, 164) if p else (110, 78, 50))
    w.kinds["kit"] = (("tile", (226, 226, 216), (120, 150, 160)), ("tile", (206, 200, 186), (90, 100, 110)), (200, 196, 186))
    w.kinds["bath"] = (("tile", (180, 214, 220), (230, 236, 236)), ("tile", (230, 232, 230), (110, 160, 170)), (210, 214, 214))


def split(a, b, rnd, lo=3.6, hi=5.8):
    """Cut a length into rooms with walls between them."""
    n = max(1, round((b - a) / 4.8))
    while n > 1 and (b - a - WALL * (n - 1)) / n < lo:
        n -= 1
    cuts, size = [a], (b - a + WALL) / n
    for i in range(1, n):
        cuts.append(round((a + size * i + rnd.uniform(-.5, .5)) * 5) / 5)
    return [(c, (cuts[i + 1] - WALL) if i + 1 < n else b) for i, c in enumerate(cuts)]


class Home:
    def __init__(self, w, x0, y0, x1, y1, z=0, floors=2, seed=1, style="warm"):
        self.w, self.z, self.rnd, self.floors = w, z, random.Random(seed), floors
        self.r = (x0, y0, x1, y1)
        self.flip = y1 - y0 > x1 - x0                # the hall follows the long side
        self.rooms = []                              # per floor: (rect, kind, name)
        self.taken = []                              # door and window spots, no furniture there
        kinds(w, style)
        self.build()

    def cell(self, a0, b0, a1, b1):
        """Hall coordinates (a along, b across) to the map."""
        return (b0, a0, b1, a1) if self.flip else (a0, b0, a1, b1)

    def opening(self, a0, b0, a1, b1, z, h, k="hall0"):
        q = self.w.room(*self.cell(a0, b0, a1, b1), k, z, h, lit=False)
        x0, y0, x1, y1 = self.cell(a0, b0, a1, b1)
        self.taken.append(((x0 + x1) / 2, (y0 + y1) / 2, z // FH * FH))
        return q

    def build(self):
        w, rnd = self.w, self.rnd
        x0, y0, x1, y1 = self.r
        A0, A1, B0, B1 = (y0, y1, x0, x1) if self.flip else (x0, x1, y0, y1)
        deep, L = B1 - B0, A1 - A0
        two = deep >= 2.8 + 2 * (WALL + 3.6)
        hb = B0 + (round((deep - 2.8) / 2 * 5) / 5 if two else rnd.choice((0, deep - 2.8)))
        sides = [(b, c) for b, c in ((B0, hb - WALL), (hb + 2.8 + WALL, B1)) if c - b > 2]
        run = 3.6
        if self.floors > 2 and L < 2 * run + 3.4:
            self.floors = 2
        for f in range(self.floors):
            z, here = self.z + f * FH, []
            hall = self.cell(A0, hb, A1, hb + 2.8)
            w.room(*hall, f"hall{f}", z, RH)
            here.append((hall, "hall", f"hall{f}"))
            types = ["living", "kitchen", "bed", "bath", "bed", "living", "study"]
            rnd.shuffle(types)
            for b0, b1 in sides:
                parts = split(A0, A1, rnd)
                old = None
                for i, (a0, a1) in enumerate(parts):
                    t = types.pop() if types else "bed"
                    kind = {"kitchen": "kit", "bath": "bath"}.get(t, f"hall{(f + i + 1) % 3}")
                    r = self.cell(a0, b0, a1, b1)
                    w.room(*r, kind, z, RH)
                    here.append((r, t, kind))
                    at = rnd.uniform(a0 + .5, a1 - 1.5)
                    at = round(at * 5) / 5
                    wall = (b1, hb) if b1 < hb else (hb + 2.8, b0)
                    self.opening(at, wall[0], at + 1, wall[1], z, 100)
                    if old and rnd.random() < .5:                       # rooms joined behind the hall
                        c = round((b0 + (b1 - b0) * rnd.uniform(.25, .6)) * 5) / 5
                        self.opening(old, c, a0, c + 1, z, 100)
                    old = a1
            self.rooms.append(here)
        # stairs: up on alternating ends of the hall
        lane = hb if sides[0][0] > hb or two and rnd.random() < .5 else hb + 1.6
        self.steps = []
        for f in range(self.floors - 1):
            z = self.z + f * FH
            a0, a1 = (A0 + 1.4, A0 + 1.4 + run) if f % 2 == 0 else (A1 - 1.4 - run, A1 - 1.4)
            r = self.cell(a0, lane, a1, lane + 1.2)
            w.room(*r, f"hall{f}", z, FH + RH, lit=False)
            up = (("north", "south") if self.flip else ("east", "west"))[f % 2]
            w.ramp(up, *r, "hall0", z, z + FH, steps=True, room=False)
            self.steps.append((r, z))
            e = .08                                                    # banister upstairs
            edge = lane + 1.2 if lane == hb else lane - e
            w.B(*self.box3(a0, edge, a1, edge + e, z + FH, z + FH + 34), "wood")
        n = len(w.homes_built) + 1
        w.homes_built.append((self.r, self.floors))
        for f in range(self.floors):
            a, b, *_ = self.cell(A1 - .7, hb + 1.4, 0, 0)
            w.place(f"house {n} floor {f}", a, b, self.z + f * FH)

    def box3(self, a0, b0, a1, b1, z0, z1):
        x0, y0, x1, y1 = self.cell(a0, b0, a1, b1)
        return x0, y0, z0, x1, y1, z1

    def outlet(self, side, at, wide, f, street, what):
        """Hole from the room at `at` through the outer wall to the edge of the street."""
        x0, y0, x1, y1 = self.r
        z = self.z + f * FH
        for r, t, _ in self.rooms[f]:
            lo, hi, touch = {"west": (r[1], r[3], r[0] == x0), "east": (r[1], r[3], r[2] == x1), "south": (r[0], r[2], r[1] == y0), "north": (r[0], r[2], r[3] == y1)}[side]
            if touch and lo + .3 <= at - wide / 2 and at + wide / 2 <= hi - .3:
                break
        else:
            return False
        a, b = at - wide / 2, at + wide / 2
        box = {"west": (street, a, x0, b), "east": (x1, a, street, b), "south": (a, street, b, y0), "north": (a, y1, b, street)}[side]
        if any(s[0] < box[2] + 1.2 and s[2] > box[0] - 1.2 and s[1] < box[3] + 1.2 and s[3] > box[1] - 1.2 and abs(h - z) < 40 for s, h in self.steps):
            return False
        w = self.w
        if what == "door":
            w.room(*box, "hall0", z, 104, lit=False)
        elif what == "balcony":
            w.room(*box, "hall0", z, 104, lit=False)
            d, o = 1.1, .5
            s = {"west": (street - 0, a - o, street + d, b + o), "east": (street - d, a - o, street, b + o), "south": (a - o, street, b + o, street + d), "north": (a - o, street - d, b + o, street)}[side]
            s = {"west": (street - d, a - o, street, b + o), "east": (street, a - o, street + d, b + o), "south": (a - o, street - d, b + o, street), "north": (a - o, street, b + o, street + d)}[side]
            w.B(s[0], s[1], z - 12, s[2], s[3], z, "wood", world="float")
            rail = {"west": (s[0], s[1], s[0] + .06, s[3]), "east": (s[2] - .06, s[1], s[2], s[3]), "south": (s[0], s[1], s[2], s[1] + .06), "north": (s[0], s[3] - .06, s[2], s[3])}[side]
            w.B(rail[0], rail[1], z, rail[2], rail[3], z + 30, "dark", world="float")
        else:
            w.room(*box, "hall0", z + 42, 56, lit=False)
            if what == "glass":
                t = .05
                g = {"west": (x0 - WALL / 2 - t, a, x0 - WALL / 2, b), "east": (x1 + WALL / 2, a, x1 + WALL / 2 + t, b), "south": (a, y0 - WALL / 2 - t, b, y0 - WALL / 2), "north": (a, y1 + WALL / 2, b, y1 + WALL / 2 + t)}[side]
                w.after(w.glass, w.X(g[0]), w.Y(g[1]), z + 42, w.X(g[2]), w.Y(g[3]), z + 98, "glass", 8)
        self.taken.append(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, f * FH + self.z))
        return True

    # ------------------------------------------------------------ furniture
    def furnish(self):
        for f, rooms in enumerate(self.rooms):
            for r, t, _ in rooms:
                if t != "hall":
                    self.equip(r, t, self.z + f * FH)

    def spot(self, r, z, along, deep):
        """Free piece of wall: returns (side, x0, y0, x1, y1) with its back to the wall."""
        x0, y0, x1, y1 = r
        out = []
        for side in ("south", "north", "west", "east"):
            lo, hi = (x0, x1) if side in ("south", "north") else (y0, y1)
            if hi - lo < along + .1:
                continue
            for t in (0, .5, 1):
                a = lo + (hi - lo - along) * t
                b = {"south": (a, y0, a + along, y0 + deep), "north": (a, y1 - deep, a + along, y1), "west": (x0, a, x0 + deep, a + along), "east": (x1 - deep, a, x1, a + along)}[side]
                if any(b[0] - .75 < x < b[2] + .75 and b[1] - .75 < y < b[3] + .75 and abs(z - h) < 60 for x, y, h in self.taken):
                    continue
                if any(o[0] < b[2] + .1 and o[2] > b[0] - .1 and o[1] < b[3] + .1 and o[3] > b[1] - .1 and h == z for o, h in self.put):
                    continue
                out.append((side, *b))
        if not out:
            return None
        s = self.rnd.choice(out)
        self.put.append((s[1:], z))
        return s

    def equip(self, r, t, z):
        w, rnd = self.w, self.rnd
        self.put = getattr(self, "put", [])
        B = lambda x0, y0, z0, x1, y1, z1, tex, **kv: w.B(x0, y0, z + z0, x1, y1, z + z1, tex, **kv)  # noqa: E731

        def back(s, d):
            """Strip of depth d along the wall behind the piece."""
            side, x0, y0, x1, y1 = s
            return {"south": (x0, y0, x1, y0 + d), "north": (x0, y1 - d, x1, y1), "west": (x0, y0, x0 + d, y1), "east": (x1 - d, y0, x1, y1)}[side]
        cloth = rnd.choice(("cloth", "blue", "green", "orange"))
        if t == "living":
            s = self.spot(r, z, 1.8, .8)
            if s:
                B(*s[1:3], 0, *s[3:], 18, cloth)
                q = back(s, .25)
                B(*q[:2], 18, *q[2:], 42, cloth)
            s = self.spot(r, z, 1.2, .5)
            if s:
                B(*s[1:3], 0, *s[3:], 24, "wood")
                q = back(s, .35)
                B(q[0] + .12, q[1] + .12, 24, q[2] - .12, q[3] - .12, 56, "dark")
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            w.B(cx - .9, cy - .7, z, cx + .9, cy + .7, z + 1, rnd.choice(("cloth", "blue", "green")))
        elif t == "kitchen":
            s = self.spot(r, z, 2.4, .7) or self.spot(r, z, 1.5, .7)
            if s:
                B(*s[1:3], 0, *s[3:], 34, "white")
                B(*s[1:3], 34, *s[3:], 38, "stone")
            s = self.spot(r, z, .8, .8)
            if s:
                B(*s[1:3], 0, *s[3:], 76, rnd.choice(("white", "metal", "red")))
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            if min(r[2] - r[0], r[3] - r[1]) > 3.5:
                w.table(cx - .6, cy - .4, cx + .6, cy + .4, z, 36)
        elif t in ("bed", "study"):
            s = self.spot(r, z, 1.1, 2) if t == "bed" else None
            if s:
                B(*s[1:3], 0, *s[3:], 14, "wood")
                B(*s[1:3], 14, *s[3:], 26, cloth)
                q = back(s, .45)
                B(q[0] + .1, q[1] + .1, 26, q[2] - .1, q[3] - .1, 33, "white")
            s = self.spot(r, z, 1.4, .6)
            if s:
                B(*s[1:3], 0, *s[3:], 84 if t == "bed" else 34, "wood")
            if t == "study":
                if "homebooks" not in w.tex:
                    from big import shelves
                    w.add("homebooks", shelves(4), 1)
                s = self.spot(r, z, 1.8, .4)
                if s:
                    B(*s[1:3], 0, *s[3:], 92, "homebooks")
        elif t == "bath":
            s = self.spot(r, z, 2, 1)
            if s:
                x0, y0, x1, y1 = s[1:]
                for b in ((x0, y0, x1, y0 + .12), (x0, y1 - .12, x1, y1), (x0, y0 + .12, x0 + .12, y1 - .12), (x1 - .12, y0 + .12, x1, y1 - .12)):
                    B(*b[:2], 0, *b[2:], 26, "white")
                B(x0 + .12, y0 + .12, 0, x1 - .12, y1 - .12, 16, "blue")
            s = self.spot(r, z, .6, .5)
            if s:
                B(*s[1:3], 0, *s[3:], 34, "white")


# ---------------------------------------------------------------- finding places
S = .5


def fill(w, n, floors=2, style="warm", seed=1, k=None):
    g = 80
    rnd = random.Random(seed)
    off = w.ox / g, w.oy / g
    xs, ys = [v / g + off[0] for q in w.zones for v in (q.x0, q.x1)], [v / g + off[1] for q in w.zones for v in (q.y0, q.y1)]
    ox, oy = min(xs) - 1, min(ys) - 1
    nx, ny = int((max(xs) - ox + 1) / S) + 1, int((max(ys) - oy + 1) / S) + 1
    done = 0
    streets = [q for q in w.zones if q.ceil == "sky" and q.x1 - q.x0 >= 240 and q.y1 - q.y0 >= 240]
    avoid = list(w.nohome)
    for a in w.meta["shut"]:
        avoid.append((a[0] / g + off[0], a[1] / g + off[1], a[2] / g + off[0], a[3] / g + off[1]))
    while done < n:
        best = None
        for level in sorted({q.z0 for q in streets}):
            top = level + floors * FH
            used = np.zeros((nx, ny), int)
            for q in w.zones:
                if q.z0 < top + 8 and q.z1 > level - 20:
                    a, b, c, d = q.x0 / g + off[0] - .19, q.y0 / g + off[1] - .19, q.x1 / g + off[0] + .19, q.y1 / g + off[1] + .19
                    used[int((a - ox) // S):int(-(-(c - ox) // S)), int((b - oy) // S):int(-(-(d - oy) // S))] = 1
            for a, b, c, d in avoid:
                used[max(0, int((a - ox) // S)):int(-(-(c - ox) // S)), max(0, int((b - oy) // S)):int(-(-(d - oy) // S))] = 1
            acc = np.zeros((nx + 1, ny + 1), int)
            acc[1:, 1:] = used.cumsum(0).cumsum(1)
            for W, D in ((15, 11), (11, 15), (14, 7.5), (7.5, 14), (11, 11), (11, 7), (7, 11), (9, 7), (7, 9)):
                i, j = int(W / S), int(D / S)
                if i + 1 > nx or j + 1 > ny:
                    continue
                full = acc[i:, j:] - acc[:-i, j:] - acc[i:, :-j] + acc[:-i, :-j]
                for u, v in np.argwhere(full == 0):
                    if (u + v) % 2:
                        continue
                    r = (ox + u * S, oy + v * S, ox + u * S + W, oy + v * S + D)
                    if abs(r[0]) > 1e3 or not (min(xs) - .1 <= r[0] and r[2] <= max(xs) + .1 and min(ys) - .1 <= r[1] and r[3] <= max(ys) + .1):
                        continue
                    c = contacts(w, r, level, streets, off)
                    names = {id(q) for q, *_ in c}
                    if not c:
                        continue
                    score = 14 * min(len(names), 3) + 5 * len({s for _, s, *_ in c}) + W * D / 12 + rnd.random() * 3 - 6 * sum(1 for h, _ in w.homes_built if abs(h[0] - r[0]) + abs(h[1] - r[1]) < 26)
                    if best is None or score > best[0]:
                        best = (score, r, level, c)
        if best is None:
            break
        _, r, level, c = best
        # move the outer walls so that they are one wall away from the streets
        r = list(r)
        for q, side, lo, hi, edge in c:
            e = {"west": 0, "south": 1, "east": 2, "north": 3}[side]
            r[e] = edge + WALL if e < 2 else edge - WALL
        r = tuple(round(v * 80) / 80 for v in r)
        h = Home(w, *r, level, floors, seed * 31 + done, style)
        doors, seen = 0, set()
        rnd.shuffle(c)
        for q, side, lo, hi, edge in c:
            used_at = []
            tries = [round((lo + (hi - lo) * t) * 5) / 5 for t in np.linspace(.08, .92, 13)]
            rnd.shuffle(tries)
            want = ["door"] if id(q) not in seen or doors < 2 else []
            want += ["glass"] * max(1, int((hi - lo) // 5))
            for what in want:
                for at in tries:
                    if any(abs(at - u) < 2 for u in used_at) or blocked(w, side, at, edge, level):
                        continue
                    if h.outlet(side, at, 1.1 if what == "door" else 1.2, 0, edge, what):
                        used_at.append(at)
                        doors += what == "door"
                        seen |= {id(q)} if what == "door" else set()
                        break
            for f in range(1, h.floors):
                used_at, what = [], "balcony" if f == 1 else "hole"
                for at in tries:
                    if q.z1 - level < f * FH + 110 or any(abs(at - u) < 3 for u in used_at) or blocked(w, side, at, edge, level + f * FH):
                        continue
                    if h.outlet(side, at, 1.2, f, edge, what):
                        used_at.append(at)
                        what = rnd.choice(("glass", "hole"))
                        if len(used_at) > max(1, (hi - lo) // 4.5):
                            break
        w.after(h.furnish)
        done += 1
        print(f"house {done}: {[round(v, 1) for v in r]} level {level}, {h.floors} floors, {doors} street doors")
        if not doors:
            print("house without a door")
    return done


def contacts(w, r, level, streets, off):
    """Street edges within one cell of the four sides: (zone, side, from, to, edge)."""
    out = []
    for q in streets:
        if q.z0 != level:
            continue
        x0, y0, x1, y1 = q.x0 / 80 + off[0], q.y0 / 80 + off[1], q.x1 / 80 + off[0], q.y1 / 80 + off[1]
        for side, gap, lo, hi, edge in (("west", r[0] - x1, max(r[1], y0), min(r[3], y1), x1), ("east", x0 - r[2], max(r[1], y0), min(r[3], y1), x0), ("south", r[1] - y1, max(r[0], x0), min(r[2], x1), y1), ("north", y0 - r[3], max(r[0], x0), min(r[2], x1), y0)):
            if .1 <= gap <= .8 and hi - lo >= 3:
                out.append((q, side, lo, hi, edge))
    sides = {}
    for c in out:                                    # one wall can only stand at one distance
        sides.setdefault(c[1], c[4])
    return [c for c in out if sides[c[1]] == c[4]]


def blocked(w, side, at, edge, z):
    x, y = (edge, at) if side in ("west", "east") else (at, edge)
    X, Y = w.X(x), w.Y(y)
    if any(abs(X - u) < 125 and abs(Y - v) < 125 for _, u, v in w.wall_spots):
        return True
    return any(a - 60 < X < c + 60 and b - 60 < Y < d + 60 and h < z + 90 for a, b, c, d, h in w.solid_spots)
