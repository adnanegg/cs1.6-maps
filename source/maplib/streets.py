"""streets.py: dressing a carved Town: things on the floor, things on walls, street plates, windows through walls, stairs. Positions are plan positions."""
import math
import numpy as np
import assets as A


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def outline(low, axis, full, n=96):
    """How much of the outline of a mesh its light version keeps, seen along an axis (shared part / both together)."""
    from PIL import Image, ImageDraw
    a, b = [k for k in range(3) if k != axis]
    lo, hi = full.bounds()
    s, pic = max(hi[a] - lo[a], hi[b] - lo[b], 1e-6), []
    for m in (low, full):
        im = Image.new("1", (n, n))
        d = ImageDraw.Draw(im)
        for strips in m.strips.values():
            for c in strips:
                p = [((v[0][a] - lo[a]) / s * (n - 1), (v[0][b] - lo[b]) / s * (n - 1)) for v in c]
                for i in range(len(p) - 2):
                    d.polygon(p[i:i + 3], fill=1)
        pic.append(np.array(im))
    return (pic[0] & pic[1]).sum() / max(1, (pic[0] | pic[1]).sum())


def signwall(w, taken, make, x, y, deg, z, rows, half=40, tall=27, reach=900):
    """The wall for a sign that somebody at (x, y) reads who looks about towards deg: flat, free, not far, and above all turned towards the reader, or he sees only its edge.
    Arrows count from the wall: whoever reads it stands before it. Returns (direction to look, direction the reader faces, rows with arrows, half the width, middle height)."""
    best, found = None, None
    for d in range(-80, 81, 5):
        hit = w.wall_at(x, y, z, deg + d, reach)
        if not hit:
            continue
        X, Y, n = hit
        a = math.radians(deg + d)
        slant = math.degrees(math.acos(min(1, -(n[0] * math.cos(a) + n[1] * math.sin(a)))))
        far = math.dist((X, Y), w.P(x, y))
        cost = abs(d) * .7 + slant + max(0, slant - 45) * 4 + far / 12 + (60 if far < 90 else 0)
        if best is not None and cost >= best:
            continue
        back = math.degrees(math.atan2(-n[1], -n[0]))
        turn = [(to - back + 180) % 360 - 180 for *_, to in rows]
        out = [(*q[:3], 2 if abs(e) < 30 else -1 if e > 0 else 1) for q, e in zip(rows, turn)]
        h, high = make.size(out) if hasattr(make, "size") else (half, tall * len(rows))
        zm = max(z, w.ground(*w.P(x, y))[0] + 40 + high / 2) if high > 90 else z
        z0 = zm - high / 2
        if any(math.dist((X, Y), t[:2]) < h + t[2] + 6 and z0 < t[4] and z0 + high > t[3] for t in taken):
            continue
        px, py = np.array((X, Y)) + n * 24 - np.array(w.P(0, 0))
        ok = True
        for u in (-h, -h / 2, 0, h / 2, h):
            for z_ in (z0 + 2, zm, z0 + high - 2):
                q = w.wall_at(px - n[1] * u, py + n[0] * u, z_, back, 40)
                ok = ok and q is not None and abs(math.dist(q[:2], (X + 24 * n[0] - n[1] * u, Y + 24 * n[1] + n[0] * u)) - 24) < 1.5
        if ok:
            best, found = cost, (deg + d, back, out, h, zm, slant)
    if not found:
        raise SystemExit(f"no free wall for a sign at {(x, y)} towards {deg}")
    if found[5] > 55:
        print("WARNING, sign seen from the side:", (x, y), round(found[5]))
    return found[:5]


