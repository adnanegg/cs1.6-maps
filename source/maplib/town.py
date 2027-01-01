"""town.py: old towns with crooked streets. Everything is carved out of one solid block, but along any polygon instead of a square grid.

    w = Town(name, title, briefing, middle=(2500, 2600))           # plan coordinates may start at 0; `middle` is moved to the centre of the world
    w.place("well", [(x, y), ...], z, top, wall=, floor=)           # a square: flat, open to the sky at height `top`
    w.lane("dyers", [(x, y, z, width), ...], top)                   # crooked street; where z changes between two points there are steps
    w.inside("shop", [(x, y), ...], z, height, wall, floor, ceil)   # a room, a covered passage, a drain
    w.quarter(x, y, wall)                                           # the house around this spot has this wall; the town is divided between all quarters

Later places win over earlier ones where their floors overlap. What is not carved is solid up to the sky, so houses always hide what is behind them:
that is where the frame rate comes from. Models, furniture, levels of detail and the kit are those of wild.py.
"""
import json
import math
from contextlib import nullcontext
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import polygonize, unary_union, voronoi_diagram
from wild import HALF, SLAB, Wild


class Area:
    def __init__(self, name, poly, z0, z1, wall, floor, ceil, rank, base=None):
        self.name, self.poly, self.z0, self.z1, self.wall, self.floor, self.ceil, self.rank, self.base = name, poly, z0, z1, wall, floor, ceil, rank, base

    @property
    def open(self):
        return self.ceil == "sky"


def snap(p):
    return Polygon([(round(x), round(y)) for x, y in p.exterior.coords[:-1]])


def triangles(p):
    """Triangles of a polygon that use exactly its corners (ear cutting), so that neighbours always fit."""
    if p.interiors:
        out = []
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            out.append([tuple(map(int, c)) for c in shapely.geometry.polygon.orient(t, 1).exterior.coords[:-1]])
        return out
    P = [tuple(map(int, c)) for c in shapely.geometry.polygon.orient(p, 1).exterior.coords[:-1]]
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])  # noqa: E731
    out = []
    while len(P) > 3:
        best = None
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            if cr(a, b, c) <= 0 or any(q not in (a, b, c) and cr(a, b, q) >= 0 and cr(b, c, q) >= 0 and cr(c, a, q) >= 0 for q in P):
                continue
            e = [math.dist(a, b), math.dist(b, c), math.dist(c, a)]
            q = cr(a, b, c) / max(e) ** 2
            if best is None or q > best[0]:
                best = (q, i)
        if best is None:
            break
        i = best[1]
        out.append([P[i - 1], P[i], P[(i + 1) % len(P)]])
        P.pop(i)
    if len(P) == 3 and cr(*P) > 0:
        out.append(P)
    return out


def merged(T):
    """Join triangles to bigger convex pieces: fewer brushes."""
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])  # noqa: E731
    T = [list(t) for t in T]
    again = True
    while again:
        again = False
        at = {}
        for i, t in enumerate(T):
            for a, b in zip(t, t[1:] + t[:1]):
                at[a, b] = i
        for (a, b), i in at.items():
            j = at.get((b, a))
            if j is None or j == i:
                continue
            s, t = T[i], T[j]
            k, l = s.index(b), t.index(a)
            q = s[k:] + s[:k]                     # b ... a
            r = t[l:] + t[:l]                     # a ... b
            u = q + r[1:-1]
            if len(u) == len(set(u)) and len(u) <= 8 and all(cr(u[n - 2], u[n - 1], u[n]) >= 0 for n in range(len(u))):
                T[i] = u
                T.pop(j)
                again = True
                break
    return T


