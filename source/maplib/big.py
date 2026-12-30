"""big.py: full-size maps from a short description.

Plan coordinates are cells of 80 units, x east and y north; heights are plain units.
Every map draws its own floor plan with room / door / ramp and adds its own machines.
"""
import json
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import fx
import synth
from marks import mark
import flats
from sight import break_lines
from carve import Zone, arch, carve
from mapkit import Map, label, noisy
from paint import WALL_SCALE, boards, bricks, crate, grid, ladder, liquid, plates, rat, site, special, stripes, wall
from gear import Gear
from props import EVERYWHERE, LARGE, MEDIUM, NB, Props, SHOT, SMALL  # noqa: F401

G = 80      # one cell; 75 cells are 6,000 units
BASE = {"trim": (120, 96, 70), "dark": (44, 44, 50), "metal": (128, 134, 142), "wood": (124, 84, 50), "red": (176, 46, 40), "green": (58, 120, 66), "blue": (52, 88, 160),
        "yellow": (226, 180, 50), "white": (232, 230, 222), "orange": (222, 120, 40), "leaf": (60, 104, 50), "skin": (222, 178, 140), "stone": (150, 142, 130), "cloth": (170, 60, 50)}
FACE = {"south": 270, "north": 90, "east": 0, "west": 180}


def hedge(rgb):
    import random
    img, rnd = noisy(64, 64, rgb, 26), random.Random(3)
    d = ImageDraw.Draw(img)
    for _ in range(120):
        x, y, s = rnd.randrange(64), rnd.randrange(64), rnd.randint(-26, 30)
        d.ellipse((x, y, x + 5, y + 3), fill=tuple(max(0, v + s) for v in rgb))
    return img


def rock(rgb):
    import random
    img, rnd = noisy(128, 128, rgb, 18, 1.4), random.Random(9)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(26):
        x, y, w = rnd.randrange(-20, 128), rnd.randrange(128), rnd.randint(14, 60)
        d.line((x, y, x + w, y + rnd.randint(-8, 8)), fill=(0, 0, 0, rnd.randint(30, 80)), width=2)
        d.line((x, y + 2, x + w, y + 3), fill=(255, 255, 255, 30))
    return img


def shelves(seed=1):
    import random
    img, rnd = noisy(128, 128, (70, 44, 26), 8), random.Random(seed)
    d = ImageDraw.Draw(img)
    for y in (4, 45, 86):
        x = 4
        while x < 120:
            w, h = rnd.randint(4, 9), rnd.randint(26, 36)
            c = rnd.choice(((140, 40, 36), (40, 80, 120), (50, 100, 60), (190, 160, 90), (90, 60, 100), (210, 200, 180)))
            d.rectangle((x, y + 36 - h, x + w, y + 36), fill=c)
            d.line((x + 1, y + 42 - h, x + w - 1, y + 42 - h), fill=(230, 200, 120))
            x += w + 1
    return img


def container(rgb):
    img = noisy(128, 64, rgb, 7)
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, 128, 8):
        d.rectangle((x, 4, x + 3, 59), fill=(0, 0, 0, 50))
    return img


FLOORS = {"flat": lambda c, *a: (noisy(64, 64, c, *(a or (14,))), 3), "tile": lambda a, b: (grid(128, 32, 6, a, b), 2.5), "plank": lambda c: (boards(c, 16), 2.5),
          "plate": lambda c, *r: (plates(c, 32, *r), 2.5), "pave": lambda c, j=(80, 76, 70): (bricks(c, j, 32, 32), 3), "rock": lambda c: (rock(c), 4), "road": lambda c: (noisy(64, 64, c, 20), 4)}
WALLS = {"brick": lambda c, j=(60, 56, 54): (bricks(c, j), 2.5), "rock": lambda c: (rock(c), 4), "plate": lambda c, *r: (plates(c, 32, *r), 3), "hedge": lambda c: (hedge(c), 2), "plank": lambda c: (boards(c, 16, upright=True), 3),
         "books": lambda s=1: (shelves(s), 1.5), "tile": lambda a, b: (grid(128, 16, 5, a, b), 3)}