class Dress:
    def __init__(self, w, lighter=(), gone=()):
        """lighter: {name: triangles} of heavy solid things (no leaves) that get a simpler copy from 850 units on, made here. lab/weigh.py tells which are worth it. gone: small things of the rooms that nobody can make out across the map; they are not drawn from 1700 units on."""
        self.gone = tuple(gone)
        self.frail = {}                                                                     # {name: (material, health)}: these can be shot to pieces (1 wood, 2 metal, 4 stone and pottery)
        self.w, self.taken, self.lighter = w, [], dict(lighter)                          # wall spots in use: (x, y, half width, z0, z1) in the world

    def simpler(self, name, mesh):
        if name.startswith("sign_") and "sign" in self.lighter:                    # every way sign of the map
            self.lighter[name] = self.lighter["sign"]
        if name in self.lighter and name not in self.w.middle:
            q = self.w.shapes.setdefault(name, mesh() if callable(mesh) else mesh)
            low = A.low(q, self.lighter[name], name + "_low", 64)
            holes = [k for k, im in q.skins.items() if (np.array(im.convert("RGB")).reshape(-1, 3) == (0, 0, 255)).all(1).mean() > .02]
            assert not holes, f"{name}: {holes} has see-through parts, which A.low turns blue. Give w.middle and w.simple a version made by hand"
            same = min(outline(low, k, q) for k in (0, 1, 2))
            print(f"simpler {name}: {q.count()} -> {low.count()}, outline {same:.0%}" + ("  LOOK AT IT: afar it is another shape" if same < .75 else ""))
            if low.count() > .8 * q.count():                                          # saves nothing and has the worse picture
                return
            self.w.middle[name] = self.w.simple[name] = low
            if low.count() > 60:                                                  # across the map: only the large parts
                self.w.simple[name] = far = A.low(q, self.lighter[name] // 3, name + "_far", 32, .7)
                print(f"        far {name}: {far.count()}, outline {min(outline(far, k, q) for k in (0, 1, 2)):.0%}")

    def _last(self, name):
        if name.startswith(self.gone) and self.gone:
            self.w.simple[name] = None

    def at(self, name, mesh, x, y, z=None, yaw=0, box=None, more=()):
        """Free-standing thing; box = half length, half depth, height of its solid shape (its middle at the origin), or six numbers; more: further boxes."""
        w = self.w
        X, Y = w.P(x, y)
        z = w.ground(X, Y)[0] if z is None else z
        X, Y = w.nudged(name, X, Y) or (X, Y)
        if name in self.frail and box and not more:
            b = box if len(box) == 6 else (-box[0], -box[1], 0, box[0], box[1], box[2])
            w.fragile(name, mesh, X, Y, z, yaw, b, *self.frail[name])
            w.footprint(name, w.turned2(X, Y, yaw, [(b[0], b[1]), (b[3], b[1]), (b[3], b[4]), (b[0], b[4])]), z, "earth")
            return X, Y
        self.simpler(name, mesh), self._last(name)
        w.model(name, mesh, X, Y, z, yaw)
        for k, b in enumerate(([box] if box else []) + list(more)):
            b = b if len(b) == 6 else (-b[0], -b[1], 0, b[0], b[1], b[2])
            w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(i, j, z + h) for i in (b[0], b[3]) for j in (b[1], b[4]) for h in (b[2], b[5])])])
            if not k:
                w.footprint(name, w.turned2(X, Y, yaw, [(b[0], b[1]), (b[3], b[1]), (b[3], b[4]), (b[0], b[4])]), z, "earth")
        return X, Y

    def wall(self, name, mesh, x, y, deg, z, wide=40, tall=60, box=None, off=0):
        """Thing on the wall that you see from (x, y) in direction deg. Returns its place, turn and the wall's normal."""
        w = self.w
        hit = w.wall_at(x, y, z + 6, deg, 900)
        assert hit, f"{name}: no wall seen from {(x, y)} at {deg}"
        X, Y, n = hit
        self.taken.append((X, Y, wide / 2, z - 10, z + tall))
        yaw = math.degrees(math.atan2(n[1], n[0])) - 90
        X, Y = X + n[0] * off, Y + n[1] * off
        self.simpler(name, mesh), self._last(name)
        w.model(name, mesh, X, Y, z, yaw)
        if box:
            w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(i, j, z + k) for i in (-box[0], box[0]) for j in (0, box[1]) for k in (0, box[2])])])
        return X, Y, yaw, n

    def clear(self, x, y, deg, z, half, tall, reach=900):
        """The direction closest to deg in which a thing of this size finds a flat, free piece of wall."""
        w = self.w
        for d_ in sorted(range(-80, 81, 5), key=abs):
            hit = w.wall_at(x, y, z + 6, deg + d_, reach)
            if not hit or any(math.dist(hit[:2], t[:2]) < half + t[2] + 6 and z < t[4] and z + tall > t[3] for t in self.taken):
                continue
            X, Y, n = hit
            back = math.degrees(math.atan2(-n[1], -n[0]))
            px, py = np.array((X, Y)) + n * 24 - np.array(w.P(0, 0))
            ok = True
            for u in (-half, -half / 2, 0, half / 2, half):
                for z_ in (z + 2, z + tall - 2):
                    q = w.wall_at(px - n[1] * u, py + n[0] * u, z_, back, 40)
                    ok = ok and q is not None and abs(math.dist(q[:2], (X + 24 * n[0] - n[1] * u, Y + 24 * n[1] + n[0] * u)) - 24) < 1.5
            if ok:
                return deg + d_
        raise SystemExit(f"no free wall for a sign at {(x, y)} towards {deg}")

    def sign(self, make, x, y, deg, z, rows, half=40, tall=27, reach=900):
        """Street plates: rows of (upper line, lower line, site letter, direction in which it lies). `make` gets rows with the arrow worked out: 2 ahead, -1 left, 1 right.
        lab/arrows.py reads the printed lines and walks the routes."""
        rows = [q for q in rows if q[2]]                           # only the sites are shown; other places one learns
        if not rows:
            return
        deg, face, out, half, z = signwall(self.w, self.taken, make, x, y, deg, z, rows, half, tall, reach)
        self.wall("sign_" + "_".join(f"{q[1][:4].strip()}{q[3]}" for q in out), lambda: make(out), x, y, deg, z, half * 2, 40)
        self.w.meta.setdefault("plates", []).append((out, *self.w.P(x, y), face, z))
        print("sign", out, "at", (x, y), "seen towards", deg)

    def front(self, name, mesh, *p, size=(64, 96)):
        """Wall piece that turns into a flat picture of itself in the distance."""
        from venice import flat_view
        w = self.w
        if name not in w.middle:
            w.middle[name] = w.simple[name] = flat_view(mesh(), size)
        w.model(name, mesh, *p)

    def solid(self, x0, y0, z0, x1, y1, z1):
        a, b = self.w.P(x0, y0), self.w.P(x1, y1)
        self.w.ghost(*a, z0, *b, z1)

    def freeladder(self, x, y, z0, z1, yaw, wide=40, tex="rung"):
        """Ladder that hangs on something other than a wall; its face is at the plan position and looks to yaw."""
        w = self.w
        X, Y = w.P(x, y)
        q = lambda x0, y0, a, x1, y1, b: [tuple(map(round, p)) for p in w.turned(X, Y, yaw - 90, [(i, j, k) for i in (x0, x1) for j in (y0, y1) for k in (a, b)])]  # noqa: E731
        f, g = w.turned(X, Y, yaw - 90, [(0, 0, 0), (0, 1, 0)])
        w.m.ladder_look(*w.turned(X, Y, yaw - 90, [(0, 2, 0)])[0][:2], (g[0] - f[0], g[1] - f[1]), z0, z1)
        b = []
        w.m.hull(q(-wide / 2, 0, z0, wide / 2, 10, z1 + 2), "AAATRIGGER", b)
        w.m.ent("func_ladder", b)


