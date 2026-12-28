"""Kit: ready-made high-quality pieces for any map built on Wild. A map script says where and which; the kit knows how.

    w = Wild(...); k = Kit(w)
    k.surface("wallred", "red_brick", 256, .8)                 # any Poly Haven texture as a world texture
    k.hut(x, y, z, 230, 180, {"east": "door"}, "wallred", "tin", "shutter")

Rules that keep it good: everything is a photo texture or a scan, nothing is a bare box; every piece brings its own near, middle and
far version, its own solid shape, and keeps plants away from itself. Give each map its own surfaces, roofs, plans and rocks.
"""
import math
import numpy as np
import assets as A
import cabins as T
import joinery as J
import photo as F_
import shapes as SH
import skins as K
from wild import HALF


def cube(x0, y0, z0, x1, y1, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def solidof(mesh, low=0):
    """A few corners that hold a scan: rings of its outermost points at two heights and its top."""
    P = np.array([c[0] for v in mesh.strips.values() for q in v for c in q])
    top, pts = P[:, 2].max(), []
    for a, b in ((0, .4), (.4, .8)):
        Q = P[(P[:, 2] >= top * a) & (P[:, 2] <= top * b)]
        if len(Q):
            pts += [(*Q[np.argmax(Q[:, 0] * math.cos(t) + Q[:, 1] * math.sin(t))][:2] * .94, low if a == 0 else top * .55) for t in np.arange(6) * math.tau / 6]
    pts += [tuple(P[np.argmax(P[:, 2] + P[:, 0] * u + P[:, 1] * v)]) for u, v in ((.12, 0), (-.12, .1), (0, -.12))]
    return [tuple(round(float(v)) for v in p) for p in pts]


def seamless(f):
    """Mirror a picture so that it repeats without a seam."""
    a = np.array(f.resize((128, 128)))
    a = np.concatenate([a, a[:, ::-1]], 1)
    return K.Image.fromarray(np.concatenate([a, a[::-1]], 0))


def panel(photo, light, colour=(1, 1, 1), foot=(70, 50, 34)):
    """Inside wall, one floor high: boards with a skirting below and a plate below the ceiling. Fits floors at 48 and 176."""
    a = np.array(F_.surface(photo, 256, 128, light, colour, part=(0, 0, 1, .5))).astype(float)
    t = np.array(F_.dyed("rough_wood", foot, 128, 256, part=(0, 0, .5, 1)).rotate(90, expand=True)).astype(float)
    for y0, y1 in ((14, 25), (117, 128)):
        a[y0:y1] = t[y0:y1]
        a[y1:y1 + 4] = a[y1:y1 + 4] * np.linspace(.55, 1, len(a[y1:y1 + 4]))[:, None, None]
        a[y0 - 1] *= .6
    return K.Image.fromarray(np.roll(a, -48, 0).clip(0, 255).astype(np.uint8))


LOGS = ([(x, y, z) for x in (-80, 80) for y, z in ((-70, 0), (70, 0), (-70, 40), (70, 40), (-24, 122), (24, 122))],)
TENT = ([(x, y, z) for x in (-80, 80) for y, z in ((-70, 0), (70, 0), (0, 108))],)
CANOE = (cube(-90, -34, -4, 90, 34, 30),)
CAR = ([(-y, x, z) for x, z in ((-112, 0), (112, 0), (-112, 40), (112, 46), (-58, 76), (54, 80)) for y in (-44, 44)],)
ROCKS = (("rock_moss_set_01", 0), ("rock_moss_set_01", 3), ("rock_moss_set_02", 1), ("rock_moss_set_01", 4), ("rock_moss_set_02", 0), ("rock_moss_set_01", 1), ("rock_moss_set_02", 2), ("boulder_01", None))


class Kit:
    """Textures it expects in the world: planks, trunk, eaves, thatch, gable, base, hutin. Name others through `tex`."""

    def __init__(self, w, rocks=ROCKS, **tex):
        self.w, self.m, self.rocks, self.huts, self.lodges = w, w.m, rocks, [], []
        self.tex = {**{k: k for k in ("planks", "trunk", "eaves", "thatch", "gable", "base", "hutin")}, **tex}

    def H(self, x, y):
        return self.w.ground(x, y)[0]

    def surface(self, name, photo, size=256, scale=1.0, light=1.0, colour=(1, 1, 1), sat=1.0, **kv):
        """World texture from a Poly Haven photograph."""
        self.w.add(name, F_.surface(photo, size, size, light, colour, sat, **kv), scale)

    def board(self, x0, y0, z0, x1, y1, z1, tex=None, to=None, **sides):
        m = self.m
        m.box(x0, y0, z0, x1, y1, z1, {"*": tex or self.tex["planks"], **sides}, m.detail if to is None else to)

    def post(self, x, y, top, r=6, foot=None):
        m = self.m
        m.cyl("z", x, y, r, (self.H(x, y) if foot is None else foot) - 20, top, {"*": self.tex["trunk"], "bottom": "NULL"}, 6, to=m.small)

    def hanging(self, x, y0, y1, z, dip=34, half=52, n=11):
        """Rope bridge along y."""
        w, m = self.w, self.m
        ln, mid = y1 - y0, (y0 + y1) / 2
        top = lambda y: z - dip * max(0, 1 - (2 * (y - mid) / ln) ** 2)  # noqa: E731
        ys = [round(y0 + ln * i / n) for i in range(n + 1)]
        for a, b in zip(ys, ys[1:]):
            m.plank("x", (a, round(top(a))), (b, round(top(b))), x - half, x + half, self.tex["planks"], 6, to=m.detail)
            for s in (-1, 1):
                m.plank("x", (a, round(top(a)) + 38), (b, round(top(b)) + 38), x + s * half - 2, x + s * half + 2, "NULL", 38, to=m.small)
        w.simple.setdefault(f"bridge{round(ln)}", SH.far_bridgeside(ln, dip))
        for s in (-1, 1):
            w.model(f"bridge{round(ln)}", lambda: SH.bridgeside(ln, 40, 12, 9, dip), x + s * half, mid, z, 90, (0, 0, 150))
        for y in (y0, y1):
            for s in (-1, 1):
                m.cyl("z", x + s * (half + 12), y, 11, self.H(x + s * 64, y) - 40, z + 92, {"*": self.tex["trunk"], "bottom": "NULL"}, 7, 9, to=m.detail)
        w.ban(x, mid, 60)
        for y in range(int(y0) - 80, int(y1) + 81, 80):
            w.ban(x, y, 74)

    def walkway(self, *pts, wide=36, thick=7):
        """Boards on stilts from point to point, along x or y."""
        w, m = self.w, self.m
        for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
            if abs(x1 - x0) > abs(y1 - y0):
                a, b = sorted(((x0, z0), (x1, z1)))
                m.plank("y", a, b, y0 - wide, y0 + wide, {"*": self.tex["planks"]}, thick, to=m.detail)
            else:
                a, b = sorted(((y0, z0), (y1, z1)))
                m.plank("x", a, b, x0 - wide, x0 + wide, {"*": self.tex["planks"]}, thick, to=m.detail)
            n = max(1, int(math.dist((x0, y0), (x1, y1)) // 150))
            for i in range(n + 1):
                t = i / n
                x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
                w.ban(x, y, wide + 24)
                if self.H(x, y) < z - 20:
                    for s in (-1, 1):
                        self.post(x + s * wide * .8 * (abs(y1 - y0) >= abs(x1 - x0)), y + s * wide * .8 * (abs(x1 - x0) > abs(y1 - y0)), z - thick, 5)

    def thing(self, name, mesh, x, y, yaw, boxes, lift=(0, 0, 150), r=90, dz=0, sink=0, on="ground"):
        w = self.w
        z = round(min(self.H(x + sink * a, y + sink * b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))) + dz
        w.model(name, mesh, x, y, z, yaw, lift)
        for b in boxes:
            w.ghosthull(w.turned(x, y, yaw, [(p[0], p[1], z + p[2]) for p in b]))
        P = [(p[0], p[1]) for b in boxes for p in b]
        if P:
            w.footprint(name, w.turned2(x, y, yaw, J.outline(P)), z, on)
        w.ban(x, y, r)

    def drums(self, x, y, k=0):
        spots = (((0, 0), (46, 8), (18, 46)), ((0, 0), (4, 48)), ((0, 0), (46, -8)))[k]
        pick = lambda i: ("Barrel_01", "barrel_03", "Barrel_01", "barrel_03")[(i + k) % 4]  # noqa: E731
        self.thing(f"drums{k}", lambda: A.join(*[A.fit(pick(i), -10, 42, 42, 66, turn=70 * i + 40 * k, at=(a - 21, b - 21, 0), size=128) for i, (a, b) in enumerate(spots)]), x, y, k * 40, [cube(a - 19, b - 19, 0, a + 19, b + 19, 66) for a, b in spots], (20, 20, 130), 80)

    def tent(self, x, y, yaw, k=0):
        w = self.w
        w.middle.setdefault(f"tent{k}", A.low(SH.tent(("canvas", "canvas2")[k]), 60, f"tentfar{k}"))
        self.thing(f"tent{k}", lambda: SH.tent(("canvas", "canvas2")[k]), x, y, yaw, TENT, (0, 0, 170), 110)

    def canoe(self, x, y, yaw, k=0, z=None):
        w = self.w
        d = 0 if z is None else z - round(self.H(x, y))
        c = lambda: SH.canoe(((70, 110, 150), (168, 70, 48), (190, 150, 70))[k])  # noqa: E731
        if f"canoe{k}" not in w.middle:
            w.middle[f"canoe{k}"] = A.low(c(), 70, f"canoefar{k}")
        self.thing(f"canoe{k}", c, x, y, yaw, CANOE, (0, 0, 120), 90, d, on="ground" if z is None else "water")

    def logs(self, x, y, yaw):
        self.w.middle["logpile"] = self.w.simple["logpile"] = SH.far_logpile()
        self.thing("logpile", SH.logpile, x, y, yaw, LOGS, (0, 0, 180), 110)

    def stone(self, x, y, s, seed, yaw=0):
        """Scanned boulder to hide behind."""
        w = self.w
        n, pick = self.rocks[seed % len(self.rocks)]
        q = lambda k=110: A.fit(n, k, s * 2.2, s * 1.8, s * 1.32, pick=pick, at=(-s * 1.1, -s * .9, 0))  # noqa: E731
        name = f"stone{seed % len(self.rocks)}_{s}"
        if name not in w.simple:
            w.simple[name] = w.middle[name] = q(40)
        self.thing(name, q, x, y, yaw, [solidof(q(), -20)], (0, 0, 150), s + 20, -9, s * .55, "earth")

    def deadtree(self, x, y, yaw, ln=520):
        """Scanned dead trunk across the way."""
        w = self.w
        q = lambda k=300: A.fit("dead_tree_trunk_02", k, ln, at=(-ln / 2, -ln * .12, 0))  # noqa: E731
        w.middle["deadtree"] = w.simple["deadtree"] = q(110)
        self.thing("deadtree", q, x, y, yaw, [cube(-ln * .47, -24, -10, ln * .30, 24, 46)], (0, 0, 120), 120, -6, 60, "earth")

    def hut(self, x, y, z, a, b, doors, wall, roof, shut, rails=(), h=132, rise=70, wood="timber", inside=None, lamp=190, top=420):
        """House on stilts, open to walk in: a x b, floor at z. Every one has its own walls, roof and shutters."""
        w, m = self.w, self.m
        inside = inside or self.tex["hutin"]
        x0, y0, x1, y1 = x - a // 2, y - b // 2, x + a // 2, y + b // 2
        self.board(x0 - 34, y0 - 34, z - 8, x1 + 34, y1 + 34, z)
        inner = {"south": "north", "north": "south", "west": "east", "east": "west"}
        for s, p, q in (("south", x0, x1), ("north", x0, x1), ("west", y0, y1), ("east", y0, y1)):
            at = {"south": y0, "north": y1 - 6, "west": x0, "east": x1 - 6}[s]

            def part(lo, hi, z0, z1):
                if s in ("south", "north"):
                    self.board(lo, at, z0, hi, at + 6, z1, wall, **{inner[s]: inside})
                else:
                    self.board(at, lo, z0, at + 6, hi, z1, wall, **{inner[s]: inside})
            if s in "west east":
                p, q = p + 6, q - 6
            mid, kind = (p + q) // 2, doors.get(s)
            if kind == "door":
                part(p, mid - 28, z, z + h), part(mid + 28, q, z, z + h), part(mid - 28, mid + 28, z + 96, z + h)
            elif kind == "window":
                part(p, mid - 24, z, z + h), part(mid + 24, q, z, z + h), part(mid - 24, mid + 24, z, z + 42), part(mid - 24, mid + 24, z + 88, z + h)
            else:
                part(p, q, z, z + h)
            if s in rails:
                e = {"south": (x0 - 32, y0 - 32, x1 + 32, y0 - 27), "north": (x0 - 32, y1 + 27, x1 + 32, y1 + 32), "west": (x0 - 32, y0 - 32, x0 - 27, y1 + 32), "east": (x1 + 27, y0 - 32, x1 + 32, y1 + 32)}[s]
                m.box(e[0], e[1], z, e[2], e[3], z + 38, "CLIP", m.world)
        gaps = [(s, -28, 28, 0, 96) if k == "door" else (s, -24, 24, 42, 88) for s, k in doors.items()]
        w.indoor = True
        w.model("trim" + J.key(a - 12, b - 12, gaps), lambda: J.trim(a - 12, b - 12, h, gaps, rail=38, step=64), x, y, z)
        w.indoor = False
        w.footprint(f"hut{len(self.huts)}", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, "stilts")
        w.light(x, y, z + h - 22, lamp, (255, 206, 140))                                                  # an oil lamp's worth of light
        under = z - round(min(self.H(u, v) for u in (x0, x1) for v in (y0, y1))) + 16
        name = f"house{len(self.huts)}"
        self.huts.append(name)
        make = lambda far: T.cabin(a, b, h, doors, roof, wood, shut, rise, 30, under, rails, 34, len(name) * 7 + len(self.huts), far)  # noqa: E731
        w.middle[name], w.simple[name] = make(1), make(2)
        w.model(name, lambda: make(0), x, y, z)
        ridge, ends = ([(x0, y), (x1, y)], ("east", "west")) if a >= b else ([(x, y0), (x, y1)], ("south", "north"))
        m.hull([(u, v, z + h) for u in (x0, x1) for v in (y0, y1)] + [(*p, z + h + rise - 3) for p in ridge], {"bottom": self.tex["eaves"], "*": "NULL", ends[0]: wall, ends[1]: wall}, m.detail)
        m.box(x0 - 22, y0 - 22, z + h + 24, x1 + 22, y1 + 22, top, "CLIP", m.world)                      # the roof carries nobody
        w.ban(x, y, max(a, b) / 2 + 70)
        w.whole.append((x0 - 40, y0 - 40, z + 100, x1 + 40, y1 + 40, z + h + rise + 10))

    def car(self, x, y, yaw):
        """Car under a dust sheet."""
        w = self.w
        w.middle["car"] = w.simple["car"] = A.fit("covered_car", 300, D=236, turn=0, at=(-49, -118, 8), pick=4)
        self.thing("car", lambda: A.fit("covered_car", 1000, D=236, turn=0, at=(-49, -118, 0)), x, y, yaw, CAR, (0, 0, 220), 150)

    def lodge(self, cx, cy, plans, z, porch=(), rise=330, chimney=None, **kv):
        """Outside of a big timber house around rooms made with w.flat(cx, cy, *plans, z=z): roof along x, stone base, porch posts, beams inside.
        Call it right after w.flat. porch: (side -1 or 1, places of the posts from the middle, gap without a rail)."""
        w, m = self.w, self.m
        W_, D_ = max(map(len, plans[0].split())) * 40, len(plans[0].split()) * 40
        X0, Y0 = round(cx * 80 - HALF), round(cy * 80 - HALF)
        X1, Y1 = X0 + W_, Y0 + D_
        CX, CY, hx, hy = (X0 + X1) // 2, (Y0 + Y1) // 2, W_ // 2, D_ // 2
        EV = z + 128 * (len(plans) - 1) + 114 + 10                       # height of the eaves
        name = f"lodge{len(self.lodges) or ''}"
        self.lodges.append(name)
        for y0, y1, up in ((Y0 - 70, CY, 1), (CY, Y1 + 70, -1)):                                        # under the reed: boards that keep the rain and the sun out
            lo, hi = (EV - 12, EV - 12 + rise) if up > 0 else (EV - 12 + rise, EV - 12)
            m.prism("x", [(y0, lo), (y1, hi), (y1, hi + 8), (y0, lo + 8)], X0 - 56, X1 + 56, {"*": self.tex["eaves"], "top": self.tex["thatch"]}, m.detail)
        m.hull([(x, y, z) for x in (X0, X1) for y, z in ((Y0, EV), (Y1, EV), (CY, EV + rise - 60))], "CLIP", m.world)          # nobody in the attic
        for x in (X0, X1 - 8):
            m.prism("x", [(Y0, EV), (Y1, EV), (CY, EV + rise - 46)], x, x + 8, {"*": self.tex["gable"], "bottom": "NULL"}, m.detail)
        for s, xs, gap in porch:
            for x in xs:
                m.cyl("z", CX + x, CY + s * (hy + 54), 9, z - 28, EV - 16, {"*": self.tex["trunk"], "bottom": "NULL"}, 6, to=m.detail)
            for p, q in zip(xs, xs[1:]):
                if not gap[0] < (p + q) / 2 < gap[1]:
                    m.box(CX + p, CY + s * (hy + 54) - 3, z, CX + q, CY + s * (hy + 54) + 3, z + 38, "CLIP", m.world)
        self.board(X0 - 50, Y0 - 72, z - 24, X1 + 50, Y0, z, bottom="NULL")                          # the porch
        for side, ((ax, ay, _), (ox, oy, _)) in T.SIDES.items():                                       # stone base, open at the doors
            hl, off = (hx, hy) if ax else (hy, hx)
            p = -hl - 9
            for lo, hi in sorted((t - wide / 2 - 9, t + wide / 2 + 9) for sd, t, wide, c in T.spots(plans[0]) if sd == side and c == "E") + [(hl + 9, 0)]:
                u, v = sorted((round(ax * p + ay * p), round(ax * lo + ay * lo)))
                r_ = (CX + u, CY + min(oy * off, oy * (off + 9)), CX + v, CY + max(oy * off, oy * (off + 9))) if ax else (CX + min(ox * off, ox * (off + 9)), CY + u, CX + max(ox * off, ox * (off + 9)), CY + v)
                m.box(r_[0], r_[1], z - 28, r_[2], r_[3], z + 44, {"*": self.tex["base"], "bottom": "NULL"}, m.detail)
                p = hi
        make = lambda far: T.lodge(W_, D_, plans, porch=porch, far=far, rise=rise, **kv)  # noqa: E731
        w.middle[name], w.simple[name] = make(1), make(2)
        w.model(name, lambda: make(0), CX, CY, z)
        if chimney:
            u, v = CX + chimney[0], CY + chimney[1]
            m.box(u, v, EV + 170, u + 70, v + 60, EV + rise + 70, {"*": self.tex["base"], "bottom": "NULL"}, m.detail), m.box(u - 6, v - 6, EV + rise + 70, u + 76, v + 66, EV + rise + 82, {"*": self.tex["base"]}, m.detail)
        w.whole.append((X0 - 60, Y0 - 74, EV - 20, X1 + 60, Y1 + 74, EV + rise + 10))
        w.indoor = True
        for q in list(w.zones):                                                                        # beams under the ceilings, linings in the doorways
            if not (X0 <= q.x0 and q.x1 <= X1 and Y0 <= q.y0 and q.y1 <= Y1):
                continue
            dx, dy, hh = q.x1 - q.x0, q.y1 - q.y0, q.z1 - q.z0
            if hh == 114:
                gaps = J.openings(q, w.zones)
                w.model("trim" + J.key(dx, dy, gaps), lambda: J.trim(dx, dy, 114, gaps), (q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2, q.z0)
            if hh == 114 and max(dx, dy) >= 160:
                w.model(f"joist{dx}x{dy}", lambda: T.joists(dx, dy, 114), (q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2, q.z0)
            elif hh == 100:
                a_, b_ = max(dx, dy), min(dx, dy)
                w.model(f"lining{a_}x{b_}", lambda: T.joists(a_, b_, 100, door=True), (q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2, q.z0, 0 if dx >= dy else 90)
        w.indoor = False
        return X0, Y0, X1, Y1
