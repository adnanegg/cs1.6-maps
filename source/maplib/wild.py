"""wild.py: open country. Sculpted ground from paths and rivers, caves, water, and a jungle that is grown on top and written as models.

All positions are world units. Paths are lists of (x, y, z, half width); the ground follows them, and steep hills grow between them.
"""
import json
import math
import random
import sys
from contextlib import contextmanager
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import flats
import mdl
import shapes as SH
import skins as K
import assets as A
import joinery as J
from big import EVERYWHERE, LARGE, MEDIUM, NB, SMALL, Big  # noqa: F401
from carve import carve
from mdl import Mesh, unit

STEP, HALF, SLAB, CORE = 160, 4000, -420, 125


def cell_min(A):
    return np.minimum(np.minimum(A[:-1, :-1], A[1:, :-1]), np.minimum(A[1:, 1:], A[:-1, 1:]))


def overlap(P, Q, slack=2):
    """Do two convex outlines share ground?"""
    for A_, B_ in ((P, Q), (Q, P)):
        for a, b in zip(A_, np.roll(A_, -1, 0)):
            n = np.array((b[1] - a[1], a[0] - b[0])) / max(1e-6, np.linalg.norm(b - a))
            p, q = P @ n, Q @ n
            if p.max() < q.min() + slack or q.max() < p.min() + slack:
                return False
    return True


def _job(q):
    return JOB(q)