def site(self, letter, make, deg=None, z=60, wide=90, tall=100, at=None, eye=(0, 0)):
    """Mark of a bombsite (sitemarks.py), its lowest point z above the floor there. deg: direction in which one sees its wall from the bomb spot (+ eye).
    at = (x, y, yaw) in the world: put there instead, z then counts from zero; it faces yaw + 90."""
    x, y, z0 = self.w.meta["sites"][letter]["spot"]
    mesh, name = make(), "mark_" + make.__name__
    low = mesh.bounds()[0][2]
    if mesh.count() > 300 and name not in self.w.middle and not [k for k, i in mesh.skins.items() if i.mode in ("RGBA", "P")]:
        self.w.middle[name] = self.w.simple[name] = A.low(mesh, 240, name, 64)
    if at:
        self.w.model(name, mesh, at[0], at[1], z - low, at[2])
    else:
        x, y = np.array((x, y)) - self.w.P(0, 0) + eye
        deg = self.clear(x, y, deg, z0 + z, wide / 2, tall)
        X, Y, n = self.w.wall_at(x, y, z0 + z + 6, deg, 900)
        self.taken.append((X, Y, wide / 2, z0 + z - 4, z0 + z + tall))
        self.w.model(name, mesh, X, Y, z0 + z - low, math.degrees(math.atan2(n[1], n[0])) - 90)
        at = (X, Y)
    self.w.meta.setdefault("marks", {})[letter] = (name, float(at[0]), float(at[1]), z0 + z)
    print("mark", letter, name, "at", [round(v) for v in at], "seen towards", deg)


Dress.site = site