class Big(Gear, Props):
    def __init__(self, name, title, briefing, size, kinds, pal=None, sky="desert", sun=(255, 224, 176, 110), amb=(150, 180, 226, 60), angle=62, pitch=-55, kit=('crate', 'bigcrate', 'longbox'), frames='plain', crate_rgb=(150, 108, 62), mark=None,
                 lamp=(255, 244, 214), night=False, budget=1700, longest=3700, skyrgb=(150, 190, 230)):
        self.tex = {**special(), **{k: noisy(64, 64, c, 10) for k, c in {**BASE, **(pal or {})}.items()}}
        self.tex.update(lamp=noisy(32, 32, lamp, 3), crate=crate(crate_rgb, mark), strip=stripes(), ladder=ladder((120, 120, 126), (150, 150, 156)), glass=noisy(64, 64, (150, 196, 206), 4), rat=rat())
        self.scales = {"strip": 1.5, "ladder": 1, "glass": 2, **{k: 2.5 for k in BASE}}
        m = Map(self.tex, self.scales)
        super().__init__(m, name, "crate", "lamp")
        m.ladder_tex = "ladder"
        self.solid_spots, self.wall_spots, self.dressed = [], [], None
        self.props, self.mains, self.marks = [], None, {}
        self.homes_built, self.must_open, self.solid_furniture, self.paper, self.blockers, self.kiosks = [], [], [], 'warm', None, []
        self.screens, self.areas, self.lanes, self.noblock, self.levels = [], [], [], [], [0]
        self.kit, self.frames, self.gates_in = kit, frames, []
        self.title, self.briefing, self.kinds, self.night, self.lamp_rgb = title, briefing, kinds, night, lamp
        self.ox, self.oy = size[0] * G // 2, size[1] * G // 2
        self.sky, self.sun, self.amb, self.angle, self.pitch = sky, sun, amb, angle, pitch
        self.zones, self.later, self.sounds, self.nolight = [], [], {}, set()
        self.meta = {"name": name, "starts": {}, "sites": {}, "places": {}, "views": [], "shut": [], "budget": budget, "longest": longest, "sky": skyrgb, "hostages": [], "rescue": [], "lead": [1, 6], "contact": 5,
                     "pads": [], "open": True, "flicker": False}
        self.count = 0

    def light(self, x, y, z, value, rgb=(255, 214, 160)):
        named = {"targetname": self.mains} if self.mains else {}
        self.m.ent("light", origin=(x, y, z), _light=(*rgb, value), **named)

    # ------------------------------------------------------------ units and textures
    def X(self, v):
        return round(v * G) - self.ox

    def Y(self, v):
        return round(v * G) - self.oy

    def add(self, name, img, scale=1):
        assert len(name) <= 15, name
        assert not name.lower().startswith(("sky", "null", "clip", "origin", "hint", "skip", "bevel", "solidhint", "aaatrigger")), f"{name}: the compiler gives this name a meaning of its own"
        if name == "crate" and img.width > 64:                                          # as large as the crate of the game that takes its place (lab/classic.py)
            img = img.resize((64, 64), 1)
        self.tex[name] = img
        self.m.sizes[name] = img.size
        self.scales[name] = scale
        return name

    def surfaces(self, k, z):
        w, f, c = self.kinds[k]
        base = z % 512
        wn, fn, cn = f"{k}_w", f"{k}_f", f"{k}_c"
        if w[0] == "wall":
            wn += str(base) if base else ""
            if wn not in self.tex:
                self.add(wn, wall(w[1], w[2], base, *w[3:]), WALL_SCALE)
        elif wn not in self.tex:
            self.add(wn, *WALLS[w[0]](*w[1:]))
        if fn not in self.tex:
            self.add(fn, *FLOORS[f[0]](*f[1:]))
        if c != "sky" and cn not in self.tex:
            self.add(cn, noisy(64, 64, c, 8), 4)
        return wn, fn, "sky" if c == "sky" else cn

    # ------------------------------------------------------------ plan
    def room(self, x0, y0, x1, y1, k, z=0, h=None, lit=True):
        w, f, c = self.surfaces(k, z)
        h = h or (384 if c == "sky" else 192)
        q = Zone(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), z, z + h, w, f, c)
        self.zones.append(q)
        if not lit:
            self.nolight.add(q)
        return q

    def door(self, x0, y0, x1, y1, k, z=0, h=128):
        """Passage with a low ceiling, also between two outdoor rooms."""
        w, f, c = self.surfaces(k, z)
        if c == "sky":
            c = w
        q = Zone(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), z, z + h, w, f, c)
        self.zones.append(q)
        self.gates_in.append((q, w))
        if min(x1 - x0, y1 - y0) * max(x1 - x0, y1 - y0) < 7:
            self.nolight.add(q)
        return q

    def ramp(self, up, x0, y0, x1, y1, k, z0, z1, h=None, steps=False, room=True):
        """Slope that fills the area and climbs from z0 to z1 towards `up`."""
        if room:
            sky = self.kinds[k][2] == "sky"
            self.room(x0, y0, x1, y1, k, z0, (z1 - z0) + (h or (320 if sky else 160)), lit=not sky)
        f = self.surfaces(k, 0)[1]
        a, b, c, d = self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)

        def make():
            m = self.m
            if steps:
                n = (z1 - z0) // 16
                lo, hi = (b, d) if up in ("north", "south") else (a, c)
                for i in range(n):
                    p, q = lo + (hi - lo) * i // n, lo + (hi - lo) * (i + 1) // n
                    if up in ("south", "west"):
                        p, q = hi + lo - q, hi + lo - p
                    box = (a, p, z0, c, q, z0 + 16 * (i + 1)) if up in ("north", "south") else (p, b, z0, q, d, z0 + 16 * (i + 1))
                    m.box(*box, {"*": f, "bottom": "NULL", up: "NULL" if i < n - 1 else f}, m.detail)       # the back of the last step can be open to a hall
                return
            axis, lo, hi, s, e = ("x", a, c, b, d) if up in ("north", "south") else ("y", b, d, a, c)
            tri = [(s, z0), (e, z0), (e, z1)] if up in ("north", "east") else [(s, z0), (e, z0), (s, z1)]
            m.prism(axis, tri, lo, hi, {"*": f, "bottom": "NULL", up: "NULL"}, m.detail)
        self.later.append(make)

    def flat(self, x, y, *floors, **kv):
        """Building from hand-drawn floor plans, see flats.py."""
        flats.flat(self, x, y, floors, seed=round(x * 7 + y * 13), **kv)

    def after(self, f, *a, **kv):
        self.later.append(lambda: f(*a, **kv))

    def lane(self, x0, y0, x1, y1, k, z=0, every=6.5, houses=True, h=None):
        """Street with staggered buildings and cover, so it never gives one straight view."""
        self.room(x0, y0, x1, y1, k, z, h)
        self.lanes.append((x0, y0, x1, y1, k, z, every, houses))

    def strew(self, x0, y0, x1, y1, k, z=0, every=6.5, houses=True):
        long_x, me = x1 - x0 >= y1 - y0, (self.X(x0), self.Y(y0), self.X(x1), self.Y(y1))
        a, b, lo, hi = (x0, x1, y0, y1) if long_x else (y0, y1, x0, x1)
        n, taken = max(1, int((b - a) / every)), []

        def free(box, gap=.9):
            wide = (self.X(box[0] - gap), self.Y(box[1] - gap), self.X(box[2] + gap), self.Y(box[3] + gap))
            if any(a[0] - 60 < wide[2] and a[2] + 60 > wide[0] and a[1] - 60 < wide[3] and a[3] + 60 > wide[1] for a in self.areas):      # spawns
                return False
            return not any((q.x0, q.y0, q.x1, q.y1) != me and q.z0 < z + 100 and q.z1 > z - 20 and q.x0 < wide[2] and q.x1 > wide[0] and q.y0 < wide[3] and q.y1 > wide[1] for q in self.zones)
        turn = lambda t0, u, t1, v: (t0, u, t1, v) if long_x else (u, t0, v, t1)  # noqa: E731
        if houses and hi - lo >= 4.5 and b - a > 18:                 # chicanes: two buildings that overlap
            parts = max(1, round((b - a) / 24))
            for i in range(parts):
                mid = a + (b - a) * (i + .5) / parts
                for shift in (0, 2, -2, 4, -4, 6, -6, 8, -8, 10, -10):
                    t, w = mid + shift, (hi - lo) * .57
                    one, two = turn(t - 2.8, lo, t - 1, lo + w), turn(t + 1, hi - w, t + 2.8, hi)
                    if a + 1 < t - 4 and t + 4 < b - 1 and free(turn(t - 3, lo, t + 3, hi), .4):
                        self.house(*one, k, z)
                        self.house(*two, k, z)
                        taken.append(t)
                        break
        for i in range(n):
            t, side = a + (b - a) * (i + .5) / n, i % 2
            box = turn(t - 1.4, lo if side else hi - 1.6, t + 1.4, lo + 1.6 if side else hi)
            if free(box) and all(abs(t - v) > 4.6 for v in taken):
                self.cover(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), z=z)

    # ------------------------------------------------------------ furniture, in cells
    def B(self, x0, y0, z0, x1, y1, z1, tex, world=False, **sides):
        t = {"*": tex, **({"bottom": "NULL"} if world != "float" else {}), **sides}
        if world is True and z1 - z0 > 100:
            self.screens.append((self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), z0))
            if z0 < -50 and z1 > 100:                                # stands in a pit and still blocks the view above it
                self.screens.append((self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), 0))
        self.m.box(self.X(x0), self.Y(y0), z0, self.X(x1), self.Y(y1), z1, t, self.m.world if world is True else None)

    def solids(self, x0, y0, z0, x1, y1, z1, tex, **sides):
        """Brush list for an entity."""
        b = []
        self.m.box(self.X(x0), self.Y(y0), z0, self.X(x1), self.Y(y1), z1, {"*": tex, **sides}, b)
        return b

    def crates(self, *spots, z=0):
        self.cover(*((s[0] + .5, s[1] + .5) for s in spots), z=z)

    def soften(self):
        """Crates that stand alone, with nothing on them, can be shot to pieces. The ones people climb on (touching another crate) stay. Wild maps do this with w.loose."""
        if hasattr(self, "loose"):
            return
        layer = lambda bs: [(P := [tuple(map(int, q)) for q in re.findall(r"\( (-?\d+) (-?\d+) (-?\d+) \)", b)]) and [min(c) for c in zip(*P)] + [max(c) for c in zip(*P)] for b in bs]  # noqa: E731
        near = lambda p, q, e: all(p[k] - e < q[k + 3] and q[k] < p[k + 3] + e for k in (0, 1))  # noqa: E731
        D = layer(self.m.detail)
        spans = D + layer(self.m.world + self.m.small + [c for _, bs in self.m.ents for c in bs])
        L = [i for i, b in enumerate(self.m.detail) if " crate " in b]
        out = []
        for i in L:
            p = D[i]
            alone = not any(j != i and near(p, D[j], 24) and p[2] - 8 < D[j][5] and D[j][2] < p[5] + 8 for j in L)
            free = not any(s is not p and near(p, s, 0) and p[5] - 4 <= s[2] <= p[5] + 6 for s in spans)
            if alone and free:
                out.append(i)
        for at in sorted(set(out), reverse=True):
            self.smash([self.m.detail.pop(at)], None, 1, 60)
        print(f"{len(out)} of {len(L)} crates can be shot to pieces")

    def stack(self, x, y, z=0):
        """Three crates to climb."""
        self.crate(self.X(x), self.Y(y), 64, 64, z)
        self.crate(self.X(x), self.Y(y), 64, 64, z + 64)
        self.crate(self.X(x) + 64, self.Y(y), 64, 48, z)

    def house(self, x0, y0, x1, y1, k, z=0, h=None):
        """Building that fills the height of the street and blocks all sight."""
        t = self.surfaces(k, z)[0]
        self.solid_spots.append((self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), z))
        self.houses = getattr(self, "houses", []) + [(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), z, k)]
        sky = self.kinds[k][2] == "sky"
        self.B(x0, y0, z, x1, y1, z + (h or (384 if sky else 192)), t, world=True)

    def screen(self, x0, y0, x1, y1, q):
        """Building in world cells, made of the wall of zone q."""
        a, b, c, d = (round(v * G) for v in (x0, y0, x1, y1))
        self.solid_spots.append((a, b, c, d, q.z0))
        if self.blockers and q.ceil == "sky":
            self.turns = getattr(self, "turns", -1) + 1
            self.after(getattr(self, "k_" + self.blockers[self.turns % len(self.blockers)]), a, b, c, d, q.z0, self.turns)
            return
        self.m.box(a, b, q.z0, c, d, q.z1, {"*": q.wall, "bottom": "NULL", "top": "NULL"}, self.m.world)

    def dress(self, kinds, windows=True, doors=True, frame=(90, 62, 40), pane=(70, 100, 130), every=5):
        """Windows and doors on the plain walls of these kinds."""
        self.dressed = (kinds, windows, doors, every)
        img = noisy(64, 64, frame, 6)
        d = ImageDraw.Draw(img)
        for x in (6, 34):
            for y in (6, 34):
                d.rectangle((x, y, x + 23, y + 23), fill=pane)
                d.line((x + 3, y + 18, x + 16, y + 4), fill=tuple(min(255, v + 50) for v in pane), width=2)
        self.add("win", img)
        img = boards(tuple(int(v * 1.1) for v in frame), 16, upright=True)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, 63, 63), outline=tuple(v // 2 for v in frame), width=5)
        d.ellipse((48, 30, 54, 36), fill=(220, 190, 90))
        self.add("dor", img)

    def dressing(self):
        kinds, windows, doors, every = self.dressed
        step, n = every * G, 0

        def solid(x, y, z0, z1):
            return not any(q.x0 - 4 < x < q.x1 + 4 and q.y0 - 4 < y < q.y1 + 4 and q.z0 < z1 and q.z1 > z0 for q in self.zones)
        walls = []
        for q in self.zones:
            k = q.wall.split("_")[0]
            if k not in kinds or q.z1 - q.z0 < 190:
                continue
            walls += [("south", q.x0, q.x1, q.y1, 1, q.z0), ("north", q.x0, q.x1, q.y0, -1, q.z0), ("west", q.y0, q.y1, q.x1, 1, q.z0), ("east", q.y0, q.y1, q.x0, -1, q.z0)]
        for side, a, b, at, out, z in walls:
            for i in range((b - a) // step):
                c = a + (b - a) * (2 * i + 1) // (2 * ((b - a) // step))
                n += 1
                flat = side in ("south", "north")
                probe = [(c + e, at + out * 12) if flat else (at + out * 12, c + e) for e in (-70, -35, 0, 35, 70)]
                x, y = (c, at) if flat else (at, c)
                if not all(solid(*r, z, z + 230) for r in probe) or any(s == side and abs(x - u) < 130 and abs(y - v) < 130 for s, u, v in self.wall_spots):
                    continue
                if any(u0 - 60 < x < u1 + 60 and v0 - 60 < y < v1 + 60 for u0, v0, u1, v1, _ in self.solid_spots):
                    continue
                if doors and n % 3 == 0:
                    self.m.sign(side, x, y, z + 52, 64, 104, "dor")
                elif windows:
                    self.m.sign(side, x, y, z + 150, 64, 72, "win")

    def pillar(self, x, y, z0, z1, r=24, tex="stone", n=8):
        self.solid_spots.append((self.X(x) - r, self.Y(y) - r, self.X(x) + r, self.Y(y) + r, z0))
        self.m.cyl("z", self.X(x), self.Y(y), r, z0, z1, {**NB, "top": "NULL", "*": tex}, n, to=self.m.world)

    def tree(self, x, y, z=0, r=60, h=130):
        x, y, m = self.X(x), self.Y(y), self.m
        m.cyl("z", x, y, 10, z, z + h, {**NB, "top": "NULL", "*": "wood"}, 5)
        m.cyl("z", x, y, r, z + h - 16, z + h + 50, {"*": "leaf", "top": "NULL"}, 6, r + 14)
        m.cyl("z", x, y, r + 14, z + h + 50, z + h + 110, {"bottom": "NULL", "*": "leaf"}, 6, 20)

    def palm(self, x, y, z=0, h=170):
        x, y, m = self.X(x), self.Y(y), self.m
        m.cyl("z", x, y, 12, z, z + h, {**NB, "top": "NULL", "*": "wood"}, 5, 8)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            pts = [(x, y, z + h), (x + a * 70 - b * 22, y + b * 70 - a * 22, z + h - 26), (x + a * 70 + b * 22, y + b * 70 + a * 22, z + h - 26), (x + a * 40, y + b * 40, z + h + 14)]
            m.hull(pts, "leaf")

    def car(self, x, y, tex="red", along="x", z=0):
        x, y, m = self.X(x), self.Y(y), self.m
        if along == "x":
            m.box(x, y, z + 12, x + 200, y + 84, z + 44, {"*": tex}, m.detail)
            m.prism("y", [(x + 40, z + 44), (x + 160, z + 44), (x + 140, z + 74), (x + 60, z + 74)], y + 6, y + 78, {"bottom": "NULL", "top": tex, "*": "dark"})
            for a in (x + 24, x + 146):
                for b in (y + 4, y + 64):
                    m.box(a, b, z, a + 30, b + 16, z + 12, {"*": "dark", "top": "NULL", **NB}, m.small)
        else:
            m.box(x, y, z + 12, x + 84, y + 200, z + 44, {"*": tex}, m.detail)
            m.prism("x", [(y + 40, z + 44), (y + 160, z + 44), (y + 140, z + 74), (y + 60, z + 74)], x + 6, x + 78, {"bottom": "NULL", "top": tex, "*": "dark"})
            for a in (y + 24, y + 146):
                for b in (x + 4, x + 64):
                    m.box(b, a, z, b + 16, a + 30, z + 12, {"*": "dark", "top": "NULL", **NB}, m.small)

    def cont(self, x, y, rgb="red", along="x", z=0, h=120, w=2, l=5):
        """Shipping container."""
        t = f"cont_{rgb}"
        if t not in self.tex:
            self.add(t, container({**BASE}.get(rgb, (150, 60, 50))), 1.9)
        a, b = (l, w) if along == "x" else (w, l)
        self.B(x, y, z, x + a, y + b, z + h, t, world=True)

    def table(self, x0, y0, x1, y1, z=0, h=40, tex="wood"):
        self.B(x0, y0, z + h - 6, x1, y1, z + h, tex, world="float")
        x0, y0, x1, y1 = self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)
        for x in (x0 + 2, x1 - 8):
            for y in (y0 + 2, y1 - 8):
                self.m.box(x, y, z, x + 6, y + 6, z + h - 6, {"*": tex, "top": "NULL", **NB}, self.m.small)

    def sign(self, side, x, y, z, lines, bg=(238, 232, 214), fg=(30, 40, 70), w=128, h=64, size=None, frame=True, back="NULL"):
        """Text on a wall. `lines` is one or two strings."""
        lines = [lines] if isinstance(lines, str) else lines
        n = f"sg{len([t for t in self.tex if t.startswith('sg')])}"
        ys = {1: [32], 2: [20, 46], 3: [14, 33, 51]}[len(lines)]
        self.add(n, label(128, 64, bg, [(s, 20 if i == 0 else 13, y) for i, (s, y) in enumerate(zip(lines, ys))], fg, fg if frame else None))
        self.m.sign(side, self.X(x), self.Y(y), z, w, h, n, back)
        self.wall_spots.append((side, self.X(x), self.Y(y)))

    def lamp_at(self, x, y, z, v=170, rgb=None):
        self.light(self.X(x), self.Y(y), z, v, rgb or self.lamp_rgb)

    # ------------------------------------------------------------ rules
    def team(self, which, x0, y0, x1, y1, z=0, yaw=90, cols=4):
        rows = 16 // cols
        xs = [self.X(x0) + round((self.X(x1) - self.X(x0)) * (i + .5) / cols) for i in range(cols)]
        ys = [self.Y(y0) + round((self.Y(y1) - self.Y(y0)) * (i + .5) / rows) for i in range(rows)]
        self.after(self.spawns, 1 if which == "T" else 2, xs, ys, z, yaw, (self.X(x0) - 64, self.Y(y0) - 64, z, self.X(x1) + 64, self.Y(y1) + 64, z + 160))
        self.areas.append((self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)))
        self.meta["starts"][which] = (xs[cols // 2], ys[rows // 2], z)

    def site(self, letter, name, x0, y0, x1, y1, z=0, plant=None, lead=None, floor=True):
        self.zone_later("func_bomb_target", x0, y0, z, x1, y1, z + 110)
        px, py = plant or ((x0 + x1) / 2, (y0 + y1) / 2)
        t = f"site{letter}"
        icon = self.marks.get(letter)
        if floor:                                                                       # picture on the ground; without it the map has to show the site in its own way
            self.add(t, mark(*icon) if icon else site(letter, name))
            self.after(self.m.box, self.X(px) - 64, self.Y(py) - 64, z, self.X(px) + 64, self.Y(py) + 64, z + 1, {"top": (t, "fit"), "*": "NULL"}, self.m.small)
        self.meta["sites"][letter] = {"box": (self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)), "spot": (self.X(px), self.Y(py), z), "lead": lead}

    def board(self, letter, side, x, y, z, s=112):
        self.m.sign(side, self.X(x), self.Y(y), z, s, s, f"site{letter}")
        self.wall_spots.append((side, self.X(x), self.Y(y)))

    def zone_later(self, cls, x0, y0, z0, x1, y1, z1, **kv):
        self.after(self.m.zone, cls, (self.X(x0), self.Y(y0), z0, self.X(x1), self.Y(y1), z1), **kv)

    def hostage(self, x, y, z=0, yaw=90):
        self.m.ent("hostage_entity", origin=(self.X(x), self.Y(y), z + 6), angles=(0, yaw, 0), skin=len(self.meta["hostages"]) % 4)
        self.meta["hostages"].append((self.X(x), self.Y(y), z))

    def rescue(self, x0, y0, x1, y1, z=0):
        self.zone_later("func_hostage_rescue", x0, y0, z, x1, y1, z + 120)
        self.meta["rescue"].append((self.X((x0 + x1) / 2), self.Y((y0 + y1) / 2), z))

    def place(self, name, x, y, z=0):
        self.meta["places"][name] = (self.X(x), self.Y(y), z)

    def view(self, name, x, y, z, yaw, pitch=-8):
        self.meta["views"].append((name, (self.X(x), self.Y(y), z), yaw, pitch))

    # ------------------------------------------------------------ machines
    def noise_at(self, target, wav, x, y, z, reach=LARGE):
        self.count += 1
        self.sound(target, wav, (self.X(x), self.Y(y), z), reach | SHOT)

    def hum(self, wav, x, y, z, reach=SMALL, volume=5):
        self.count += 1
        self.sound(f"hum{self.count}", wav, (self.X(x), self.Y(y), z), reach, volume)

    def button(self, side, x, y, z, target, wait, lines=("PULL", "ME"), tex="red", bg=(196, 44, 40)):
        """Push button on a wall; (x, y) is the middle of its back."""
        n = f"bt{len([t for t in self.tex if t.startswith('bt')])}"
        self.add(n, label(64, 64, bg, [(s, 15, yy) for s, yy in zip(lines, (20, 42) if len(lines) == 2 else (32,))], (255, 250, 230), (255, 220, 200)))
        x, y = self.X(x), self.Y(y)
        self.wall_spots.append((side, x, y))
        box = {"south": (x - 20, y - 8, x + 20, y), "north": (x - 20, y, x + 20, y + 8), "west": (x - 8, y - 20, x, y + 20), "east": (x, y - 20, x + 8, y + 20)}[side]
        b = []
        self.m.box(box[0], box[1], z - 20, box[2], box[3], z + 20, {side: (n, "fit"), "*": tex}, b)
        self.press(b, target, wait=wait)

    def gate(self, name, x0, y0, z0, x1, y1, z1, tex, move="up", stay=10, speed=90, shut=True, lip=0, dmg=2, glow=None, **sides):
        """Sliding barrier that opens when fired and returns after `stay` seconds (-1: open until the next round)."""
        ang = {"up": "0 -1 0", "down": "0 -2 0", "east": "0 0 0", "north": "0 90 0", "west": "0 180 0", "south": "0 270 0"}[move]
        if move == "east":
            ang = "0 360 0"
        kv = {}
        if glow:                       # starts inside the rock: take the light from this open spot
            self.count += 1
            self.m.ent("info_null", targetname=f"glow{self.count}", origin=(self.X(glow[0]), self.Y(glow[1]), glow[2]))
            kv["light_origin"] = f"glow{self.count}"
        self.m.ent("func_door", self.solids(x0, y0, z0, x1, y1, z1, tex, **sides), targetname=name, angles=ang, speed=speed, wait=stay, lip=lip, dmg=dmg, **kv)
        if shut:
            self.meta["shut"].append((self.X(x0) - 16, self.Y(y0) - 16, self.X(x1) + 16, self.Y(y1) + 16, z0 - 70, z1))

    def weak(self, x0, y0, z0, x1, y1, z1, tex, target=None, health=60, material=3, shut=True, **sides):
        """Wall or floor that can be shot or blown away for the rest of the round. Materials: 0 glass, 1 wood, 2 metal, 4 cinder, 6 computer."""
        self.smash(self.solids(x0, y0, z0, x1, y1, z1, tex, **sides), target, material, health)
        if shut:
            self.meta["shut"].append((self.X(x0) - 16, self.Y(y0) - 16, self.X(x1) + 16, self.Y(y1) + 16, z0 - 70, z1))

    def once(self, name, wait=3600, **steps):
        self.plan(name, **steps)

    def roof(self, x0, y0, x1, y1, z, kind, **kv):
        flats.roof(self, x0, y0, x1, y1, z, kind, **kv)

    def rope(self, side, x, y, z0, z1):
        """Climbing rope: feels like a ladder, looks like a rope with knots and a hook."""
        if "ropetex" not in self.tex:
            img = noisy(16, 32, (176, 142, 90), 10)
            d = ImageDraw.Draw(img)
            for i in range(-16, 32, 6):
                d.line((0, i + 10, 15, i), fill=(112, 84, 50), width=2)
            self.add("ropetex", img)
        X, Y = self.X(x), self.Y(y)
        out = {"south": (0, -1), "north": (0, 1), "west": (-1, 0), "east": (1, 0)}[side]
        zone, look = [], []
        u, v = abs(out[1]) * 12, abs(out[0]) * 12
        far = (X + out[0] * 8, Y + out[1] * 8)
        self.m.box(min(X, far[0]) - u, min(Y, far[1]) - v, z0, max(X, far[0]) + u, max(Y, far[1]) + v, z1, {"*": "AAATRIGGER"}, zone)
        self.m.ent("func_ladder", zone)
        cx, cy = X + out[0] * 5, Y + out[1] * 5
        self.m.cyl("z", cx, cy, 3, z0 + 4, z1, {"*": "ropetex"}, 5, to=look)
        for h in range(z0 + 30, z1 - 10, 42):
            self.m.cyl("z", cx, cy, 5, h, h + 8, {"*": "ropetex"}, 5, to=look)
        self.m.ent("func_illusionary", look, skin=-1)

    def climb(self, side, x, y, z0, z1):
        self.m.ladder(side, self.X(x), self.Y(y), z0, z1)

    def wet(self, x0, y0, z0, x1, y1, z1, rgb=(60, 120, 150), amount=150, wave=1):
        if "!water" not in self.tex:
            self.add("!water", liquid(rgb), 2)
        self.pool(self.X(x0), self.Y(y0), z0, self.X(x1), self.Y(y1), z1, "!water", amount=amount, wave=wave)

    # ------------------------------------------------------------ finish
    def lights(self):
        for q in self.zones:
            if q in self.nolight:
                continue
            w, d, h = q.x1 - q.x0, q.y1 - q.y0, q.z1 - q.z0
            if q.ceil == "sky" and not self.night:
                continue
            gap = 420 if q.ceil != "sky" else 620
            nx, ny = max(1, round(w / gap)), max(1, round(d / gap))
            for i in range(nx):
                for j in range(ny):
                    x, y = q.x0 + w * (2 * i + 1) // (2 * nx), q.y0 + d * (2 * j + 1) // (2 * ny)
                    if any(o is not q and o.x0 < x < o.x1 and o.y0 < y < o.y1 and o.z0 < q.z1 < o.z1 for o in self.zones):
                        continue
                    for u0, v0, u1, v1, _ in self.solid_spots:       # move out of pillars
                        if u0 - 40 < x < u1 + 40 and v0 - 24 < y < v1 + 24:
                            x = u1 + 60 if q.x1 - u1 > 120 else u0 - 60
                    if q.ceil == "sky":
                        self.light(x, y, min(q.z0 + 230, q.z1 - 30), 190, self.lamp_rgb)
                    else:
                        self.strip(x - 32, y - 16, x + 32, y + 16, q.z1, 120 + min(h, 420) // 3, self.lamp_rgb)

    def frame_doors(self):
        """Arches, timber, steel or stone around the passages: the handwriting of the builder."""
        m, style = self.m, self.frames
        if style == "plain":
            return
        for q, wall_tex in self.gates_in:
            if q.z1 - q.z0 > 170 and style != "arch":
                continue
            sn = [any(o is not q and (o.y1 == q.y0 if s == 0 else o.y0 == q.y1) and o.x0 < q.x1 and o.x1 > q.x0 and o.z0 < q.z1 and o.z1 > q.z0 for o in self.zones) for s in (0, 1)]
            axis = "x" if all(sn) else "y"
            a, b = (q.x0, q.x1) if axis == "x" else (q.y0, q.y1)
            lo, hi = (q.y0, q.y1) if axis == "x" else (q.x0, q.x1)
            if b - a < 90 or b - a > 340:
                continue
            if style == "arch":
                arch(m, axis, lo, hi, a, b, q.z1 - min(48, (b - a) // 3), q.z1, wall_tex)
                continue
            tex, t, d = {"timber": ("wood", 7, 12), "steel": ("strip", 4, 10), "stone": ("stone", 8, 18), "white": ("white", 6, 8), "dark": ("dark", 6, 12)}[style]

            def slab(u0, u1, v0, v1, z0, z1):
                m.box(*((u0, v0, z0, u1, v1, z1) if axis == "x" else (v0, u0, z0, v1, u1, z1)), {"*": tex, **NB} if z0 == q.z0 else {"*": tex, "top": "NULL"}, m.small)
            for v0, v1 in ((lo - 3, lo + d), (hi - d, hi + 3)):
                slab(a, a + t, v0, v1, q.z0, q.z1)
                slab(b - t, b, v0, v1, q.z0, q.z1)
                slab(a + t, b - t, v0, v1, q.z1 - t, q.z1)

    def finish(self):
        out = Path(sys.argv[0]).resolve().parent / "build"
        out.mkdir(exist_ok=True)
        m, tops = self.m, max(q.z1 for q in self.zones)
        q = self.zones[0]
        m.nowhere = ((q.x0 + q.x1) // 2, (q.y0 + q.y1) // 2, q.z1 - 40)
        assert min(q.x0 for q in self.zones) > -4050 and max(q.x1 for q in self.zones) < 4050 and min(q.y0 for q in self.zones) > -4050 and max(q.y1 for q in self.zones) < 4050, "map is outside the engine's world"
        for a in self.lanes:
            self.strew(*a)
        for z in self.levels:
            break_lines(self, self.meta["longest"] / G - 3, z)
        flats.check(self)
        for kv, _ in m.ents:                                         # no sound inside a building that came later
            if kv["classname"] == "ambient_generic":
                x, y, z = kv["origin"]
                for a, b, c, d, low in self.solid_spots + self.screens:
                    if a - 8 < x < c + 8 and b - 8 < y < d + 8 and low - 8 < z < low + 260:
                        x, y = min(((a - 24, y), (c + 24, y), (x, b - 24), (x, d + 24)), key=lambda p: abs(p[0] - x) + abs(p[1] - y) + 9999 * (not any(q.x0 < p[0] < q.x1 and q.y0 < p[1] < q.y1 and q.z0 < z < q.z1 for q in self.zones)))
                kv["origin"] = (x, y, z)
        carve(m, self.zones, min(q.z0 for q in self.zones) - 32, tops + 32)
        for f in self.later:
            f()
        self.furnish()
        self.frame_doors()
        if self.dressed:
            self.dressing()
        self.lights()
        m.ent("light_environment", origin=m.nowhere, angles=f"0 {self.angle} 0", pitch=self.pitch, _light=self.sun, _diffuse_light=self.amb)
        used = {e["message"].split("/")[-1][:-4] for e, _ in m.ents if e["classname"] == "ambient_generic"}
        assert used <= set(self.sounds), used - set(self.sounds)
        self.meta["off"] = (self.ox, self.oy)
        self.meta["zones"] = [(q.x0, q.y0, q.x1, q.y1, q.z0, q.z1) for q in self.zones]
        (out / "meta.json").write_text(json.dumps(self.meta))
        self.soften()
        text = "".join(b for b in m.world + m.detail + m.small + [c for _, bs in m.ents for c in bs])
        keep = {k: v for k, v in self.tex.items() if f" {k} " in text}
        super().finish(out, keep, {k: v for k, v in self.sounds.items() if k in used}, self.title.upper() + "\n\n" + self.briefing.strip() + "\n" + ("\n3ALAMAT: " + ", ".join(f"{i[1]} = {a}" for a, i in sorted(self.marks.items())) + "\n" if self.marks else ""), skyname=self.sky, message=self.title, MaxRange=8192)


# ---------------------------------------------------------------- sounds, no melodies
def rumble(sec=2.4):
    return synth.fade(synth.noise(sec, .05) * .9 + synth.tone(44, sec) * .3, .05, .5)


def clank():
    return synth.noise(.4, .7) * synth.decay(.4, 14) + synth.tone(310, .4) * synth.decay(.4, 12) * .5


def creak(sec=.7, f=420):
    e = synth.t(sec)
    return synth.fade(synth.tone(f + 120 * synth.np.sin(7 * e) + 160 * e, sec, "saw") * (.5 + .5 * synth.np.sign(synth.np.sin(2 * synth.np.pi * 38 * e))) * .5, .03, .2)


def crash(sec=1.6):
    return synth.noise(sec, .35) * synth.decay(sec, 3) + synth.tone(60, sec) * synth.decay(sec, 4) * .6


def alarm(sec=4):
    return synth.fade(synth.tone(700 + 180 * synth.tone(2, sec, "square"), sec, "square") * .2)


def wind(sec=4):
    e = synth.t(sec)
    return synth.noise(sec, .08) * (.6 + .4 * synth.np.sin(2 * synth.np.pi * e / sec))


def stream(sec=2.5):
    return synth.noise(sec, .35) * .35


def rails(sec=5):
    e = synth.t(sec)
    return synth.fade(synth.noise(sec, .12) * (.6 + .4 * synth.np.abs(synth.np.sin(2 * synth.np.pi * 2.2 * e))) + synth.tone(52, sec, "saw") * .15, .4, .8)


ONE = {"lever": lambda: (clank(), False), "rumble": lambda: (rumble(), False), "creak": lambda: (creak(), False), "crash": lambda: (crash(), False), "alarm": lambda: (alarm(), False), "wind": lambda: (wind(), True),
       "stream": lambda: (stream(), True), "rails": lambda: (rails(), False), "horn": lambda: (fx.horn((98, 123, 147), 2.2), False), "carhorn": lambda: (synth.fade(synth.tone(410, .5, "square") * .4 + synth.tone(505, .5, "square") * .4), False),
       "smash": lambda: (fx.smash(), False), "buzz": lambda: (fx.buzz(.6, 120), False), "whoosh": lambda: (fx.whoosh(1.2), False), "hum": lambda: (synth.tone(55, 2) * .5 + synth.tone(110, 2) * .2 + synth.noise(2, .05) * .25, True)}


def sfx(*names):
    return {n: ONE[n]() for n in names}


def _trip(self, name, x0, y0, x1, y1, z, wav, sx=None, sy=None, wait=2, reach=LARGE):
    """Walking here makes a noise at (sx, sy)."""
    self.zone_later("trigger_multiple", x0, y0, z, x1, y1, z + 70, target=name, wait=wait)
    self.noise_at(name, wav, (x0 + x1) / 2 if sx is None else sx, (y0 + y1) / 2 if sy is None else sy, z + 60, reach)


Big.trip = _trip