class Wild(Big):
    def __init__(self, name, title, briefing, level, top=1000, **kv):
        super().__init__(name, title, briefing, (100, 100), {}, **kv)
        self.levels, self.water_z, self.sky_z = [], level, top
        self.ways, self.models, self.used, self.trees, self.bans, self.caves = [], {}, {}, [], [], []
        self.count_plants = {}
        self.lofty = []                     # (x0, y0, x1, y1): bridges and other high ways
        self.n = 2 * HALF // STEP + 1
        self.axis = np.arange(self.n) * STEP - HALF
        self.plants = []                    # (mesh, x, y, z, yaw, scale, lit, tilt)
        self.sector_size = 640             # everything in a square of this size changes between near and far together: smaller is cheaper to draw, but each square needs rooms in the visibility table
        self.simple = {}                    # name -> the same thing as it looks from very far away
        self.whole = []                     # boxes around houses: from afar all of a house is drawn or nothing
        self.stands = []                    # (name, x, y) of all pieces, for lab/weigh.py
        self.middle = {}                    # name -> the same thing from 850 units on
        self.shapes, self.moving, self.rooms, self.indoor, self.placed, self.where, self.loose, self.nudge = {}, [], [], False, [], [], None, None
        self.meta["steep"] = True
        self.out = Path(sys.argv[0]).resolve().parent / "build"

    # ------------------------------------------------------------ ground
    def way(self, *pts, bump=14, kind="path"):
        self.ways.append((np.array(pts, float), bump, kind))

    def cave(self, *pts, h=170):
        """Tunnel through a hill; the ground above it stays."""
        self.caves.append((np.array(pts, float), h))

    @staticmethod
    def near(p, x, y):
        """Signed distance to the edge of a path and its height there."""
        best, z = np.full(np.shape(x), 1e9), np.zeros(np.shape(x))
        for a, b in zip(p, p[1:]) if len(p) > 1 else ((p[0], p[0] + (1, 0, 0, 0)),):
            d = b[:2] - a[:2]
            t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
            e = np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t) - (a[3] + (b[3] - a[3]) * t)
            z = np.where(e < best, a[2] + (b[2] - a[2]) * t, z)
            best = np.minimum(best, e)
        return best, z

    def noise2(self, x, y, seed, size):
        r = np.random.default_rng(seed)
        out = np.zeros(np.shape(x))
        for k in range(7):
            a, f, p = r.uniform(0, 6.28), r.uniform(.6, 1.5) / size * 6.28, r.uniform(0, 6.28)
            out = out + np.sin((x * math.cos(a) + y * math.sin(a)) * f + p)
        return out / 2.6

    def field(self, x, y):
        """(height, distance outside the nearest path, kind weight of river)"""
        x, y = np.asarray(x, float), np.asarray(y, float)
        W, Z, E, B, R = 0, 0, np.full(x.shape, 1e9), 0, np.full(x.shape, 1e9)
        for p, bump, kind in self.ways:
            e, z = self.near(p, x, y)
            if kind == "pad":
                E = np.minimum(E, e)
                continue
            w = np.exp(-np.clip(e, -260, 3000) / 62) + 1e-30
            W, Z, B = W + w, Z + w * z, B + w * bump
            E = np.minimum(E, e)
            if kind == "river":
                R = np.minimum(R, e)
        self.pathz = Z / W
        z = Z / W + self.noise2(x, y, 3, 760) * (B / W)
        for p, bump, kind in self.ways:
            if kind == "pad":                                # flat place that wins over everything below it
                e, q = self.near(p, x, y)
                t = np.clip(.5 - (e - bump) / 170, 0, 1)
                z = z + (q - z) * t * t * (3 - 2 * t)
        up = np.clip(E - 10, 0, None)
        hill = np.minimum(up * 2.1, 236 + 26 * self.noise2(x, y, 5, 1500)) + self.noise2(x, y, 9, 420) * np.clip(up / 160, 0, 1) * 20
        return z + hill, E, R

    def sculpt(self):
        gx, gy = np.meshgrid(self.axis, self.axis, indexing="ij")
        self.H, self.E, self.R = self.field(gx, gy)
        self.P = np.where(self.E < 34, self.H, self.pathz)
        self.H = np.round(np.clip(self.H, SLAB + 60, self.sky_z - 120)).astype(int)
        rim = np.zeros_like(self.H, bool)
        rim[[0, -1]], rim[:, [0, -1]] = True, True
        rim &= self.R > 700                                    # the river runs on into the painted forest
        self.H[rim] = np.maximum(self.H[rim], 560)
        self.C, self.F = np.full(self.H.shape, np.nan), np.full(self.H.shape, np.nan)
        for p, h in self.caves:
            e, z = self.near(p, gx, gy)
            inner = (e < 0) & (self.H > z + h + 40)
            self.H = np.where((e < 0) & ~inner, np.minimum(self.H, z), self.H).astype(int)      # open cutting in front of the mouth
            ring = (e >= 0) & (e < STEP * 1.45) & (self.H > z + 60)
            f = np.where(inner, z, z + 26)
            c = np.where(inner, z + h, z + 26)
            self.F = np.where(inner | (ring & np.isnan(self.F)), f, self.F)
            self.C = np.where(inner | (ring & np.isnan(self.C)), c, self.C)

    def ground(self, x, y):
        """Height of the finished ground."""
        u, v = (x + HALF) / STEP, (y + HALF) / STEP
        i, j = min(max(int(u), 0), self.n - 2), min(max(int(v), 0), self.n - 2)
        for t in self.tris(i, j):
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = ((float(self.axis[a]), float(self.axis[b]), float(self.H[a, b])) for a, b in t)
            ux, uy, uz, vx, vy, vz = x1 - x0, y1 - y0, z1 - z0, x2 - x0, y2 - y0, z2 - z0
            d = ux * vy - uy * vx
            p, q = ((x - x0) * vy - (y - y0) * vx) / d, (ux * (y - y0) - uy * (x - x0)) / d
            if p >= -1e-6 and q >= -1e-6 and p + q <= 1 + 1e-6:
                return z0 + p * uz + q * vz, abs(d) / math.sqrt((uy * vz - uz * vy) ** 2 + (uz * vx - ux * vz) ** 2 + d * d)
        return float(self.H[i, j]), 1.0

    def tris(self, i, j):
        a, b, c, d = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
        H = self.H
        if abs(H[a] - H[c]) <= abs(H[b] - H[d]):           # cut along the flatter diagonal
            return (a, b, c), (a, c, d)
        return (a, b, d), (b, c, d)

    def slabtri(self, pts, z0, tex, under="NULL", sides=None, low=None):
        """Three-sided prism of ground: pts are its top corners, low its bottom heights."""
        m, P = self.m, [tuple(int(v) for v in p) for p in pts]
        lo = [int(v) for v in low] if low is not None else [z0] * 3
        faces = []

        def face(a, b, c, tx):
            a, b, c = (np.array(v) for v in (a, b, c))
            n = np.cross(b - a, c - a).astype(float)
            n /= np.linalg.norm(n)
            k = int(np.argmax(np.abs(n) * (1, 1, 1.25)))
            s, t = {2: ((1, 0, 0), (0, -1, 0)), 0: ((0, 1, 0), (0, 0, -1)), 1: ((1, 0, 0), (0, 0, -1))}[k]
            sc = self.scales.get(tx, 1)
            faces.append(" ".join("( %d %d %d )" % tuple(p) for p in (c, b, a)) + f" {tx} [ {s[0]} {s[1]} {s[2]} 0 ] [ {t[0]} {t[1]} {t[2]} 0 ] 0 {sc} {sc}")
        face(P[0], P[1], P[2], tex)
        L = [(p[0], p[1], z) for p, z in zip(P, lo)]
        face(L[2], L[1], L[0], under)
        for k in range(3):
            q = (k + 1) % 3
            if P[k][2] - lo[k] < 1 and P[q][2] - lo[q] < 1:
                continue
            a, b, c = (L[k], L[q], P[q]) if P[q][2] - lo[q] >= 1 else (L[k], L[q], P[k])
            face(a, b, c, sides or "NULL")
        m.detail.append("{\n" + "\n".join(faces) + "\n}\n")

    def lay(self):
        """Turn the height field into brushes, hill cores and water."""
        n, ax, H = self.n, self.axis, self.H
        m = self.m
        m.box(-HALF, -HALF, SLAB - 32, HALF, HALF, SLAB, "NULL", m.world)
        for a in ((-HALF - 32, -HALF, SLAB - 32, -HALF, HALF, self.sky_z + 32), (HALF, -HALF, SLAB - 32, HALF + 32, HALF, self.sky_z + 32), (-HALF, -HALF - 32, SLAB - 32, HALF, -HALF, self.sky_z + 32), (-HALF, HALF, SLAB - 32, HALF, HALF + 32, self.sky_z + 32), (-HALF, -HALF, self.sky_z, HALF, HALF, self.sky_z + 32)):
            m.box(*a, "sky", m.world)
        shut = self.shut_cells()
        for i, j, a, b in self.rects(shut & ~(cell_min(self.E) > CORE)):
            m.box(ax[i], ax[j], SLAB, ax[a + 1], ax[b + 1], self.sky_z, "CLIP", m.world)
        for i, j in np.argwhere((cell_min(self.E) > 34) & ~shut):
            top = int(np.nanmax(self.C[i:i + 2, j:j + 2])) + 70
            m.box(ax[i], ax[j], top, ax[i + 1], ax[j + 1], self.sky_z, "CLIP", m.world)
        far = -cell_min(-self.E)
        for i, j in np.argwhere((far > 34) & ~shut):                    # a slope may start gently: nobody gets higher than a man above the path
            if any(q[0] < ax[i + 1] and q[2] > ax[i] and q[1] < ax[j + 1] and q[3] > ax[j] for q in self.lofty) or not np.isnan(self.F[i:i + 2, j:j + 2]).all():
                continue
            low = max(p for p, e in zip(self.P[i:i + 2, j:j + 2].flat, self.E[i:i + 2, j:j + 2].flat) if e <= 34)
            m.box(ax[i], ax[j], max(int(low), self.water_z) + 156, ax[i + 1], ax[j + 1], self.sky_z, "CLIP", m.world)
        cell = lambda A, f: f(f(A[:-1, :-1], A[1:, :-1]), f(A[1:, 1:], A[:-1, 1:]))  # noqa: E731
        core = cell(self.E, np.minimum) > CORE
        core &= ~(~np.isnan(self.F[:-1, :-1]) | ~np.isnan(self.F[1:, :-1]) | ~np.isnan(self.F[1:, 1:]) | ~np.isnan(self.F[:-1, 1:]))
        self.core = core
        for i, j, a, b in self.rects(core):
            m.box(ax[i], ax[j], SLAB, ax[a + 1], ax[b + 1], self.sky_z, "sky", m.world)
        for i in range(n - 1):
            for j in range(n - 1):
                if core[i, j]:
                    continue
                for t in self.tris(i, j):
                    p = [(ax[a], ax[b], H[a, b]) for a, b in t]
                    d = np.cross(np.subtract(p[1], p[0]).astype(float), np.subtract(p[2], p[0]).astype(float))
                    nz = d[2] / np.linalg.norm(d)
                    mid = np.mean(p, axis=0)
                    e = np.mean([self.E[a, b] for a, b in t])
                    tex = self.paintof(nz, mid, e)
                    f = [self.F[a, b] for a, b in t]
                    c = [self.C[a, b] for a, b in t]
                    if any(q - o > 1 for q, o in zip(c, f)):               # NaN compares false
                        fl = [(x, y, h if np.isnan(v) else min(v, h - 1)) for (x, y, h), v in zip(p, f)]
                        self.slabtri(fl, SLAB, "cavefloor", sides="NULL")
                        if not any(np.isnan(f)):
                            self.slabtri(p, SLAB, tex, under="cave", sides="cave", low=[min(v, h - 1) for v, (_, _, h) in zip(c, p)])
                        continue
                    self.slabtri(p, SLAB, tex, sides="cave" if any(not np.isnan(v) for v in f) else None)
        wet = cell(H, np.minimum) < self.water_z
        wet &= ~core
        self.wetcells = wet
        groups = {}
        for i, j, a, b in self.rects(wet):
            groups.setdefault(((i + a) // 2 // 9, (j + b) // 2 // 9), []).append((ax[i], ax[j], ax[a + 1], ax[b + 1]))
        for g in groups.values():
            b = []
            for q in g:
                m.box(q[0], q[1], SLAB + 40, q[2], q[3], self.water_z, {"top": "!river", "*": "NULL"}, b)
            self.water(b, amount=222, wave=0)

    def shut_cells(self):
        """Hillsides that nobody may climb."""
        f = ~np.isnan(self.F)
        return (cell_min(self.E) > 34) & ~(f[:-1, :-1] | f[1:, :-1] | f[1:, 1:] | f[:-1, 1:])

    def snap(self, x, y, up=150):
        """The nearest open spot on a path, as cells and height; for sounds."""
        i, j = np.unravel_index(np.argmin(np.where(self.E < -40, (self.axis[:, None] - x) ** 2 + (self.axis[None] - y) ** 2, 1e12)), self.E.shape)
        return (self.axis[i] + HALF) / 80, (self.axis[j] + HALF) / 80, max(int(self.H[i, j]), self.water_z) + up

    def rects(self, mask):
        left, out = mask.copy(), []
        for i in range(mask.shape[0]):
            for j in range(mask.shape[1]):
                if not left[i, j]:
                    continue
                a = i
                while a + 1 < mask.shape[0] and left[a + 1, j]:
                    a += 1
                b = j
                while b + 1 < mask.shape[1] and left[i:a + 1, b + 1].all():
                    b += 1
                left[i:a + 1, j:b + 1] = False
                out.append((i, j, a, b))
        return out

    def paintof(self, nz, mid, e):
        if nz < .70 or e > 46:
            return "cliff"
        if mid[2] < self.water_z + 34:
            return "mud"
        return "trail" if e < -96 and nz > .9 else "forest"

    # ------------------------------------------------------------ models
    def nudged(self, name, x, y):
        """<map>/nudge.txt holds what lab/props.py found in a wall: "name x y dx dy" moves the thing at this place of the world, "name x y gone" leaves it out."""
        if self.nudge is None:
            p = self.out.parent / "nudge.txt"
            self.nudge = [q.split() for q in p.read_text().splitlines() if q.strip() and q[0] != "#"] if p.exists() else []
        for n, a, b, *to in self.nudge:
            if n == name.removesuffix("_b") and abs(float(a) - x) < 3 and abs(float(b) - y) < 3:
                return None if to[0] == "gone" else (x + float(to[0]), y + float(to[1]))
        return x, y

    @contextmanager
    def drawn(self, name, inside=(), keep=(), floors=0):
        """Blocks made in here stay solid but are drawn as a model: see drawn.py. The same name can be used again; the models are made at the end, when all lamps are known."""
        import drawn
        assert not getattr(self.m, "tape", None), "drawn() inside drawn()"
        waiting = self.__dict__.setdefault("tapes", {})
        self.m.tape = tape = waiting[name][0] if name in waiting else drawn.Tape((self.m.detail, self.m.ghostly), keep, floors)
        waiting[name] = tape, inside
        try:
            yield
        finally:
            self.m.tape = None

    def model(self, name, mesh, x, y, z, yaw=0, lift=(0, 0, 0), anim=1, **kv):
        """Show a model. `lift` (in the model's own directions) is the free spot in the air that gives it its light."""
        moved = self.nudged(name, x, y)
        if moved is None:
            return
        x, y = moved
        if "targetname" not in kv:                                      # nothing switches it: it can join the jungle's system
            if name not in self.shapes:
                self.shapes[name] = mesh() if callable(mesh) else mesh
            q = self.shapes[name]
            small = np.ptp(np.array(q.bounds()), axis=0).max() < 300          # nobody misses a canoe at 1500 units
            if q.anims:
                self.moving.append((name, q, x, y, z, yaw, anim))
            else:
                self.stands.append((name, float(x), float(y)))
                self.where.append((name, x, y, z, yaw))
                self.plants.append(((q, self.middle.get(name, q), "in" if self.indoor else "prop", self.simple.get(name, None if small else q)), x, y, z, yaw, 1.0, 0))
            return
        if name not in self.models:
            self.models[name] = mdl.write(mesh() if callable(mesh) else mesh, self.out / "models" / self.name / f"{name}.mdl", name, [-v for v in lift])
        self.used[name] = self.used.get(name, 0) + 1
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.m.ent("env_sprite", model=f"models/{self.name}/{name}.mdl", origin=(round(x + lift[0] * c - lift[1] * s, 1), round(y + lift[0] * s + lift[1] * c, 1), round(z + lift[2], 1)),
                   angles=f"0 {yaw % 360:g} 0.01", framerate=anim, **kv)

    def block(self, *a, **kv):
        super().block(*a, **kv)

    def ghost(self, x0, y0, z0, x1, y1, z1):
        """Solid, but not drawn: a model stands there."""
        self.m.box(x0, y0, z0, x1, y1, z1, "NULL", self.m.small)

    def crate(self, x, y, w=64, h=64, z=0, tex=None):
        moved = self.nudged("crate", x, y)
        if moved is None:
            return
        x, y = self.unstuck(round(moved[0]), round(moved[1]), w, h, z)
        self.footprint("crate", [(x, y), (x + w, y), (x + w, y + w), (x, y + w)], z, "ground" if z - self.ground(x, y)[0] < 40 else "stack")
        if self.loose is None:
            super().crate(x, y, w, h, z, tex)
        else:
            self.loose.append((x, y, w, h, z, tex))

    def unstuck(self, x, y, s, h, z):
        """town.py: a crate that would stand partly in a wall moves out of it"""
        return x, y

    def crates_done(self):
        """w.loose = []: crates under 64 and those that stand on another can be shot to pieces. What stood on one goes with it: nothing stays in the air. One that carries a model stays whole."""
        m, C = self.m, self.loose or []
        over = lambda p, q: abs(p[4] + p[3] - q[4]) < 3 and p[0] < q[0] + q[2] and q[0] < p[0] + p[2] and p[1] < q[1] + q[2] and q[1] < p[1] + p[2]  # noqa: E731
        on = [[j for j, q in enumerate(C) if over(p, q)] for p in C]
        under = {j for l in on for j in l}
        carries = [any(p[0] - 4 < x < p[0] + p[2] + 4 and p[1] - 4 < y < p[1] + p[2] + 4 and abs(z - p[4] - p[3]) < 6 for _, x, y, z, _ in self.where) for p in C]
        for i, p in enumerate(C):
            if self.placed and i not in under and any(n == "crate" and o == "stack" and abs(P[:, 0].min() - p[0]) + abs(P[:, 1].min() - p[1]) < 1 and z == p[4] for n, P, z, o in self.placed):
                g = self.ground(p[0] + p[2] / 2, p[1] + p[2] / 2)[0]
                if p[4] - g > 40:
                    print("a crate that stands on nothing we know:", p[:5], "ground", g)
        soft = [(p[2] < 64 or i in under) and not c for i, (p, c) in enumerate(zip(C, carries))]
        for i in range(len(C)):
            soft[i] = soft[i] and all(soft[j] for j in on[i])
        for i, (x, y, w, h, z, tex) in enumerate(C):
            if not soft[i]:
                super().crate(x, y, w, h, z, tex)
                continue
            b = []
            m.box(x, y, z, x + w, y + w, z + h, {"*": (tex or self.crate_tex, "fit")}, b)
            m.ent("func_breakable", b, material=1, health=50 if w < 64 else 80, targetname=f"loose{i}", **({"target": f"loose{on[i][0]}"} if on[i] else {}))
        self.broken = sum(soft)

    def fragile(self, name, mesh, x, y, z, yaw, box, material, health):
        """Thing that can be shot to pieces: its unseen box breaks and takes the model with it."""
        if self.nudged(name, x, y) is None:
            return
        self.count += 1
        t = f"frail{self.count}"
        self.model(name + "_b", mesh, x, y, z, yaw, (0, 0, box[5] + 12), targetname=t, spawnflags=1)
        b = []
        self.m.hull([tuple(map(round, p)) for p in self.turned(x, y, yaw, [(i, j, z + k) for i in (box[0], box[3]) for j in (box[1], box[4]) for k in (box[2], box[5])])], "NULL", b)
        self.smash(b, t, material, health)
        self.where.append((name, x, y, z, yaw))
        self.shapes.setdefault(name, mesh() if callable(mesh) else mesh)

    def flattest(self, x, y, long, wide, reach=400, clear=40, free=()):
        """Places near (x, y) where something long x wide stands level, clear of everything placed so far and of the boxes in `free`: (height range, distance, x, y, yaw)."""
        out = []
        boxes = [np.array([(a, b), (c, b), (c, d), (a, d)], float) for a, b, c, d in free]
        for i in range(-reach, reach + 1, 40):
            for j in range(-reach, reach + 1, 40):
                for yaw in range(0, 180, 15):
                    P = lambda e: np.array(self.turned2(x + i, y + j, yaw, [(u * (long / 2 + e), v * (wide / 2 + e)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))  # noqa: E731
                    big = P(clear)
                    g = [self.ground(*(a + (b - a) * t))[0] for q in (P(8),) for a, b in zip(q, np.roll(q, -1, 0)) for t in (0, .5)]
                    if np.ptp(g) < 10 and not any(overlap(big, q) for q in boxes) and not any(np.linalg.norm(q.mean(0) - (x + i, y + j)) < 600 and overlap(big, q) for _, q, *_ in self.placed):
                        out.append((round(float(np.ptp(g)), 1), round(math.hypot(i, j)), x + i, y + j, yaw))
        return sorted(out, key=lambda q: (q[1] // 80, q[0]))

    def footprint(self, name, pts, base, on="ground"):
        """Remember what stands where; settled() complains about things in a hill, in the air or in each other."""
        self.placed.append((name, np.array(pts, float), base, on))

    def settled(self, deep=16, high=10):
        bad = []
        near = lambda z: {"near": z} if hasattr(self, "areas2") else {}  # noqa: E731     (a Town has floors above each other)
        for n, P, z, on in self.placed:
            c = P.mean(0)
            Q = [c + (p + (q - p) * t - c) * k for p, q in zip(P, np.roll(P, -1, 0)) for t in (0, .5) for k in (.9, .5)]
            g = [self.ground(*q, **near(z))[0] - z for q in Q]
            if on == "water":
                if max(g) > 0:
                    bad.append(f"{n} at {c.round()}: runs aground, {max(g):.0f}")
            elif on == "ground" and (max(g) > deep or min(g) < -high - deep):
                e = max(zip(P, np.roll(P, -1, 0)), key=lambda q: np.linalg.norm(q[1] - q[0]))
                d = (e[1] - e[0]) / np.linalg.norm(e[1] - e[0])
                long, wide = np.ptp(P @ d), np.ptp(P @ (-d[1], d[0]))
                bad.append(f"{n} at {c.round()}: ground from {min(g):.0f} to {max(g):.0f} against its foot; level places (range, distance, x, y, yaw): {self.flattest(round(c[0]), round(c[1]), long, wide, 320, 12)[:3]}")
        for i, (n, P, z, on) in enumerate(self.placed):
            for n2, P2, z2, on2 in self.placed[:i]:
                if not on == on2 == "earth" and abs(z - z2) < 40 and np.linalg.norm(P.mean(0) - P2.mean(0)) < 500 and overlap(P, P2):
                    bad.append(f"{n} at {P.mean(0).round()} stands in {n2} at {P2.mean(0).round()}")
        for b in bad:
            print("WARNING, placing:", b)
        return bad

    def ghosthull(self, pts):
        self.m.hull(pts, "NULL", self.m.small)

    def turned(self, cx, cy, deg, pts):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return [(cx + p[0] * c - p[1] * s, cy + p[0] * s + p[1] * c, p[2]) for p in pts]

    def turned2(self, cx, cy, deg, pts):
        return [q[:2] for q in self.turned(cx, cy, deg, [(*p[:2], 0) for p in pts])]

    def ban(self, x, y, r):
        """No wild plants here."""
        self.bans.append((x, y, r))

    def free(self, x, y, r=0):
        return all(math.hypot(x - a, y - b) > c + r for a, b, c in self.bans)

    # ------------------------------------------------------------ jungle
    def giant(self, x, y, seed, h=None, r=None, crown=None, solid=True):
        """Forest giant. Its crown shades the ground through hidden blocks."""
        rnd = random.Random(seed * 13 + 5)
        h, r, crown = h or rnd.randint(470, 610), r or rnd.randint(34, 50), crown or rnd.randint(250, 330)
        z, nz = self.ground(x, y)
        low = min(self.ground(x + a, y + b)[0] for a, b in ((r, 0), (-r, 0), (0, r), (0, -r)))
        yaw = rnd.randrange(360)
        self.trees.append((x, y, z, h, r, crown, seed, yaw, low))
        if solid:
            self.m.cyl("z", x, y, r * 1.0, low - 40, z + 260, "NULL", 8, r * .84, to=self.m.small)
        self.ban(x, y, r + 46)
        return z

    def shadeat(self, p, sun):
        """Share of sun that reaches a point through the crowns."""
        lit = 1.0
        for x, y, z, h, r, crown, *_ in self.trees:
            c = np.array((x, y, z + h + 60))
            v = c - p
            t = v @ sun
            if t > 0:
                d = np.linalg.norm(v - sun * t)
                if d < crown * .95:
                    lit *= .22 + .78 * (d / (crown * .95)) ** 3
        return lit

    def grow(self, seed=4, density=1.0):
        """Fill the valleys: trees on the slopes, then palms, bushes, ferns and grass along the paths."""
        rnd = random.Random(seed)
        lib = {}

        def get(kind, i, f, far=None, tier="tree", last=None):
            """(near version, far version or None, tier)"""
            if (kind, i) not in lib:
                lib[kind, i] = (f(i), far(i) if far else None, tier, last(i) if last else None)
            return lib[kind, i]
        put = self.plants
        done = []

        def spots(n, lo, hi, gap, kind, nzmin=0.0, wet=None):
            """Random places with a distance from the path edge between lo and hi."""
            got = []
            xy = np.array([(rnd.uniform(-HALF + 120, HALF - 120), rnd.uniform(-HALF + 120, HALF - 120)) for _ in range(n * 40)])
            _, es, rs = self.field(xy[:, 0], xy[:, 1])
            for i in np.flatnonzero((es > lo) & (es < hi)):
                (x, y), e, r = map(float, xy[i]), float(es[i]), float(rs[i])
                if len(got) >= n:
                    break
                if not self.free(x, y, 10):
                    continue
                if any((x - a) ** 2 + (y - b) ** 2 < gap * gap for a, b in got):
                    continue
                z, nz = self.ground(x, y)
                if nz < nzmin or wet is not None and (z < self.water_z) != wet:
                    continue
                got.append((x, y))
                done.append((x, y, z, nz, float(e), float(r), kind))
                yield x, y, z, nz
        k = density
        for i, (x, y, z, nz) in enumerate(list(spots(int(66 * k), 40, 150, 430, "giant", wet=False))):
            self.giant(x, y, i, solid=False)
        for i, (x, y, z, nz) in enumerate(list(spots(int(150 * k), 70, 190, 230, "tree", wet=False))):
            put.append((get("low", i % 4, lambda i: lowtree(i), lambda i: lowtree(i, True), last=lambda i: A.picture(lowtree(i), f"plow{i}")), x, y, z - 14, rnd.randrange(360), rnd.uniform(.8, 1.35), 0))
        for i, (x, y, z, nz) in enumerate(list(spots(int(74 * k), -40, 110, 210, "palm", .3, wet=False))):
            put.append((get("palm", i % 3, lambda i: SH.palmtree(i + 1, 200 + 45 * i, True, root=120), lambda i: SH.palmtree(i + 1, 200 + 45 * i, True, True, root=120), last=lambda i: A.picture(SH.palmtree(i + 1, 200 + 45 * i, True), f"ppalm{i}")), x, y, z - 6, rnd.randrange(360), rnd.uniform(.9, 1.35), 0))
        for i, (x, y, z, nz) in enumerate(list(spots(int(600 * k), 34, 170, 104, "wall", wet=False))):
            put.append((get("ball", i % 6, lambda i: leafball(i), lambda i: leafball(i, True), last=lambda i: leafball(i, True, 1)), x, y, z + rnd.uniform(4, 40), rnd.randrange(360), rnd.uniform(.95, 1.75), 0))
        for i, (x, y, z, nz) in enumerate(list(spots(int(90 * k), -30, 70, 150, "banana", .4, wet=False))):
            put.append((get("banana", i % 3, lambda i: SH.bananaplant(i + 1, 110 + 20 * i, 3, root=90), lambda i: SH.bananaplant(i + 1, 110 + 20 * i, 1, 6, root=90)), x, y, z - 3, rnd.randrange(360), rnd.uniform(.9, 1.4), 0))
        for i, (x, y, z, nz) in enumerate(list(spots(int(420 * k), -46, 60, 84, "fern", .4, wet=False))):
            put.append((get("fern", i % 4, lambda i: fernlite(i), lambda i: fernlite(i, True), "cover"), x, y, z - 2, rnd.randrange(360), rnd.uniform(.8, 1.5), nz))
        for i, (x, y, z, nz) in enumerate(list(spots(int(150 * k), -400, -50, 190, "fern2", .8, wet=False))):
            put.append((get("fern2", i % 4, lambda i: fernlite(i), None, "cover"), x, y, z - 2, rnd.randrange(360), rnd.uniform(.45, .8), nz))
        for i, (x, y, z, nz) in enumerate(list(spots(int(300 * k), -108, -70, 58, "grass", .7, wet=False)) + list(spots(int(200 * k), -20, 26, 58, "grass", .5, wet=False)) + list(spots(int(360 * k), -420, 20, 60, "grass", .75, wet=False))):
            put.append((get("grass", i % 3, lambda i: tuft(i), None, "cover"), x, y, z - 2, rnd.randrange(360), rnd.uniform(.6, 1.25), nz))
        # reeds and lily pads where land meets water
        n = 0
        for _ in range(9000):
            x, y = rnd.uniform(-HALF + 200, HALF - 200), rnd.uniform(-HALF + 200, HALF - 200)
            z, nz = self.ground(x, y)
            if self.water_z - 46 < z < self.water_z + 8 and nz > .5 and self.free(x, y, 0) and all(math.hypot(x - q[0], y - q[1]) > 120 for q in done if q[6] == "reed"):
                done.append((x, y, z, nz, 0, 0, "reed"))
                if n % 3 == 2 and z < self.water_z - 16:
                    put.append((get("lily", 0, lambda i: SH.lilypads(2), lambda i: SH.lilypads(2), "cover"), x, y, self.water_z + .6, rnd.randrange(360), rnd.uniform(.7, 1.2), 0))
                else:
                    put.append((get("reed", n % 2, lambda i: reeds(i + 5), lambda i: reeds(i + 5, 3), "cover"), x, y, z - 3, rnd.randrange(360), rnd.uniform(.8, 1.3), 0))
                n += 1
                if n > 130 * k:
                    break
        for x, y, z, h, r, crown, sd, yaw, low in self.trees:
            q = (round(h / 60) * 60, round(r / 8) * 8, round(crown / 40) * 40)
            t = get("giant", (sd % 5, *q), lambda i: SH.jungletree(sd % 5 + 1, q[0], q[1], q[2], 9, 2), lambda i: SH.jungletree(sd % 5 + 1, q[0], q[1], q[2], 5, 2, True), last=lambda i: portrait(sd % 5, *q))
            put.append((t, x, y, low - 8, yaw, 1.0, 0))
        self.wildspots = done
        self.count_plants = {}
        for d in done:
            self.count_plants[d[6]] = self.count_plants.get(d[6], 0) + 1

    def harvest(self, size=640, near=480, far=1150, cover=760):
        """Write all plants as one model per sector, with sun and shade painted into their normals.

        Every file has four bodies: 0 trees seen from nearby, 1 from far away, 2 ferns and grass, which are not shown from afar, 3 trees on the horizon.
        Their entities live in closed rooms under the map; lod.py decides who sees them."""
        for name, (tape, inside) in getattr(self, "tapes", {}).items():
            __import__("drawn").finish(self, name, tape, inside)
        p, y = math.radians(self.pitch), math.radians(self.angle)
        sun = -np.array((math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)))
        self.sundir = sun
        side = unit(np.cross(sun, (0, 0, 1)))
        table = []
        for i in range(17):
            c = max(-1, min(1, i / 8 - 1))
            table.append(tuple(sun * c + side * math.sqrt(1 - c * c)))
        sectors = {}
        for q in self.plants:
            if q[0][2] == "in":
                key = ("house", int((q[1] + HALF) // 360), int((q[2] + HALF) // 360), int(q[3] // 128))
            else:
                key = ("wood", int((q[1] + HALF) // size), int((q[2] + HALF) // size))
            sectors.setdefault(key, []).append(q)
        order = sorted(sectors)
        self.alias, seen, same, clash = {}, {}, {}, set()                       # two pictures under one name (a thing and its recoloured old self) may meet in one file: each gets its own name
        for q in self.plants:
            for M in (q[0][0], q[0][1], q[0][3] if len(q[0]) > 3 else None):
                if M is None or id(M) in seen:
                    continue
                seen[id(M)] = M
                for sk, img in M.skins.items():
                    k = same.setdefault(sk, {})
                    self.alias[id(M), sk] = k.setdefault(hash((img.size, img.mode, img.tobytes())), sk if not k else f"{sk}~{len(k)}")
                    if len(k) > 1:
                        clash.add(sk)
        if clash:
            print(f"pictures: {len(clash)} names stand for more than one picture, told apart:", *sorted(clash)[:12])
        # The original game has 512 places for models, its own 175 and all brush models included, and crashes beyond (lab/precache.py): neighbouring sectors share a file, each with its own four bodies.
        packs = []
        for kind in ("house", "wood"):
            ks = [k for k in order if k[0] == kind]
            n = min(8, math.ceil(len(order) / getattr(self, "files", 90)))
            packs += [ks[i:i + n] for i in range(0, len(ks), n)]
        rooms = {key: [self.hideout() for _ in range(4)] for key in order}
        global JOB
        JOB = lambda ks: self.pack_sectors(ks, [self.sector(q, sectors[q], rooms[q], sun, table) for q in ks])  # noqa: E731
        total, plan = np.zeros(4, int), []
        inner, rooms_ = getattr(self, "lod_inner", 0), getattr(self, "lod_rooms", 900)       # w.lod_inner: from here on also things in rooms show their simpler version; w.lod_rooms: and from here on nothing

        def points(q):
            """Spots that stand for a plant when somebody asks whether it can be seen."""
            src, x, y, z, yaw, k, _ = q
            if hasattr(src[0], "eyes"):
                return [(x + u, y + v, z + h) for u, v, h in src[0].eyes]
            lo, hi = src[0].bounds()
            c, s = math.cos(math.radians(yaw)) * k, math.sin(math.radians(yaw)) * k
            if src[2] == "in":                                                # just outside its box: the origin is often inside the thing's own unseen body, in a wall, or above the ceiling (lab/unseen.py checks)
                e = 5 / k
                x0, x1, y0, y1 = lo[0] - e, hi[0] + e, lo[1] - e, hi[1] + e
                xm, ym, h = (x0 + x1) / 2, (y0 + y1) / 2, hi[2] - lo[2]
                uvw = [(u, v, lo[2] + h * t) for u, v in ((x0, y0), (xm, y0), (x1, y0), (x0, ym), (x1, ym), (x0, y1), (xm, y1), (x1, y1)) for t in ((.12, .5, .9) if h * k > 60 else (.5,))] + [(xm, ym, hi[2] + e), (xm, ym, lo[2] - e)]
                return [(round(x + u * c - v * s, 1), round(y + u * s + v * c, 1), round(z + w * k, 1)) for u, v, w in uvw]
            long = max(hi[0] - lo[0], hi[1] - lo[1]) > 200 and src[2] not in ("tree", "cover")
            uv = [(lo[0] + (hi[0] - lo[0]) * a, lo[1] + (hi[1] - lo[1]) * b) for a in (.1, .5, .9) for b in (.1, .5, .9)] if long else [(0, 0)]
            if src[2] == "prop":                                              # a door or a sign lies flat on its wall: also the middles of its four sides
                uv += [(lo[0] - 5, (lo[1] + hi[1]) / 2), (hi[0] + 5, (lo[1] + hi[1]) / 2), ((lo[0] + hi[0]) / 2, lo[1] - 5), ((lo[0] + hi[0]) / 2, hi[1] + 5)]
            return [(x + u * c - v * s, y + u * s + v * c, z + max(12, hi[2] * k * t)) for u, v in uv for t in ((.15, .55, .95) if hi[2] * k > 60 else (.8,))]

        with get_context("fork").Pool(4) as pool:
            for key, name, n, first in ((k, name, n, 4 * i) for ks, (name, ns) in zip(packs, pool.imap(_job, packs)) for i, (k, n) in enumerate(zip(ks, ns))):
                inside = key[0] == "house"
                total += n
                self.models[name], self.used[name] = n, self.used.get(name, 0) + 4
                for body, (lo, hi) in enumerate(((0, inner or rooms_), (inner, rooms_), (0, cover), (far, 1e6)) if inside else ((0, near), (near, far), (0, cover), (far, 1e6))):
                    if not n[body] or inside and body > bool(inner):
                        continue
                    pts = [p for q in sectors[key] if (q[0][2] == "cover") == (body == 2) or body == 1 and q[0][1] for p in points(q)]
                    at = rooms[key][body]
                    self.m.ent("cycler_sprite", model=f"models/{self.name}/{name}.mdl", origin=at, angles="0 0 0", framerate=1, body=first + body, sequence=first + body)      # env_sprite would forget its body
                    plan.append({"at": at, "pts": pts, "near": lo, "far": hi, "spread": 0 if inside else 150})
        reach = {"flock": 4000, "butterfly": 900, "perch": 1500}
        for i, (name, q, x, y, z, yaw, anim) in enumerate(self.moving):       # animals: each one has its own file, because its points are stored from its room
          for v, (q, lo_, hi_) in enumerate(((q, 0, near), (self.middle[name], near, reach.get(name, 1800))) if name in self.middle else ((q, 0, reach.get(name, 1800)),)):
            at, new = self.hideout(), f"{name}{i}" + "f" * v
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            d = np.array((x, y, z), float) - at
            self.models[new] = mdl.write(q, self.out / "models" / self.name / f"{new}.mdl", new, (d[0] * c + d[1] * s, -d[0] * s + d[1] * c, d[2]))
            self.used[new] = 1
            self.m.ent("env_sprite", model=f"models/{self.name}/{new}.mdl", origin=at, angles=f"0 {yaw % 360:g} 0.01", framerate=anim)
            plan.append({"at": at, "pts": points(((q, None, "prop"), x, y, z, yaw, 1, 0)), "near": lo_, "far": hi_, "spread": 60})
        self.dig()
        (self.out / "whole.json").write_text(json.dumps(self.whole, default=float))
        (self.out / "dive.json").unlink(missing_ok=True)
        if getattr(self, "dive", None) is not None:
            (self.out / "dive.json").write_text(json.dumps(self.dive))
        (self.out / "lod.json").write_text(json.dumps(plan, default=float))
        print(f"jungle: {len(self.plants)} plants and things in {len(sectors)} sectors and {len(packs)} files, triangles near / far / cover / horizon {total}", self.count_plants, len(self.trees), "giants,", len(self.moving), "moving")

    def hideout(self):
        """Place for one more origin: a closed little room under the ground, all of sky, so that its model gets the light of the sun."""
        k = len(self.rooms)
        self.rooms.append((-HALF + 200 + k % 20 * 48, -HALF + 200 + k // 20 * 48, SLAB - 200 - k // 100 * 96))
        return self.rooms[-1]

    def dig(self):
        if not self.rooms:                                                   # nothing to show yet
            return
        for k in range(0, len(self.rooms), 100):                             # blocks of 100 at different depths: the vis tool allows 256 openings around one space
            self.dig_block(self.rooms[k:k + 100])

    def dig_block(self, rooms):
        x0, y0, z = rooms[0]
        nx, ny = 20, (len(rooms) + 19) // 20
        x0, y0, x1, y1 = x0 - 32, y0 - 32, x0 + nx * 48 - 16, y0 + ny * 48 - 16
        box = lambda *a: self.m.box(*a, "sky", self.m.world)  # noqa: E731
        box(x0, y0, z - 32, x1, y1, z - 16), box(x0, y0, z + 16, x1, y1, z + 32)
        for i in range(nx + 1):
            box(x0 + 48 * i, y0, z - 16, x0 + 48 * i + 16, y1, z + 16)
        for i in range(nx):
            for j in range(ny + 1):
                box(x0 + 48 * i + 16, y0 + 48 * j, z - 16, x0 + 48 * i + 48, y0 + 48 * j + 16, z + 16)

    def sector(self, key, qs, rooms, sun, table):
        at = np.array(rooms, float)
        inside = key[0] == "house"
        out = [Mesh() for _ in range(4)]
        for M in out:
            M.frames, M.fps = 48, 9
            for j in range(4):
                a = j * 1.57
                M.joint(f"wind{j}", 0, (0, 0, 0), lambda t, a=a: (3.4 * math.sin(6.283 * t + a), 2.6 * math.sin(6.283 * t + a + 1.2) + 1.2 * math.sin(12.566 * t + a), 0, 0, 0, 0))
        for n, (src, x, y_, z, yaw, k, nz) in enumerate(qs):
            near, far, tier = src[:3]
            last = src[3] if len(src) > 3 else None
            R = mdl.turn(yaw)
            if nz and nz < .985:                                       # lean with the slope
                d = 24
                gx = (self.ground(x + d, y_)[0] - self.ground(x - d, y_)[0]) / (2 * d)
                gy = (self.ground(x, y_ + d)[0] - self.ground(x, y_ - d)[0]) / (2 * d)
                up = unit((-gx, -gy, 1))
                e1 = unit(np.array((1, 0, 0)) - up * up[0])
                R = np.array((e1, np.cross(up, e1), up)).T @ R
            off = np.array((x, y_, z), float)
            tall = near.bounds()[1][2] * k
            lit = self.shadeat(off + (0, 0, min(60, tall * .5)), sun) if tall < 400 else 1.0
            hi = self.shadeat(off + (0, 0, tall), sun) if 100 < tall < 400 else lit
            if inside:
                lit = hi = .34
            elif tier == "prop" and np.ptp(np.array(near.bounds())[:, :2], axis=0).max() > 300:
                lit = hi = .85
            if getattr(near, "sun", None) is not None:                 # the maker knows better: a roof plane lies above the houses, a door frame in a room
                lit = hi = near.sun
            for body, mesh in ((2 if tier == "cover" else 0, near), (1, far), (3, last)):
                if mesh is None or inside and body > bool(getattr(self, "lod_inner", 0)):
                    continue
                for M in out:
                    for sk, img in mesh.skins.items():
                        if sk in mesh.strips:
                            M.skin(self.alias[id(mesh), sk], img)
                baked = None
                if hasattr(mesh, "lit"):                                 # drawn.py knows the light of every corner
                    turn_ = {}
                    for (sk, _), l in zip(mesh.order, mesh.lit):
                        turn_.setdefault(sk, []).append(l)
                    baked = iter([l for sk in mesh.strips for l in turn_[sk]])
                for sk, strips in mesh.strips.items():
                    dst = out[body].strips.setdefault(self.alias[id(mesh), sk], [])
                    for s in strips:
                        own = next(baked) if baked else None
                        P = np.array([c[0] for c in s]) @ R.T * k
                        N = np.array([c[1] for c in s]) @ R.T
                        t = np.clip(P[:, 2] / max(tall, 1), 0, 1)
                        sunl = lit + (hi - lit) * t
                        if tall >= 400:
                            sunl = np.where(P[:, 2] > tall * .62, .55 + .45 * np.clip((P[:, 2] - tall * .62) / (tall * .3), 0, 1), .16 + .25 * t)
                        b = .16 + .14 * (N[:, 2] + 1) / 2 + .10 * t + sunl * (.18 + .46 * np.clip(N @ sun, 0, 1))
                        if own is not None:
                            b = np.array(own)
                        b = np.clip(b * 16 + (.5 if own is not None else 0), 0, 16).astype(int)
                        P = P + off - at[body]
                        bn = [(0 if c[4] == 0 or body & 1 else 1 + (n + c[4]) % 4) for c in s]
                        dst.append([(tuple(q), table[l], c[2], c[3], w) for q, l, c, w in zip(P, b, s, bn)])
        return out

    def pack_sectors(self, keys, sectors):
        """One file with the bodies of several sectors, four each."""
        out = [M for q in sectors for M in q]
        for M in out[1:]:
            for sk, img in M.skins.items():
                out[0].skins.setdefault(sk, img)
        for M in out[1:]:
            M.skins = out[0].skins
        name = "_".join(str(v) for v in keys[0])
        n = np.array(mdl.write(out, self.out / "models" / self.name / f"{name}.mdl", name, boxes=True))
        return name, n.reshape(len(keys), 4)

    def crowns(self):
        """Hidden blocks high in the trees that throw the dappled shade."""
        b, rnd = [], random.Random(11)
        for x, y, z, h, r, crown, *_ in self.trees:
            for i in range(6):
                a, q = i * 1.05 + rnd.uniform(-.3, .3), crown * rnd.uniform(.25, .82)
                s = crown * rnd.uniform(.16, .27)
                cx, cy, cz = x + math.cos(a) * q, y + math.sin(a) * q, z + h + rnd.uniform(10, 90)
                if abs(cx) + s < HALF - 8 and abs(cy) + s < HALF - 8 and cz + 30 < self.sky_z - 8:
                    self.m.cyl("z", cx, cy, s, cz, cz + 24, "NULL", 6, s * .6, to=b)
        self.m.ent("func_illusionary", b, zhlt_lightflags=2, zhlt_noclip=1, skin=-1)

    # ------------------------------------------------------------ rooms and furniture
    def props3d(self, *a):
        self.indoor = True
        done = self.furnish(*a)
        self.indoor = False
        return done

    def furnish(self, c, p, rnd, radio):
        """Replace the block furniture of flats.py by models. Returns False for things that are boxes anyway."""
        L, D = p.L, p.D
        x, y, yaw = {"south": (p.x0, p.y0, 0), "north": (p.x1, p.y1, 180), "west": (p.x0, p.y1, 270), "east": (p.x1, p.y0, 90)}[p.side]
        col = rnd.choice(("cloth", "blue", "green", "orange"))
        front = (L / 2, D + 12, 34)

        def show(name, mesh, h, lift=front, **kv):
            self.model(name, mesh, x, y, p.z, yaw, lift, **kv)
            if h:
                p(0, 0, 0, L, D, h, "NULL")

        def row(name, n, wide, D_, H_, solid, **kv):
            """As many of a scan side by side as fit on the wall."""
            k = max(1, round(L / wide))
            show(f"{name}{L}x{D_}", lambda: A.join(*[A.fit(name, n, L / k - 1, D_, H_, at=(L / k * i, 0, 0), size=128, **kv) for i in range(k)]), 0)
            p(0, 0, 0, L, D_, solid, "NULL")
        if c == "B":
            show(f"bed_{col}_{L}_{D}", lambda: SH.bed(L, D, col), 25)
        elif c == "C":
            row("painted_wooden_cabinet_02", 300, 40, 26, 92, 92)
        elif c == "S":
            show(f"sofa{L}", lambda: A.fit("Sofa_01", 800, L, min(D, 44), 46), 19)
            p(0, 0, 19, L, 9, 38, "NULL")
        elif c == "c":
            show(f"chair_{L}_{D}", lambda: A.fit("painted_wooden_chair_01", 260, 22, 24, 44, at=((L - 22) / 2, (D - 24) / 2, 0), size=128), 0)
            p(8, 6, 0, L - 8, D - 6, 18, "NULL")
        elif c == "t":
            show(f"table_{L}_{D}", lambda: A.fit("wooden_table_02", 196, L, D, 36), 36)
        elif c == "P":
            a, b = (p.x0 + p.x1) / 2, (p.y0 + p.y1) / 2
            self.model("plant", potted, a, b, p.z, rnd.randrange(360))
            self.ghost(round(a) - 12, round(b) - 12, p.z, round(a) + 12, round(b) + 12, p.z + 22)
        elif c == "l":
            a, b = (p.x0 + p.x1) // 2, (p.y0 + p.y1) // 2
            self.light(a, b, p.z + 88, 70, (255, 214, 150))
        elif c == "G":
            self.model("drum", lambda: A.fit("barrel_03", -10, 40, 40, 60, size=128, at=(-20, -20, 0)), (p.x0 + p.x1) / 2, (p.y0 + p.y1) / 2, p.z)
            p(0, 0, 0, L, D, 58, "NULL")
        elif c == "H":                                                       # chests stacked like bricks
            def pile():
                n = max(1, round(L / 62))
                q = [A.fit("wooden_military_crate", 0, L / n - 2, D / 2 - 2, 31, at=(L / n * i + 1, D / 2 * j + 1, 0), turn=180 * j) for i in range(n) for j in (0, 1)]
                return A.join(*q, A.fit("wooden_crate_02", 0, 34, 62, 30, turn=0, at=(L * .2, D * .1, 31)), A.fit("wooden_crate_01", 0, 62, 32, 30, at=(L * .5, D * .5, 31)))
            show(f"chests_{L}_{D}", pile, 31)
            p(int(L * .2), int(D * .1), 31, int(L * .2) + 34, int(D * .1) + 62, 61, "NULL"), p(int(L * .5), int(D * .5), 31, int(L * .5) + 62, int(D * .5) + 32, 61, "NULL")
        elif c == "d":
            show(f"desk_{L}_{D}", lambda: A.fit("wooden_table_02", 196, L, D, 35), 0)
            p(0, 0, 31, L, D, 35, "NULL"), p(0, 2, 0, 16, D - 2, 31, "NULL")
            self.gadget("pc", lambda: A.fit("television_02", 600, 30, 20, 25, at=(-15, 0, 0), size=128), x, y, yaw, p, L - 26, 5, 35, 28, 14, 24)
        elif c == "T":
            row("vintage_wooden_drawer_01", 0, 60, D - 4, 24, 24)
            self.gadget("tv", lambda: A.fit("television_02", 600, 40, 26, 33, at=(-20, 0, 0)), x, y, yaw, p, L / 2, 4, 24, 40, 26, 33)
        elif c == "R":
            row("painted_wooden_cabinet", 0, 60, 26, 36, 36)
        elif c == "K":
            row("painted_wooden_cabinet", 0, 62, D - 4, 38, 38)
            self.model(f"kitchen_{L}", lambda: SH.kitchenware(L, D), x, y, p.z, yaw)
        elif c == "O":
            row("electric_stove", 0, 40, D - 4, 38, 38)
        elif c == "F":
            row("painted_wooden_cabinet_02", 300, 40, 28, 92, 92)
        elif c == "L":
            show(f"books{L}x{D}", lambda: J.bookcase(L, min(D, 24), 96, "books", L), 0)
            p(0, 0, 0, L, min(D, 24), 96, "NULL")
        elif c == "p":
            show(f"goods{L}x{D}", lambda: J.bookcase(L, min(D, 26), 96, "goods", L), 0)
            p(0, 0, 0, L, min(D, 26), 96, "NULL")
        elif c == "k":
            row("wooden_table_02", 196, 80, D, 36, 36)
        elif c == "$":
            row("painted_wooden_cabinet_02", 300, 40, 26, 92, 92)                 # there is no good scan of a safe: a cupboard instead
        elif c in "bos":                                                     # a wash barrel instead of white china
            show(f"wash{c}", lambda: A.fit("wine_barrel_01", -12, 40, 40, 44, size=128, tag="washbarrel"), 0)
            p(2, 2, 0, 38, 38, 44, "NULL")
        elif c == "X":
            s = min(L, D, 64)
            show(f"crate{s}", lambda: A.fit("wooden_military_crate", 0, s, s, s), 0)
            p(0, 0, 0, s, s, s, "NULL")
        else:
            return False
        return True

    def gadget(self, name, mesh, x, y, yaw, p, u, v, z, w, d, h):
        """Screen that can be shot to pieces: a hidden breakable switches the model off."""
        self.count += 1
        t = f"{name}{self.count}"
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        self.model(name, mesh, x + u * c - v * s, y + u * s + v * c, p.z + z, yaw, (0, d + 14, h / 2), targetname=t, spawnflags=1)
        b = []
        r = p.rect(int(u - w / 2), v, int(u + w / 2), v + d)
        self.m.box(r[0], r[1], p.z + z, r[2], r[3], p.z + z + h, "NULL", b)
        self.smash(b, t, 6, 15)

    # ------------------------------------------------------------ finish
    def finish(self):
        m = self.m
        m.nowhere = (0, 0, self.sky_z - 40)
        m.ent("light_environment", origin=m.nowhere, angles=f"0 {self.angle} 0", pitch=self.pitch, _light=self.sun, _diffuse_light=self.amb)
        if self.zones:
            carve(m, self.zones, min(q.z0 for q in self.zones) - 40, max(q.z1 for q in self.zones) + 10, margin=0, outside="lodgewall",
                  storeys=sorted({q.z0 for q in self.zones if q.z1 - q.z0 == 114})[1:])
        self.lay()
        self.settled()
        for f in self.later:
            f()
        self.crates_done()
        self.crowns()
        self.harvest(self.sector_size, near=getattr(self, "lod_near", 480), far=getattr(self, "lod_far", 1150))        # w.lod_near: from here on things show their simpler version
        self.meta["off"] = (self.ox, self.oy)
        self.meta["zones"] = [(-HALF, -HALF, HALF, HALF, SLAB, self.sky_z)]
        self.meta["core"] = [(int(self.axis[i]), int(self.axis[j]), int(self.axis[a + 1]), int(self.axis[b + 1])) for i, j, a, b in self.rects(self.core)]
        used = {e["message"].split("/")[-1][:-4] for e, _ in m.ents if e["classname"] == "ambient_generic"}
        assert used <= set(self.sounds), used - set(self.sounds)
        (self.out / "meta.json").write_text(json.dumps(self.meta, default=float))
        n = lambda q: q.count() if q is not None else 0  # noqa: E731
        (self.out / "weights.json").write_text(json.dumps([{k: (n(q), n(self.middle.get(k, q)), n(self.simple.get(k, q))) for k, q in self.shapes.items()}, self.stands]))
        tri = lambda q: np.array([[v[0] for v in (t[i:i + 3] if i % 2 == 0 else (t[i + 1], t[i], t[i + 2]))] for ts in q.strips.values() for t in ts for i in range(len(t) - 2)], np.float32) if q.strips else np.zeros((0, 3, 3), np.float32)  # noqa: E731
        np.savez_compressed(self.out / "placed.npz", what=json.dumps([(name, float(x), float(y), float(z), float(yaw)) for name, x, y, z, yaw in self.where]), **{f"m_{k}": tri(q) for k, q in self.shapes.items()})      # for lab/props.py
        text = "".join(b for b in m.world + m.detail + m.small + [c for _, bs in m.ents for c in bs])
        keep = {k: v for k, v in self.tex.items() if f" {k} " in text}
        marks = "\n3ALAMAT: " + ", ".join(f"{i[1]} = {a}" for a, i in sorted(self.marks.items())) + "\n" if self.marks else ""
        super(Big, self).finish(self.out, keep, {k: v for k, v in self.sounds.items() if k in used}, self.title.upper() + "\n\n" + self.briefing.strip() + "\n" + marks, skyname=self.sky, message=self.title, MaxRange=8192)
        with open(self.out / f"{self.name}.res", "a") as f:
            f.writelines(f"models/{self.name}/{n}.mdl\n" for n in sorted(self.used))
            f.writelines(f"gfx/env/{q.name}\n" for q in sorted((self.out / "gfx" / "env").glob("*.tga")))
        size = sum(q.stat().st_size for q in (self.out / "models").rglob("*.mdl"))
        print(f"{len(self.used)} models, {sum(self.used.values())} placed, {size / 1e6:.1f} MB, {len(m.detail)} detail brushes")


PORTRAITS = {}


def portrait(k, h, r, crown):
    """Far picture of a giant: five are painted, the rest are the same ones pulled to size."""
    if k not in PORTRAITS:
        PORTRAITS[k] = A.picture(SH.jungletree(k + 1, 540, 40, 280, 9, 2), f"pgiant{k}", (128, 256))
    m = Mesh()
    m.skins = PORTRAITS[k].skins
    for n, v in PORTRAITS[k].strips.items():
        m.strips[n] = [[((c[0][0] * crown / 280, c[0][1] * crown / 280, c[0][2] * h / 540), *c[1:]) for c in s] for s in v]
    return m


def potted():
    m = A.fit("planter_pot_clay", 100, 26, 26, 22, at=(-13, -13, 0), size=128)
    r = random.Random(3)
    SH.use(m, "banana")
    m.bone = 0
    for j in range(8):
        SH.leafcard(m, "banana", (0, 0, 18), j * SH.TAU / 8 + r.uniform(-.2, .2), r.uniform(26, 36), 15, r.uniform(34, 52), r.uniform(16, 26), 2, both=False)
    return m


# ------------------------------------------------------------------ light-weight plants for the masses
def leafball(i, far=False, cards=2):
    m, r = Mesh(), random.Random(i + 40)
    k = SH.use(m, ("leaves", "leaves2", "leaves", "flower", "leaves2", "leaves")[i])
    m.bone = 1
    SH.clump(m, k, (0, 0, 34), 74, r, cards, .4, .8)
    if not far:
        SH.clump(m, k, (r.uniform(-40, 40), r.uniform(-40, 40), 66), 58, r, 1, .5, .8)
    m.bone = 0
    return m


def fernlite(i, far=False):
    m, r = Mesh(), random.Random(i + 9)
    SH.use(m, "fern")
    m.bone = 1
    if far:
        for j in range(3):
            SH.leafcard(m, "fern", (0, 0, 0), j * SH.TAU / 3, 56, 40, 40, 34, 1, both=False)
    for j in range(0 if far else 7):
        SH.leafcard(m, "fern", (0, 0, 0), j * SH.TAU / 7 + r.uniform(-.25, .25), r.uniform(46, 64), 27, r.uniform(56, 78), r.uniform(52, 66), 2, both=False)
    m.bone = 0
    return m


def tuft(i):
    m, r = Mesh(), random.Random(i)
    SH.use(m, "grass")
    m.bone = 1
    for j in range(3):
        SH.sprig(m, "grass", (r.uniform(-22, 22), r.uniform(-22, 22)), r.uniform(15, 24), r)
    m.bone = 0
    return m


def reeds(i, n=6):
    m, r = Mesh(), random.Random(i)
    SH.use(m, "reed")
    m.bone = 1
    for j in range(n):
        a, q = j * 2.4, 46 * math.sqrt((j + .4) / n)
        SH.sprig(m, "reed", (math.cos(a) * q, math.sin(a) * q), 34 * r.uniform(.8, 1.25) * (1 if n > 3 else 1.3), r)
    m.bone = 0
    return m


def lowtree(i, far=False, balls=4):
    """Young tree for the slopes, 200 to 330 high."""
    m, r = Mesh(), random.Random(i * 7 + 1)
    SH.use(m, "bark2", "leaves", "leaves2", "vine2")
    h = (230, 290, 330, 260)[i]
    a = r.uniform(0, 6.28)
    path = [(math.cos(a) * 30 * t * t, math.sin(a) * 30 * t * t, h * t - (120 if t == 0 else 12)) for t in np.linspace(0, 1, 2 if far else 5)]
    m.tube("bark2", path, [11, 6] if far else [13, 9, 8, 6, 4], 3 if far else 5, 1, 150)
    m.bone = 1
    for j in range(balls if far else 7):
        b, q = j * 2.4, (0 if j == 0 else r.uniform(46, 92))
        m.bone = 1 + j % 3
        SH.clump(m, ("leaves", "leaves2")[(i + j) % 2], (path[-1][0] + math.cos(b) * q, path[-1][1] + math.sin(b) * q, h - 10 + r.uniform(-52, 36)), r.uniform(66, 94) * (1.6 if balls < 4 else 1.25 if far else 1), r, 2, .35)
    for j in range(0 if far else 2):
        b = r.uniform(0, 6.28)
        c = np.array((path[-1][0] + math.cos(b) * 60, path[-1][1] + math.sin(b) * 60, h - 90))
        m.card("vine2", c, (30, 12, 0), (0, 0, 62), n=(0, 0, 1))
    m.bone = 0
    return m
