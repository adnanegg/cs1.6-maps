"""ships.py: wooden ships that people walk through. A hull is bent out of real blocks, plank by plank, so it gets the map's own light and shadow; masts, sails, ropes and guns are models.

Ship coordinates: u along the ship (stern -L/2, bow +L/2), v across (port +), z up in the world.
    s = Hull(w, x, y, yaw, L, B, keel, deck, ...)      planks, decks, castles: s.sides(), s.floor(z, ...), s.wall(u, z0, z1, holes), s.box(...)
Every solid is a convex block; holes are rectangles in (u, z)."""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect
from shapely.ops import unary_union
from mapkit import hull_faces
from town import merged, triangles


def slab(w, W, D, tex, to=None):
    """Convex outline W (whole numbers, in order around) with the thickness D. Leaves are cut into triangles where rounding has bent them."""
    W = [p for i, p in enumerate(W) if p != W[i - 1]]
    if len(W) < 3:
        return
    N = [np.cross(np.subtract(W[i], W[0]), np.subtract(W[i + 1], W[0])).astype(float) for i in range(1, len(W) - 1)]
    N = [n / np.linalg.norm(n) for n in N if np.linalg.norm(n) > 1e-6]
    bend = min((float(a @ b) for a in N for b in N), default=1)
    flat = all(abs(np.dot(np.subtract(p, W[0]), N[0])) < 1e-9 for p in W) if N else True
    for q in ([W] if flat or bend < .98 else [[W[0], W[i], W[i + 1]] for i in range(1, len(W) - 1)]):
        n = sum(np.cross(np.subtract(q[i], q[0]), np.subtract(q[i + 1], q[0])) for i in range(1, len(q) - 1)).astype(float)   # corners may lie on one line
        if np.linalg.norm(n) >= 8 and abs(np.dot(n, D)) / np.linalg.norm(n) >= 1.2:
            w.m.hull(sorted({*q, *[tuple(int(c + e) for c, e in zip(p, D)) for p in q]}), tex, w.m.detail if to is None else to)


def ladder(w, x, y, z0, z1, yaw, wide=40):
    """Ladder that hangs on a ship or a pier: a model to look at and something to climb. Its face is at the plan position and looks to yaw."""
    import pirate as R
    X, Y = w.P(x, y)
    h = round((z1 - z0) / 8) * 8
    if f"ladder{h}" not in w.middle:
        w.middle[f"ladder{h}"] = w.simple[f"ladder{h}"] = R.ladder(h, wide, lite=True)
    w.model(f"ladder{h}", lambda: R.ladder(h, wide), X, Y, z1 - h, yaw - 90)
    b = []
    w.m.hull([tuple(map(round, p)) for p in w.turned(X, Y, yaw - 90, [(i, j, k) for i in (-wide / 2, wide / 2) for j in (0, 10) for k in (z0, z1 + 2)])], "AAATRIGGER", b)
    w.m.ent("func_ladder", b)
    w.meta.setdefault("ladders", []).append((X, Y, z0, z1, yaw))


def lump(w, P, tex, rnd, to=None, flat=False, near=.985):
    """Any convex block of whole numbers; corners move a little until no two sides are almost, but not quite, in one plane. flat: the foot stays level.
    near: cosine of the smallest angle allowed between two sides; tall towers need .998."""
    foot = min(p[2] for p in P)
    for t in range(60):
        Q = sorted({tuple(round(c + (rnd.uniform(-t, t) if t else 0)) for c in p) for p in P})
        if flat:                                                               # and nobody sees it: only x and y may move
            Q = sorted({(*(round(c + (rnd.uniform(-t, t) if t else 0)) for c in p[:2]), round(p[2] + (rnd.uniform(-t, t) if t and p[2] > foot else 0))) for p in P})
        N = [np.array(n, float) / math.sqrt(sum(v * v for v in n)) for n, _ in hull_faces(Q)]
        if all(a is b or a @ b < near for a in N for b in N):
            w.m.hull(Q, tex, w.m.detail if to is None else to)
            return
    print("lump: no shape found, left out at", [round(c) for c in P[0]])