class Town(Wild):
    def __init__(self, name, title, briefing, middle=(0, 0), top=760, bottom=-300, wall="plaster", floor="paving", roof="roofing", **kv):
        super().__init__(name, title, briefing, -9999, top, **kv)
        self.middle_at, self.bottom = middle, bottom
        self.areas2, self.quarters, self.steps_at, self.style = [], [], [], (wall, floor, roof)
        self.cuts, self.edges = [], []
        self.flow, self.along_ = False, {}                                       # flow: the pattern of a wall runs on round its corners (cliffs). Off: every side starts its own (houses)

    # ------------------------------------------------------------ the plan
    def P(self, x, y):
        return round(x - self.middle_at[0]), round(y - self.middle_at[1])

    def _add(self, name, pts, z0, z1, wall, floor, ceil, rank, base=None):
        p = Polygon([self.P(*q[:2]) for q in pts])
        assert p.is_valid and p.area > 100, f"{name}: crossed outline"
        a = Area(name, p, round(z0), round(z1), wall, floor, ceil, rank, base)
        self.areas2.append(a)
        return a

    def place(self, name, pts, z, top, wall=None, floor=None, rank=2):
        return self._add(name, pts, z, top, wall, floor or self.style[1], "sky", rank)

    def roofway(self, name, pts, z, top, floor=None, wall=None):
        """A roof that people walk on: like a place, but it never lowers a street."""
        return self._add(name, pts, z, top, wall, floor or self.style[2], "sky", 0)

    def inside(self, name, pts, z, h, wall, floor, ceil, rank=1):
        return self._add(name, pts, z, z + h, wall, floor, ceil, rank)

    def lane(self, name, pts, top, wall=None, floor=None, ceil="sky", h=None, steps=None, rank=1, rise=8):
        """Street along (x, y, z, width). `top`: height of the sky above it, or None together with h: a covered way of that height."""
        c = np.array([q[:2] for q in pts], float)
        off = []
        for i in range(len(c)):
            d = [(c[i + 1] - c[i]) / np.linalg.norm(c[i + 1] - c[i])] if i < len(c) - 1 else []
            e = [(c[i] - c[i - 1]) / np.linalg.norm(c[i] - c[i - 1])] if i else []
            t = sum(d + e)
            t = t / np.linalg.norm(t)
            n = np.array((-t[1], t[0]))
            k = 1 / max(.6, abs(np.dot(t, (d + e)[0])))
            off.append(n * k * pts[i][3] / 2)
        for i in range(len(c) - 1):
            z0, z1 = pts[i][2], pts[i + 1][2]
            quad = [c[i] - off[i], c[i + 1] - off[i + 1], c[i + 1] + off[i + 1], c[i] + off[i]]
            d = (c[i + 1] - c[i]) / np.linalg.norm(c[i + 1] - c[i])
            n = np.array((-d[1], d[0]))
            if not Polygon(quad).is_valid or min(np.dot(quad[1] - quad[0], d), np.dot(quad[2] - quad[3], d)) < 14:      # a bend tighter than the street is wide
                quad = [c[i] - n * pts[i][3] / 2, c[i + 1] - n * pts[i + 1][3] / 2, c[i + 1] + n * pts[i + 1][3] / 2, c[i] + n * pts[i][3] / 2]
            lo = min(z0, z1)
            a = self._add(f"{name}{i}", quad, lo, top if h is None else max(z0, z1) + h, wall, floor or self.style[1], ceil, rank, abs(z1 - z0))
            if z0 != z1:
                self.steps(quad if z1 > z0 else [quad[1], quad[0], quad[3], quad[2]], z0 if z1 > z0 else z1, max(z0, z1), steps or floor or self.style[1], rise)
        return a

    def steps(self, quad, z0, z1, tex, rise=8):
        """Steps that fill a four-cornered area. They climb from the side quad[0]-quad[3] to the side quad[1]-quad[2]."""
        q = [np.array(self.P(*p), float) for p in quad]
        self.steps_at.append((Polygon([tuple(p) for p in q]).buffer(0), q, z0, z1, tex, rise))

    def quarter(self, x, y, wall, **kv):
        self.quarters.append((*self.P(x, y), wall, kv))

    def cut(self, *pts):
        """Extra line where walls and floors are divided."""
        self.cuts.append(LineString([self.P(*p) for p in pts]))

    # ------------------------------------------------------------ corners
    def blunt(self, nose=44, acute=80, square=0, upto=112, also=()):
        """No razor edges where two streets part: the tip of every wedge of houses sharper than `acute` degrees is cut off, so that a face `nose` wide looks at the crossing.
        square: the same with corners up to `upto` degrees, with a small face of this width (0: they stay). Call it before carve_town(). Covered ways, steps and roofs keep their corners, and so do those between two heights,
        unless `also` names them: (x, y, floor) of a corner that lab/corners.py lists as staying, with the height of the floor that is to go on round it."""
        street = [a for a in self.areas2 if a.open and a.rank]
        other = [a.poly for a in self.areas2 if not (a.open and a.rank)] + [q[0] for q in self.steps_at]
        tree, others = shapely.STRtree([a.poly for a in street]), shapely.STRtree(other)
        U = unary_union([a.poly.buffer(1, join_style=2) for a in street]).simplify(4)
        S = U.envelope.buffer(200, join_style=2).difference(U)
        cut, kept = [], []

        def beside(p):
            here = [street[i] for i in sorted(tree.query(Point(*p)), reverse=True) if street[i].poly.contains(Point(*p))]
            return max(here, key=lambda a: a.rank, default=None)
        for g in getattr(S, "geoms", [S]):
            g = shapely.geometry.polygon.orient(g)
            for ring in (g.exterior, *g.interiors):                              # the houses lie to the left
                C = [np.array(c) for c in ring.coords[:-1]]
                n = len(C)
                for i in range(n):
                    p, v, q = C[i - 1], C[i], C[(i + 1) % n]
                    e = np.zeros(2)
                    if math.dist(v, q) < 30:                                     # a wedge that ends in a face too small to look like one
                        v, q, e = C[i], C[(i + 2) % n], C[(i + 1) % n] - C[i]
                    u1, u2 = p - v, q - (v + e)
                    l1, l2 = np.linalg.norm(u1), np.linalg.norm(u2)
                    if min(l1, l2) < 24:
                        continue
                    u1, u2 = u1 / l1, u2 / l2
                    turn, deg = u2[0] * u1[1] - u2[1] * u1[0], math.degrees(math.acos(max(-1, min(1, float(u1 @ u2)))))
                    if turn <= 0 or deg > (upto if square else acute) or deg < 4 or e.any() and deg > acute:
                        continue
                    wide = nose if deg <= acute else square
                    d = min((wide - np.linalg.norm(e)) / 2 / math.sin(math.radians(deg / 2)), .42 * l1, .42 * l2)
                    if d < 5:
                        continue
                    out = -(u1 + u2) / np.linalg.norm(u1 + u2)
                    T = MultiPoint([v + u1 * d, v + out * 3, v + e + out * 3, v + e + u2 * d]).convex_hull
                    sides = [beside(v + u1 * l1 * .3 - 9 * np.array((u1[1], -u1[0]))), beside(v + e + u2 * l2 * .3 + 9 * np.array((u2[1], -u2[0])))]
                    floor = next((f for x, y, f in also if math.dist((x, y), v) < 12), None)
                    if floor is not None and None not in sides:
                        a = next((x for x in sides if x.z0 + (x.base or 0) == floor), sides[0])
                        cut.append((round(deg), round(v[0]), round(v[1])))
                        self.areas2.append(Area(a.name, T, floor, min(x.z1 for x in sides), a.wall, a.floor, "sky", .45, 0))
                        continue
                    if None in sides or sides[0].z0 != sides[1].z0 or any(a.base for a in sides) or any(other[j].intersects(T.buffer(6)) for j in others.query(T.buffer(6))):
                        kept.append((round(deg), round(v[0]), round(v[1])))
                        continue
                    a = sides[0]
                    cut.append((round(deg), round(v[0]), round(v[1])))
                    self.areas2.append(Area(a.name, T, a.z0, min(x.z1 for x in sides), a.wall, a.floor, "sky", .45, 0))
        sharp = [c for c in kept if c[0] <= acute]
        print(f"corners: {sum(c[0] <= acute for c in cut)} sharp and {sum(c[0] > acute for c in cut)} square ones blunted; {len(sharp)} sharp ones stay (steps, covered ways): {sharp[:12]}")
        self.corners = cut

    # ------------------------------------------------------------ carving
    def divide(self):
        """Overlay of all outlines: self.cells = [(polygon, quarter, [air: (z0, z1, floor, ceil, wall, area)])]"""
        rim = shapely.box(-HALF + 200, -HALF + 200, HALF - 200, HALF - 200)
        box = unary_union([a.poly for a in self.areas2]).envelope.buffer(120, join_style=2).intersection(rim)
        self.box = snap(box)
        homes = [g.intersection(self.box) for g in voronoi_diagram(MultiPoint([q[:2] for q in self.quarters]), envelope=self.box).geoms] if len(self.quarters) > 1 else []
        near = unary_union([a.poly for a in self.areas2])                      # houses are only divided where somebody sees it
        homelines = [h.exterior.intersection(near.buffer(getattr(self, 'house_deep', 26), join_style=2)) for h in homes if not h.is_empty]
        lines = [self.box.exterior, *[a.poly.exterior for a in self.areas2], *self.cuts, *[c.intersection(self.box) for c in homelines]]
        net = shapely.set_precision(unary_union(lines), 4)                      # a grid of 4 units: no slivers, and every crossing is a corner on both sides
        net = self.unbent(shapely.set_precision(unary_union(net), 4))
        faces = [f for f in polygonize(net) if f.area > .5]
        tree = shapely.STRtree([a.poly for a in self.areas2])
        seeds = np.array([q[:2] for q in self.quarters], float).reshape(-1, 2)
        self.cells = []
        for f in faces:
            p = f.representative_point()
            here = [self.areas2[i] for i in sorted(tree.query(p), reverse=True) if self.areas2[i].poly.contains(p)]      # of equal rank the later one wins; the order of the tree itself changes with every new area
            home = int(np.argmin(np.hypot(*(seeds - (p.x, p.y)).T))) if len(seeds) else None
            self.cells.append((f, home, self.stack(here)))
        grid = shapely.STRtree([c[0] for c in self.cells])
        for i, (f, home, air) in enumerate(self.cells):                          # rounding can leave a needle of wall in the middle of a street
            if air or not f.buffer(-3).is_empty:
                continue
            by = sorted(((f.exterior.intersection(self.cells[j][0].exterior).length, j) for j in grid.query(f) if j != i and self.cells[j][2]), reverse=True)
            if sum(b[0] for b in by) > .6 * f.exterior.length:
                self.cells[i] = (f, home, self.cells[by[0][1]][2])
                print("town: needle removed at", [round(v) for v in f.bounds])

    @staticmethod
    def unbent(net, least=.004, step=4):
        """Rounding can bend a straight wall by a hair where another line meets it. The compiler then takes the blocks on both sides for one plane and drops
        a strip of the wall: one sees the sky through it. Such a corner is moved by one step of the grid, away from the straight line."""
        for _ in range(4):
            to, moved = {}, {}
            for g in getattr(net, "geoms", [net]):
                C = [(int(x), int(y)) for x, y in g.coords]
                for a, b in zip(C, C[1:]):
                    to.setdefault(a, set()).add(b), to.setdefault(b, set()).add(a)
            for v, near in to.items():
                for a in near:
                    for c in near:
                        if a < c:
                            p, q = (v[0] - a[0], v[1] - a[1]), (c[0] - v[0], c[1] - v[1])
                            turn = p[0] * q[1] - p[1] * q[0]
                            if turn and p[0] * q[0] + p[1] * q[1] > 0 and abs(turn) < least * math.hypot(*p) * math.hypot(*q):
                                d = (c[1] - a[1], a[0] - c[0]) if turn > 0 else (a[1] - c[1], c[0] - a[0])        # to the outside of the bend
                                moved[v] = (v[0] + math.copysign(step, d[0]), v[1]) if abs(d[0]) > abs(d[1]) else (v[0], v[1] + math.copysign(step, d[1]))
            if not moved:
                break
            print("town:", len(moved), "walls bent by a hair, corrected")
            net = shapely.transform(net, lambda A: np.array([moved.get((int(x), int(y)), (x, y)) for x, y in A], float).reshape(-1, 2))
            net = shapely.set_precision(unary_union(net), 4)
        return net

    @staticmethod
    def stack(here):
        air = []
        for a in sorted(here, key=lambda a: (-a.rank, 0 if a.rank else a.z0)):         # ledges of rank 0 from below to above
            hit = [r for r in air if a.z0 < r[1] and a.z1 > r[0]]
            if not hit:
                air.append((a.z0, a.z1, a))
                continue
            top = max([r[1] for r in hit] + [a.z1])                              # the winner keeps its floor, the highest sky stays
            keep = hit[0][2]
            cap = max([(r[1], r[2]) for r in hit] + [(a.z1, a)], key=lambda q: q[0])[1]
            z0 = max(r[0] for r in hit) if keep.rank else min(r[0] for r in hit)
            q = Area(keep.name, keep.poly, z0, top, keep.wall, keep.floor, cap.ceil, keep.rank, keep.base)
            air = [r for r in air if r not in hit] + [(z0, top, q)]
        return sorted(((z0, z1, a) for z0, z1, a in air), key=lambda r: r[0])

    def carve_town(self):
        m = self.m
        self.divide()
        side = {}
        for i, (f, _, _) in enumerate(self.cells):
            for r in (f.exterior, *f.interiors):
                C = list(r.coords)
                for a, b in zip(C, C[1:]):
                    side.setdefault(frozenset(((int(a[0]), int(a[1])), (int(b[0]), int(b[1])))), []).append(i)
        if self.flow:
            self.unroll(side)
        count, lids = 0, {}
        for i, (f, home, air) in enumerate(self.cells):
            runs, z, under = [], self.bottom, "NULL"
            for z0, z1, a in air:
                if z0 > z:
                    runs.append((z, z0, False, a.floor, under))
                z, under = z1, a.ceil
            if z < self.sky_z:
                runs.append((z, self.sky_z, under == "sky", "NULL", under))
            pieces = self.divided(merged(triangles(f)), i, home, side)
            if getattr(self, "one_sky", True):                                   # the sky over all streets of one height is one lid: a lid for every cell was a quarter of all polygons in wide views
                for r in runs:
                    if r[2]:
                        lids.setdefault(r[:2], []).append(f)
                runs = [r for r in runs if not r[2]]
            for z0, z1, sky, floor, ceil in runs:
                for P in pieces:
                    E = list(zip(P, P[1:] + P[:1]))
                    look, levels = {}, {z0, z1}
                    for a, b in E:
                        for j in side.get(frozenset((a, b)), ()):
                            if j != i:
                                for q0, q1, q in self.cells[j][2]:
                                    lo, hi = max(q0, z0), min(q1, z1)
                                    if hi > lo:
                                        t = q.wall or (self.quarters[home][2] if home is not None else self.style[0])
                                        if isinstance(t, tuple) and t[0] is None:                           # (None, foot, height): the house's own wall above, this foot below
                                            o = self.quarters[home][2] if home is not None else self.style[0]
                                            t = (o[0] if isinstance(o, tuple) else o, *t[1:])
                                            if hi <= q.z0 + (q.base or 0) + t[2] + 8:                         # a low step or quay: all foot
                                                t = (t[1], None, 0)
                                        t, foot, tall = t if isinstance(t, tuple) else (t, None, 0)          # (wall, foot of the wall, its height)
                                        v = look.setdefault((a, b), [])
                                        edge = q.z0 + (q.base or 0) + tall
                                        if foot and lo == q.z0 and not q.open and hi <= edge:                 # below a window: the painted foot goes on
                                            t = foot
                                        if foot and lo == q.z0 and edge < hi - 8 and (q.rank or q.wall):
                                            v += [(lo, edge, foot, q), (edge, hi, t, q)]
                                        else:
                                            v.append((lo, hi, t, q))
                    if sky:
                        self.prism(P, z0, z1, "sky", "sky", {})
                        continue
                    for v in look.values():                                      # a wall that belongs to a shop below and a street above is two blocks
                        for u in v:
                            if len({x[2] for x in v}) > 1 or len(look) > 1 and len({x[2] for w in look.values() for x in w}) > 1:
                                levels |= {u[0], u[1]}
                    levels = sorted(levels)
                    for lo, hi in zip(levels, levels[1:]):
                        tex = {}
                        for e, v in look.items():
                            t = [x[2] for x in v if x[0] < hi and x[1] > lo]
                            if t:
                                tex[e] = t[0]
                        self.prism(P, lo, hi, floor if hi == z1 else "NULL", ceil if lo == z0 else "NULL", tex)
                        count += 1
                    for (a, b), v in look.items():
                        for q in {id(x[3]): x[3] for x in v}.values():
                            z = [x for x in v if x[3] is q]
                            self.edges.append((a, b, min(x[0] for x in z), max(x[1] for x in z), z[-1][2], q, home))
        for (z0, z1), F in lids.items():
            U = unary_union(F).simplify(0)
            for g in getattr(U, "geoms", [U]):
                for P in merged(triangles(g)):
                    self.prism(P, z0, z1, "sky", "sky", {})
        rim = [int(v) for v in self.box.bounds]
        for b in ((rim[0] - 32, rim[1] - 32, self.bottom - 32, rim[2] + 32, rim[3] + 32, self.bottom), (rim[0] - 32, rim[1] - 32, self.sky_z, rim[2] + 32, rim[3] + 32, self.sky_z + 32)):
            m.box(*b, "NULL" if b[2] < 0 else "sky", m.world)
        with self.drawn("steps") if getattr(self, "steps_drawn", False) else nullcontext():       # w.steps_drawn = True: steps out of the water and the like as models
            for q, c, z0, z1, tex, rise in self.steps_at:
                if not rise:                                                         # a smooth slope
                    P = [(round(x), round(y), a) for (x, y), a in zip(c, (z0, z1, z1, z0))]
                    n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
                    off = abs(np.dot(n, np.subtract(P[3], P[0]))) / np.linalg.norm(n)
                    for T in ([P] if off < .01 else [(P[0], P[1], P[2]), (P[0], P[2], P[3])]):       # four corners that are not in one plane give a floor people fall through: two triangles always are
                        m.hull(sorted({(x, y, z) for x, y, a in T for z in (z0 - 8, a)}), {"*": tex, "bottom": "NULL"}, m.detail)
                    for (a, b), (e, f), z in ((c[1::-1], c[2:], z1), (c[:2], c[3:1:-1], z0)):      # the floors at both ends lie on a grid of 4, the slope does not: a sill closes the dark crack
                        a, b, e, f = (np.asarray(v, float) for v in (a, b, e, f))
                        out_ = lambda p, q: p + (p - q) / np.linalg.norm(p - q) * 4  # noqa: E731
                        m.hull([(round(x), round(y), h) for x, y in (a, out_(a, b), out_(e, f), e) for h in (z - 8, z)], {"*": tex, "bottom": "NULL"}, m.detail)
                    continue
                n = max(1, round((z1 - z0) / rise))
                for i in range(n):
                    t0, t1 = i / n, (i + 1) / n
                    a, b = round(z0 + (z1 - z0) * t0), round(z0 + (z1 - z0) * t1)
                    if i == n - 1:
                        t1 += 6 / max(1, min(math.dist(c[0], c[1]), math.dist(c[3], c[2])))         # reaches into the next floor, or a dark crack stays between them
                    p = [c[0] + (c[1] - c[0]) * t0, c[1], c[2], c[3] + (c[2] - c[3]) * t0]
                    p2 = [c[0] + (c[1] - c[0]) * t0, c[0] + (c[1] - c[0]) * t1, c[3] + (c[2] - c[3]) * t1, c[3] + (c[2] - c[3]) * t0]
                    m.hull([(round(x), round(y), z) for x, y in p2 for z in (z0, b)], {"*": tex, "bottom": "NULL"} if isinstance(tex, str) else {"*": tex[1], "top": tex[0], "bottom": "NULL"}, m.detail)       # one picture, or (tread, riser)
        print(f"town: {len(self.cells)} cells, {count} blocks, {len(self.steps_at)} flights of steps")

    def unroll(self, side):
        """Length along the foot of the walls for every side of a cell that shows a wall: self.along_ = {(a, b): length at a}."""
        show = set()
        for i, (f, _, air) in enumerate(self.cells):
            own = [(r[0], r[1]) for r in air]
            C = [(int(x), int(y)) for x, y in shapely.geometry.polygon.orient(f).exterior.coords]
            for a, b in zip(C, C[1:]):
                for j in side.get(frozenset((a, b)), ()):
                    if j != i and any(not any(p <= q0 and q1 <= r for p, r in own) for q0, q1, _ in self.cells[j][2]):
                        show.add((a, b))
        begin, end = {}, {}
        for a, b in show:
            begin.setdefault(a, []).append((a, b)), end.setdefault(b, []).append((a, b))

        def straightest(e, others):
            d = np.subtract(e[1], e[0]) / math.dist(*e)
            return max(others, key=lambda o: d @ np.subtract(o[1], o[0]) / math.dist(*o), default=None)
        after = {e: straightest(e, begin.get(e[1], ())) for e in show}
        after = {e: o for e, o in after.items() if o and straightest(o, end[o[0]]) == e}
        first = sorted(show - set(after.values()))
        for e in first + sorted(show):                                           # open chains, then rings
            t = 0.0
            while e and e not in self.along_:
                self.along_[e] = t
                t, e = t + math.dist(*e), after.get(e)

    def divided(self, pieces, i, home, side):
        """A straight side of a block has one texture. Where two rooms with different walls lie along the same side, the block is cut into triangles."""
        out = []
        for P in pieces:
            lines = {}
            for a, b in zip(P, P[1:] + P[:1]):
                g = math.gcd(b[0] - a[0], b[1] - a[1])
                d = ((b[0] - a[0]) // g, (b[1] - a[1]) // g)
                for j in side.get(frozenset((a, b)), ()):
                    if j != i:
                        for q0, q1, q in self.cells[j][2]:
                            lines.setdefault((d, d[0] * a[1] - d[1] * a[0]), []).append((a, q0, q1, q.wall or (self.quarters[home][2] if home is not None else self.style[0]), q.z0 + (q.base or 0)))
            if any(u[0] != v[0] and (u[3] != v[3] or isinstance(u[3], tuple) and u[4] != v[4]) and u[1] < v[2] and v[1] < u[2] for v_ in lines.values() for u in v_ for v in v_):
                out += triangles(Polygon(P))
            else:
                out.append(P)
        return out

    def prism(self, P, z0, z1, top, bottom, sides):
        """Upright block over a convex outline (counter-clockwise, whole numbers)."""
        if "sky" in (top, *sides.values()) and top != bottom:                    # the end of the world in a chasm: a block is sky on all sides or on none
            top = bottom = "sky"
        for i in range(len(P)):                                                  # a side that bends by a hair: the compiler takes both halves for one plane. Cut the block there
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            bend = abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]))
            if len(P) > 3 and 0 < bend < .004 * math.dist(a, b) * math.dist(b, c):
                Q = P[i:] + P[:i]
                h = len(Q) // 2
                return self.prism(Q[:h + 1], z0, z1, top, bottom, sides), self.prism(Q[h:] + Q[:1], z0, z1, top, bottom, sides)
        m, faces, n = self.m, [], len(P)
        k = next(i for i in range(n) if (P[(i + 1) % n][0] - P[i][0]) * (P[(i + 2) % n][1] - P[i][1]) - (P[(i + 1) % n][1] - P[i][1]) * (P[(i + 2) % n][0] - P[i][0]) != 0)
        a, b, c = P[k], P[(k + 1) % n], P[(k + 2) % n]

        def face(p, tex, s, t, off=0):
            sc = self.scales.get(tex, 1)
            faces.append(" ".join("( %d %d %d )" % q for q in p) + f" {tex} [ {s[0]:.6g} {s[1]:.6g} {s[2]:.6g} {off:.6g} ] [ {t[0]} {t[1]} {t[2]} 0 ] 0 {sc:g} {sc:g}")
        face([(*c, z1), (*b, z1), (*a, z1)], top, (1, 0, 0), (0, -1, 0))
        face([(*a, z0), (*b, z0), (*c, z0)], bottom, (1, 0, 0), (0, -1, 0))
        done = set()
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            d = (b[0] - a[0], b[1] - a[1])
            g = math.gcd(*d)
            line = (d[0] // g, d[1] // g, (d[0] // g) * a[1] - (d[1] // g) * a[0])
            if line in done:                                                     # a corner in the middle of a straight side
                continue
            done.add(line)
            tex, e = sides.get((a, b), "NULL"), (a, b)
            if tex == "NULL":
                for j in range(1, n):                                            # another part of the same straight side, before or behind this one, may be the one that is seen
                    u, v = P[(i + j) % n], P[(i + j + 1) % n]
                    if (u, v) in sides and all(d[0] * (q[1] - a[1]) == d[1] * (q[0] - a[0]) for q in (u, v)):
                        tex, e = sides[u, v], (u, v)
                        break
            ln = math.hypot(*d)
            s = (d[0] / ln, d[1] / ln, 0)
            face([(*a, z0), (*a, z1), (*b, z1)] if False else [(*b, z0), (*a, z0), (*a, z1)], "sky" if top == bottom == "sky" else tex, s, (0, 0, -1),
                 (self.along_[e] - e[0][0] * s[0] - e[0][1] * s[1]) / self.scales.get(tex, 1) % 1024 if e in self.along_ else 0)
        m.world.append("{\n" + "\n".join(faces) + "\n}\n")

    # ------------------------------------------------------------ questions
    def heights(self, x, y):
        """Air above a spot of the world: [(floor, ceiling, area)]"""
        if not hasattr(self, "_tree"):
            self._tree = shapely.STRtree([c[0] for c in self.cells])
        p = Point(x, y)
        for i in self._tree.query(p):
            if self.cells[i][0].covers(p):
                return self.cells[i][2]
        return []

    def ground(self, x, y, near=None):
        """Height of the floor below the sky, or of the floor next to `near`."""
        air = self.heights(x, y)
        if not air:
            return 0.0, 1.0
        z = min(air, key=lambda r: abs(r[0] - near))[0] if near is not None else ([r for r in air if r[2].open] or air)[0][0]
        for poly, c, z0, z1, _, rise in self.steps_at:
            if abs(z - z0) < 2 and poly.covers(Point(x, y)):
                p = np.array((x, y), float)
                a, b = (c[0] + c[3]) / 2, (c[1] + c[2]) / 2
                t = float(np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1))
                z = z0 + (z1 - z0) * t
        return float(z), 1.0

    def unstuck(self, x, y, s, h, z):
        """Shortest way out of the wall for a crate whose corner is at x, y. What stands on a crate that has moved goes with it."""
        if not hasattr(self, "cells"):
            return x, y
        went = self.__dict__.setdefault("went", [])
        for a, b, t, u, v, up in went:
            if z >= up - 2 and x < a + t and a < x + s and y < b + t and b < y + s:
                return x + u, y + v
        others = [q for q in (getattr(self, "loose", None) or []) if q[4] < z + h - 2 and z < q[4] + q[3] - 2]

        def bad(x, y):
            solid = low = 0
            for i in range(5):
                for j in range(5):
                    p = x - 1 + (s + 2) * i / 4, y - 1 + (s + 2) * j / 4
                    r = next((r for r in self.heights(*p) if r[0] <= z + 6 and r[1] >= z + h - 6), None)
                    solid += r is None
                    low += r is not None and r[0] < z - 8
            return solid, low, sum(x < q[0] + q[2] and q[0] < x + s and y < q[1] + q[2] and q[1] < y + s for q in others)
        kinds = {r[2].open for i in range(5) for j in range(5) for r in self.heights(x + s * i / 4, y + s * j / 4) if r[0] <= z + 6 and r[1] >= z + h - 6}
        b0 = bad(x, y)
        if not b0[0] and not (b0[2] and went):
            return x, y
        for r in range(2, 100, 3):
            for k in range(24):
                u, v = round(r * math.cos(k * math.tau / 24)), round(r * math.sin(k * math.tau / 24))
                b = bad(x + u, y + v)
                mid = next((r[2].open for r in self.heights(x + u + s / 2, y + v + s / 2) if r[0] <= z + 6 and r[1] >= z + h - 6), None)      # one of the street stays in the street
                if not b[0] and b[1] <= b0[1] and not b[2] and (not kinds or mid in kinds):
                    went.append((x, y, s, u, v, z + h))
                    print(f"a crate stood in a wall at {x} {y} {z}, moved by {r}")
                    return x + u, y + v
        print("WARNING, a crate stands in a wall and finds no way out:", x, y, z)
        return x, y

    def air(self, p):
        return any(z0 <= p[2] <= z1 for z0, z1, _ in self.heights(p[0], p[1]))

    def shadeat(self, p, sun):
        """Sun or house shade, for the light of outdoor models."""
        p = np.array(p, float)
        for d in (30, 60, 100, 150, 220, 300, 400, 520):
            q = p + sun * d
            if q[2] > self.sky_z:
                break
            a = self.heights(q[0], q[1])
            if not a:
                return .12
            if not any(r[0] <= q[2] <= r[1] or r[2].open and q[2] > r[1] for r in a):
                return .12
        return 1.0

    def wall_at(self, x, y, z, deg, reach=400):
        """The wall that somebody at a plan position sees in direction deg: (x, y, outward normal) in the world, or None."""
        x, y = self.P(x, y)
        d = np.array((math.cos(math.radians(deg)), math.sin(math.radians(deg))))
        best = None
        for a, b, lo, hi, *_ in self.edges:
            if not lo <= z < hi:
                continue
            a, b = np.array(a, float), np.array(b, float)
            e = b - a
            k = d[0] * e[1] - d[1] * e[0]
            if abs(k) < 1e-6:
                continue
            q = a - (x, y)
            t, u = (q[0] * e[1] - q[1] * e[0]) / k, (q[0] * d[1] - q[1] * d[0]) / k
            if 0 < t < reach and -.001 <= u <= 1.001 and (best is None or t < best[0]):
                n = np.array((e[1], -e[0])) / np.linalg.norm(e)
                best = (t, x + d[0] * t, y + d[1] * t, n if n @ d < 0 else -n)
        return best and best[1:]

    def fronts(self, least=60):
        """Straight pieces of wall below the sky or a ceiling: (a, b, z0, z1, wall, area, quarter, n), seen from the street a is on the right and n points at the street."""
        lines = {}
        for a, b, lo, hi, t, q, home in self.edges:
            g = math.gcd(b[0] - a[0], b[1] - a[1])
            d = ((b[0] - a[0]) // g, (b[1] - a[1]) // g)
            lines.setdefault((d, d[0] * a[1] - d[1] * a[0], lo, hi, t, q.z0, q.z1, q.open, home), []).append((a[0] * d[0] + a[1] * d[1], a, b, q))
        out = []
        for (d, _, lo, hi, t, *_, home), v in lines.items():
            v.sort(key=lambda r: r[0])
            run = [v[0]]
            for x in v[1:] + [None]:
                if x and x[1] == run[-1][2]:
                    run.append(x)
                    continue
                a, b = run[0][1], run[-1][2]
                if math.dist(a, b) >= least:
                    n = np.array((d[1], -d[0])) / math.hypot(*d)
                    out.append((np.array(a, float), np.array(b, float), lo, hi, t, run[0][3], home, n))
                run = [x]
        return out

    def rungs(self, x, y, deg, z0, z1, wide=44, tex="rung"):
        """Ladder on the wall seen from (x, y) in direction deg, whatever way the wall runs."""
        hit = self.wall_at(x, y, z0 + 8, deg)
        assert hit, f"no wall for the ladder at {(x, y)}"
        px, py, n = hit
        s = np.array((-n[1], n[0]))
        q = lambda u, v: (px + n[0] * v + s[0] * u, py + n[1] * v + s[1] * u)  # noqa: E731
        slab = lambda u0, u1, v0, v1, a, b: [(*map(round, q(u, v)), z) for u in (u0, u1) for v in (v0, v1) for z in (a, b)]  # noqa: E731
        m = self.m
        m.ladder_look(*q(0, 2), n, z0, z1)
        zone = []
        m.hull(slab(-wide / 2, wide / 2, 0, 10, z0, z1 + 2), "AAATRIGGER", zone)
        m.ent("func_ladder", zone)
        return px, py, n

    def picture(self):
        """layout.png: the plan, higher floors lighter, covered places violet, roofs red, ducts blue."""
        from PIL import Image, ImageDraw
        x0, y0, x1, y1 = unary_union([a.poly for a in self.areas2]).bounds
        k = max(x1 - x0, y1 - y0) / 1680
        im = Image.new("RGB", (1700, 1700), (40, 36, 34))
        d = ImageDraw.Draw(im)
        at = lambda q: ((q[0] - x0) / k + 10, 1690 - (q[1] - y0) / k)  # noqa: E731
        for a in sorted(self.areas2, key=lambda a: a.z0):
            t = (a.z0 + 180) / 560
            col = (60, 120, 170) if a.z1 < 40 and a.z0 < -20 else (150, 90, 160) if not a.open else (int(120 + 120 * t), int(100 + 60 * t), 70) if a.rank else (210, 90, 50)
            d.polygon([at(q) for q in a.poly.exterior.coords], fill=col, outline=(20, 20, 20))
        for n, q in self.meta["places"].items():
            d.text(at(q), n, fill="white", anchor="mm")
        im.save(self.out / "layout.png")

    # ------------------------------------------------------------ finish
    def lay(self):
        pass

    def chop(self, step=300, but=()):
        """Cuts the open ground into cells of at most this size with HINT planes. What a player is sent is decided per cell, by its nearest corner: on a long quay everything
        along it came in full detail. Call it after carve_town(). but: names of areas to leave alone."""
        A_ = [a for a in self.areas2 if a.open and a.name not in but]
        n = 0
        for axis in (0, 1):
            for v in np.arange(-HALF + step, HALF, step):
                runs = []
                for a in A_:
                    x0, y0, x1, y1 = a.poly.bounds
                    if not (x0, y0)[axis] < v < (x1, y1)[axis]:
                        continue
                    cut = a.poly.intersection(shapely.LineString([(v, y0 - 9), (v, y1 + 9)] if axis == 0 else [(x0 - 9, v), (x1 + 9, v)]))
                    for g in getattr(cut, "geoms", [cut]):
                        if g.length > 24:
                            b = g.bounds
                            runs.append([b[1 - axis] - 16, b[3 - axis] + 16, a.z0 - 8, a.z1])
                runs.sort()
                out = []
                for r in runs:                                                 # pieces that touch become one
                    if out and r[0] <= out[-1][1]:
                        out[-1] = [out[-1][0], max(out[-1][1], r[1]), min(out[-1][2], r[2]), max(out[-1][3], r[3])]
                    else:
                        out.append(r)
                for a0, a1, z0, z1 in out:
                    p, q = [0, 0], [0, 0]
                    p[axis], q[axis], p[1 - axis], q[1 - axis] = v, v + 8, a0, a1
                    self.m.box(*(round(t) for t in p), round(z0), *(round(t) for t in q), round(z1), {("west", "south")[axis]: "HINT", "*": "SKIP"}, self.m.world)
                    n += 1
        print(f"chop: {n} cuts, cells of {step}")

    def finish(self):
        self.E = np.full((self.n, self.n), -99.0)
        self.core = np.zeros((self.n - 1, self.n - 1), bool)
        if not hasattr(self, "cells"):
            self.carve_town()
        self.meta["walk"] = [[list(map(int, a.poly.bounds)), a.z0, a.z1] for a in self.areas2]
        super().finish()
        meta = json.loads((self.out / "meta.json").read_text())
        meta["zones"] = [(*map(int, a.poly.bounds), a.z0, a.z1) for a in self.areas2]
        meta["core"] = []
        meta["gaps"] = []                                                          # for lab/walks.py: doorways and windows with the floors on both sides
        for a in self.areas2:
            x0, y0, x1, y1 = a.poly.bounds
            if a.name != "gap" and not a.name.startswith("door"):
                continue
            cx, cy, sides = (x0 + x1) / 2, (y0 + y1) / 2, []
            for axis, (p, q) in enumerate((((x0 - 34, cy), (x1 + 34, cy)), ((cx, y0 - 34), (cx, y1 + 34)))):
                f = []
                for u in (p, q):
                    h = [self.ground(*u, r[0])[0] for r in self.heights(*u) if r[0] <= a.z0 + 20 and r[1] >= a.z0 + 60]
                    f.append(max(h) if h else None)
                if None not in f:
                    sides.append((axis, *f))
            meta["gaps"].append((a.name, (x0, y0, a.z0, x1, y1, a.z1), sides))
        (self.out / "meta.json").write_text(json.dumps(meta, default=float))