def pier(w, *pts, wide=92, tex="planks", trim="trunk", every=170, posts=True, rail=None, tall=16):
    """Boardwalk on piles from place to place (plan positions, any direction): (x, y, z)."""
    if getattr(w, "piers_drawn", False) and not getattr(w.m, "tape", None):                 # w.piers_drawn = True: the boards as models (drawn.py)
        with w.drawn("piers"):
            return pier(w, *pts, wide=wide, tex=tex, trim=trim, every=every, posts=posts, rail=rail, tall=tall)
    P = [(*w.P(x, y), z) for x, y, z in pts]
    for (x0, y0, z0), (x1, y1, z1) in zip(P, P[1:]):
        L = math.dist((x0, y0), (x1, y1))
        w.meta.setdefault("boards", []).append(((x0, y0, z0), (x1, y1, z1)))
        dx, dy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -dy * wide / 2, dx * wide / 2
        e = min(wide / 2, 30) if z0 == z1 else 0                                  # flat pieces overlap at the bends
        q = [(x0 - dx * e, y0 - dy * e, z0), (x1 + dx * e, y1 + dy * e, z1)]
        slab(w, [tuple(map(round, c)) for c in ((q[0][0] + nx, q[0][1] + ny, z0), (q[0][0] - nx, q[0][1] - ny, z0), (q[1][0] - nx, q[1][1] - ny, z1), (q[1][0] + nx, q[1][1] + ny, z1))], (0, 0, -7),
             {"*": trim, "top": tex, "bottom": tex})
        k = max(1, round(L / every))
        for i in range(k + 1 if posts else 0):
            t = (i + .5) / (k + 1)
            x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
            g = min((w.ground(x + nx * s, y + ny * s)[0] for s in (-1, 1) if w.heights(x + nx * s, y + ny * s)), default=z)
            if g < z - 24:
                deep = 40 * math.ceil((z - g) / 40)
                name = f"piles{wide}_{deep}"
                w.simple.setdefault(name, piles(wide, deep, True))
                w.model(name, lambda: piles(wide, deep), x, y, z - 7, round(math.degrees(math.atan2(dy, dx))))


def piles(wide, deep, far=False):
    """Two piles and the beam between them; the boards lie on z = 0. far: three-sided, without the beam."""
    import pirate as R
    m = R.Mesh()
    R.use(m, "wood")
    for s in (-1, 1):
        m.tube("wood", [(0, s * wide * .43, -deep - 8), (0, s * wide * .43, -1)], [6.5, 5.5], 3 if far else 5, 1, 90)
    if far:
        return m
    R.bar(m, "wood", -4, -wide / 2, -9, 4, wide / 2, 0, "nsewb")
    return m


class Hull:
    def __init__(self, w, x, y, yaw, L, B, keel, deck, sheer=(60, 90), bulwark=40, castle=None, transom=.64, bow=2.3, skin="hullwood", lining="holdwood", trim="wale", step=80, thick=8, flip=False):
        self.w, self.L, self.B, self.keel, self.deck, self.sheer, self.bulwark = w, L, B, keel, deck, sheer, bulwark
        self.at, self.yaw = w.P(x, y), yaw
        self.castle, self.transom, self.bow = castle, transom, bow                    # castle = (u where it ends, height of its top)
        self.skin, self.lining, self.trim, self.thick = skin, lining, trim, thick
        n = round(L / step)
        self.us = [-L / 2 + L * i / n for i in range(n + 1)]
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        top = flip + deck + bulwark if flip is not False else 0                      # flip = height at which a hull lies upside down
        self.T = lambda u, v, z: (round(self.at[0] + u * c - v * s), round(self.at[1] + u * s + v * c), round(z if flip is False else top - z))

    # ------------------------------------------------------------ the shape
    def plan(self, u):
        """Greatest half width at u."""
        t = 2 * u / self.L
        if t > .05:
            return self.B * max(0.0, 1 - ((t - .05) / .95) ** self.bow)
        return self.B * (1 - (1 - self.transom) * ((.05 - t) / 1.05) ** 2.2)

    def bottom(self, u):
        t = 2 * u / self.L
        return self.keel + (max(0, t - .62) / .38) ** 2 * (self.deck - self.keel) * .62 + (max(0, -t - .8) / .2) ** 2 * (self.deck - self.keel) * .25

    def rail(self, u):
        """Top edge of the planking."""
        t = 2 * u / self.L
        return self.deck + self.bulwark + (self.sheer[1] * max(0, (t - .2) / .8) ** 2 + self.sheer[0] * max(0, (-t - .2) / .8) ** 2)

    def half(self, u, z):
        a, b = self.bottom(u), self.rail(u)
        s = min(1.25, max(0, (z - a) / (b - a)))
        k = math.sqrt(1 - (1 - s / .5) ** 2) if s < .5 else 1 - .12 * (s - .5) / .5
        return self.plan(u) * k

    # ------------------------------------------------------------ blocks
    def hull(self, P, tex, to=None):
        P = {self.T(*p) for p in P}
        if len(P) < 4 or np.linalg.matrix_rank(np.array(list(P), float) - np.array(next(iter(P)), float), tol=1.5) < 3:
            return
        self.w.m.hull(sorted(P), tex, self.w.m.detail if to is None else to)

    def slab(self, Q, d, tex, to=None):
        """Board: a convex outline Q (in order around) and the same outline moved by d. Whole numbers, and every side is truly flat."""
        a, b = self.T(*d), self.T(0, 0, 0)
        slab(self.w, [self.T(*q) for q in Q], tuple(int(i - j) for i, j in zip(a, b)), tex, to)

    def box(self, u0, v0, z0, u1, v1, z1, tex, to=None):
        self.hull([(u, v, z) for u in (u0, u1) for v in (v0, v1) for z in (z0, z1)], tex, to)

    def strips(self, rows, holes=(), cut=lambda u, z: False, us=None, tex=None, to=None):
        """Planking of both sides between the heights rows(u); holes = (side 1 or -1 or 0, u0, u1, z0, z1)."""
        us = us or self.us
        for side in (1, -1):
            for u0, u1 in zip(us, us[1:]):
                R0, R1 = rows(u0), rows(u1)
                for i in range(len(R0) - 1):
                    zm = (R0[i] + R0[i + 1] + R1[i] + R1[i + 1]) / 4
                    if cut((u0 + u1) / 2, zm, side):
                        continue
                    lo, hi = min(R0[i], R1[i]), max(R0[i + 1], R1[i + 1])
                    here = [h for h in holes if h[0] in (0, side) and h[1] < u1 - 1 and h[2] > u0 + 1 and h[3] < hi - 1 and h[4] > lo + 1]
                    z = lambda f, g: (R0[i] + (R0[i + 1] - R0[i]) * g) * (1 - f) + (R1[i] + (R1[i + 1] - R1[i]) * g) * f  # noqa: E731
                    cells = [(0, 0, 1, 1)]
                    if here:                                             # what stays of the plank around the holes
                        rest = rect(0, 0, 1, 1)
                        for h in here:
                            f0, f1 = max(0, (h[1] - u0) / (u1 - u0)), min(1, (h[2] - u0) / (u1 - u0))
                            f0, f1 = 0 if f0 < .09 else f0, 1 if f1 > .91 else f1       # no slivers of plank
                            fm = (f0 + f1) / 2
                            a, b = z(fm, 0), z(fm, 1)
                            rest = rest.difference(rect(f0, max(0, (h[3] - a) / (b - a)), f1, min(1, (h[4] - a) / (b - a))))
                        cells = []
                        fs = sorted({0, 1, *[c[0] for g in getattr(rest, "geoms", [rest]) if not g.is_empty for c in g.exterior.coords]})
                        for f0, f1 in zip(fs, fs[1:]):
                            col = rest.intersection(rect(f0, 0, f1, 1))
                            for g in getattr(col, "geoms", [col]):
                                if g.area > .002:
                                    b = g.bounds
                                    cells.append((b[0], b[1], b[2], b[3]))
                    for f0, g0, f1, g1 in cells:
                        P = []
                        for f, gs in ((f0, (g0, g1)), (f1, (g1, g0))):
                            u = u0 + (u1 - u0) * f
                            for g in gs:
                                zz = z(f, g)
                                # on a straight plank, so that neighbours share their edges
                                y0 = self.half(u0, R0[i]) * (1 - g) + self.half(u0, R0[i + 1]) * g
                                y1 = self.half(u1, R1[i]) * (1 - g) + self.half(u1, R1[i + 1]) * g
                                y = y0 * (1 - f) + y1 * f
                                P.append((u, side * y, zz))
                        self.slab(P, (0, -side * self.thick, 0), tex or self.dress(side, blind=self.blind((u0 + u1) / 2, zm), edge=self.trim if here or i == len(R0) - 2 or any(cut(c, zm, side) for c in (u0 - 30, u1 + 30)) else "NULL"), self.w.m.ghostly if to is None else to)

    blind = staticmethod(lambda u, z: False)                                                  # where nobody ever sees the inside

    def dress(self, side, edge="NULL", blind=False):
        """Outside skin, inside lining, and what the narrow sides of a plank show."""
        a = math.radians(self.yaw + 90 * side)
        x, y = math.cos(a), math.sin(a)
        return lambda n: self.skin if n[0] * x + n[1] * y > .08 else ("NULL" if blind else self.lining) if n[0] * x + n[1] * y < -.08 else edge

    def sides(self, holes=(), cut=lambda u, z, side: False, shares=(0, .13, .34, .62, 1)):
        self.strips(lambda u: [self.bottom(u) + (self.rail(u) - self.bottom(u)) * s for s in shares], holes, cut)
        self.strips(lambda u: [self.bottom(u) + (self.rail(u) - self.bottom(u)) * s for s in (0, .2, .6, 1)], holes, cut, self.us[::2] if len(self.us) % 2 else [*self.us[::2], self.us[-1]], "CLIP", self.w.m.world)
        if self.castle:
            end, top = self.castle
            us = [u for u in self.us if u < end - 12] + [end]
            self.strips(lambda u: [self.rail(u), (self.rail(u) + top) / 2, top], [h for h in holes if h[4] > self.deck], cut, us)
            self.strips(lambda u: [self.rail(u), top], [h for h in holes if h[4] > self.deck], cut, us, "CLIP", self.w.m.world)
        u = -self.L / 2                                                                      # flat stern
        top = self.castle[1] if self.castle else self.rail(u)
        r_ = self.rail(u)
        zs = [self.bottom(u) + (r_ - self.bottom(u)) * k for k in shares] + ([(r_ + top) / 2, top] if self.castle else [])
        shape = Polygon([(self.half(u, z) + .6, z) for z in zs] + [(-self.half(u, z) - .6, z) for z in reversed(zs)]).buffer(0)
        for h in holes:
            if h[0] == "stern":
                shape = shape.difference(rect(h[1], h[3], h[2], h[4]))
        self.sheet(shape, lambda v, z: (u - 1, v, z), (self.thick, 0, 0), self.ends(-1))

    def ends(self, way):
        a = math.radians(self.yaw + (0 if way > 0 else 180))
        x, y = math.cos(a), math.sin(a)
        o, i = {(1, 0): ("east", "west"), (-1, 0): ("west", "east"), (0, 1): ("north", "south"), (0, -1): ("south", "north")}[(round(math.copysign(1, x)), 0) if abs(x) > abs(y) else (0, round(math.copysign(1, y)))]
        return {"*": self.trim, o: self.skin, i: self.lining}

    def sheet(self, shape, a, d, tex, to=None):
        """A flat board of any outline: the places a(p, q), and the same moved by d."""
        for g in getattr(shape, "geoms", [shape]):
            if g.area < 40:
                continue
            g = Polygon([(round(x), round(y)) for x, y in g.exterior.coords], [[(round(x), round(y)) for x, y in r.coords] for r in g.interiors]).buffer(0)
            for q in getattr(g, "geoms", [g]):
                if q.area > 40:
                    T_ = triangles(q)
                    for P in merged(T_) if d[2] or self.yaw % 90 == 0 else T_:
                        self.slab([a(*p) for p in P], d, tex, to)

    def outline(self, z, u0=None, u1=None, slack=5):
        u0, u1 = -self.L / 2 + 4 if u0 is None else u0, self.L / 2 if u1 is None else u1
        us = [u0] + [u for u in self.us if u0 + 4 < u < u1 - 4] + [u1]
        P = [(u, max(0, self.half(u, z) - slack)) for u in us]
        return Polygon([(u, -v) for u, v in P] + [(u, v) for u, v in reversed(P)]).buffer(0)

    def floor(self, z, tex="deckwood", under=None, u0=None, u1=None, holes=(), thick=8, beams=0, plate=False):
        """Deck at height z, cut to the hull; holes = (u0, v0, u1, v1). plate: a second deck that nobody sees, as an entity with a collision tree of its own:
        for decks where the compiler loses the collision of the first one (lab/sink.py finds them)."""
        shape = self.outline(z - 1, u0, u1)
        for h in holes:
            shape = shape.difference(rect(*h))
        self.sheet(shape, lambda u, v: (u, v, z), (0, 0, -thick), {"*": self.trim, "top": tex, "bottom": under or self.lining})
        if plate:
            b = []
            self.sheet(shape, lambda u, v: (u, v, z), (0, 0, -thick), "NULL", b)
            self.w.m.ent("func_wall", b)
        if beams:
            a, b = shape.bounds[0] + 40, shape.bounds[2] - 30
            for i in range(int((b - a) // beams) + 1):
                u = a + i * beams
                y = self.half(u, z - 14) - 8
                if y > 40 and not any(h[0] - 6 < u < h[2] + 6 for h in holes):
                    self.box(u - 5, -y, z - thick - 10, u + 5, y, z - thick, self.trim)

    def wall(self, u, z0, z1, tex=None, holes=(), thick=6, both=None):
        """Bulkhead across the ship; holes = (v0, v1, z0, z1)."""
        zs = [z0 + (z1 - z0) * i / 4 for i in range(5)]
        shape = Polygon([(self.half(u, z) - 5, z) for z in zs] + [(5 - self.half(u, z), z) for z in reversed(zs)]).buffer(0)
        for a, b, c, d in holes:
            shape = shape.difference(rect(a, c, b, d))
        self.sheet(shape, lambda v, z: (u - thick / 2, v, z), (thick, 0, 0), {"*": tex or self.lining})

    def steps(self, u0, u1, z0, z1, v0, v1, tex="deckwood", rise=12):
        """Companion ladder that climbs from u0 to u1. One brush model: its treads do not cut up the map."""
        parts = []
        self._steps(u0, u1, z0, z1, v0, v1, tex, rise, parts)
        self.w.m.ent("func_wall", parts, zhlt_lightflags=2)

    def _steps(self, u0, u1, z0, z1, v0, v1, tex, rise, parts):
        n = max(2, round((z1 - z0) / rise))
        for i in range(1, n):
            z = z0 + (z1 - z0) * i / n
            a, b = u0 + (u1 - u0) * (i - 1) / (n - 1), u0 + (u1 - u0) * i / (n - 1)
            self.box(min(a, b), v0, z - 5, max(a, b), v1, z, tex, parts)
        lo = [(u0, z0), (u1, z1 - (z1 - z0) / n)]
        for v in (v0 - 4, v1):
            self.hull([(u, y, z + d) for u, z in lo for y in (v, v + 4) for d in (-8, 8)], self.trim, parts)
        self.hull([(u, y, z + d) for u, z in lo for y in (v0, v1) for d in (-8, -6)], tex, parts)              # closed at the back: without it the treads look like loose boards in the air

    def keelson(self):
        """Stem post and keel."""
        L2 = self.L / 2
        P = [(u, self.bottom(u)) for u in self.us]                                            # from rib to rib like the planks: a rounder keel leaves slits
        P = [q for k, q in enumerate(P) if k in (0, len(P) - 1) or abs(P[k - 1][1] - 2 * q[1] + P[k + 1][1]) > .5]
        for (a, p), (b, q) in zip(P, P[1:]):
            self.hull([(u, v, z + d) for u, z in ((a - (6 if a == -L2 else 0), p), (b, q)) for v in (-7, 7) for d in (-12, 7)], self.trim)
        self.hull([(u, v, z) for v in (-7, 7) for u, z in ((L2 - 4, self.bottom(L2) - 8), (L2 + 10, self.bottom(L2)), (L2 - 4, self.rail(L2) + 6), (L2 + 16, self.rail(L2) + 14))], self.trim)

    def mast(self, u, z0, top, r=17, tex="mastwood", v=0):
        x, y, _ = self.T(u, v, 0)
        self.w.m.cyl("z", x, y, r, round(z0), round(top), {"*": tex, "bottom": "NULL"}, 10, round(r * .62), to=self.w.m.detail)

    def place(self, u, v):
        """Plan position, for things that are put down with Dress."""
        X, Y, _ = self.T(u, v, 0)
        return X + self.w.middle_at[0], Y + self.w.middle_at[1]
