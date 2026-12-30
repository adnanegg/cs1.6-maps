"""Under the sea: volumes of water with dry tubes in them, glass tunnels that flood when a pane breaks, pools one can come up in, air bells, and pieces of a station.

The sea is a func_water without a visible face, so it costs nothing to draw; what is dry is simply left out of it. In the air of a station that stands under pressure
water rises as far as the hole and no further, so a tunnel that hangs lower than the halls can fill up while the halls stay dry."""
import math
import random
import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon
from shapely.ops import unary_union
import photo as F_
from mdl import Mesh
from town import merged, triangles

NOSOUND = dict(movesnd=0, stopsnd=0, dmg=0)


def exact(m, A, B, tex, to):
    """Prism between two outlines with the same corners, in decimals: m.hull rounds to whole units, which twists thin sloping plates."""
    n = len(A)
    mid = (sum(A) + sum(B)) / (2 * n)
    out = []
    for f in [list(A), list(B)] + [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for i in range(n)]:
        u = np.cross(f[1] - f[0], f[2] - f[0])
        u /= np.linalg.norm(u)
        if u @ (f[0] - mid) < 0:
            u = -u
        k = int(np.argmax(abs(u)))
        side = (("west", "east"), ("south", "north"), ("bottom", "top"))[k][int(u[k] > 0)]
        t = tex.get(side, tex.get("*", "NULL"))
        on = [tuple(round(float(c), 3) for c in p) for p in f]
        out.append(m.face(tuple(map(float, u)), tuple(map(float, u)), on, t, m.scales.get(t, 1)))
    to.append("{\n" + "\n".join(out) + "\n}\n")


class Sea:
    def __init__(self, w, bed, surface="scrollsea"):
        self.w, self.bed, self.surface = w, bed, surface
        self.waters, self.dry, self.tubes = [], [], 0

    # ------------------------------------------------------------ what is wet
    def water(self, name, poly, z0, z1, top=False):
        """a body of water, plan polygon in world units; top: its surface can be seen"""
        self.waters.append((name, poly, z0, z1, top))

    def pocket(self, P, low, high):
        """dry room in the water over the four-cornered plan P (world): low, high = heights of its floor and its ceiling at the four corners"""
        self.dry.append((P, low, high))

    def pour(self):
        """after all tubes: writes the water"""
        m = self.w.m
        for name, poly, z0, z1, top in self.waters:
            b = []
            tex = {"top": self.surface, "*": "NULL"} if top else {"*": "NULL"}
            here = [d for d in self.dry if Polygon(d[0]).buffer(-1).intersects(poly)]
            rest = shapely.set_precision(poly.difference(unary_union([Polygon(d[0]) for d in here])) if here else poly, 1)
            n = 0
            for g in getattr(rest, "geoms", [rest]):
                if g.geom_type == "Polygon" and g.area > 200:
                    for P in merged(triangles(shapely.geometry.polygon.orient(g, 1))):
                        m.hull([(x, y, z) for x, y in P for z in (z0, z1)], tex, b)
                        n += 1
            for P, low, high in here:
                q = [(round(x), round(y)) for x, y in P]
                if min(low) > z0:
                    m.hull([(*c, z0) for c in q] + [(*c, max(z0 + 1, round(z))) for c, z in zip(q, low)], {"*": "NULL"}, b)
                if max(high) < z1:
                    m.hull([(*c, z1) for c in q] + [(*c, min(z1 - 1, round(z))) for c, z in zip(q, high)], {"*": "NULL"}, b)
            m.ent("func_water", b, skin=-3, spawnflags=256, speed=1, wait=-1, lip=0, rendermode=2 if top else 0, renderamt=165 if top else 255, rendercolor="0 0 0", WaveHeight=0, **NOSOUND)
            if top:                                                            # the same surface for those who look up from below
                b = []
                for P in merged(triangles(shapely.geometry.polygon.orient(shapely.set_precision(poly, 1), 1))):
                    m.hull([(x, y, z) for x, y in P for z in (z1 - 3, z1 - 2)], {"bottom": self.surface, "*": "NULL"}, b)
                m.ent("func_illusionary", b, rendermode=2, renderamt=150)
            print(f"sea: {name}, {n} blocks, {len(here)} dry places")

    # ------------------------------------------------------------ glass tunnels
    def tube(self, name, pts, half=62, tall=112, step=150, level=-8, seconds=10, health=110, tex=dict(floor="plate", steel="steel", pane="pane")):
        """Glass tunnel through (x, y, z) in plan units. Every pane at the sides breaks, and then the part of it below `level` fills up."""
        w, m = self.w, self.w.m
        P = [np.array((*w.P(x, y), z), float) for x, y, z in pts]
        Q = [P[0]]
        for a, b in zip(P, P[1:]):
            n = max(1, round(np.linalg.norm((b - a)[:2]) / step))
            Q += [a + (b - a) * i / n for i in range(1, n + 1)]
        d = [(b - a)[:2] / np.linalg.norm((b - a)[:2]) for a, b in zip(Q, Q[1:])]
        off = []
        for i in range(len(Q)):
            t = d[max(0, i - 1)] + d[min(i, len(d) - 1)]
            t /= np.linalg.norm(t)
            off.append(np.array((-t[1], t[0])) / max(.6, t @ d[min(i, len(d) - 1)]))
        at = lambda i, v, h: (*(round(c) for c in Q[i][:2] + off[i] * v), round(Q[i][2] + h))  # noqa: E731
        rise = [(b[2] - a[2]) / np.linalg.norm((b - a)[:2]) for a, b in zip(Q, Q[1:])]

        def slab(i, sec, t, to):                                               # cut from a straight bar: every side is truly flat, whatever the slope and the bend
            e = []
            for j in (i, i + 1):
                e.append([np.array((*(Q[j][:2] + off[j] * v), Q[j][2] + h + rise[i] * v * (off[j] @ d[i]))) for v, h in sec])
            exact(m, *e, t, to)
        key = f"flood{self.tubes}"
        self.tubes += 1
        shoulder, crown = tall - 40, half * .56
        flood, low = [], min(q[2] for q in Q)
        lift, size = max(level - low + 14, level - self.bed + 6), level - low                              # the water waits under the bed of the sea, that much lower
        for i in range(len(Q) - 1):
            slab(i, [(-half - 8, -10), (half + 8, -10), (half + 8, 0), (-half - 8, 0)], {"*": tex["steel"], "top": tex["floor"]}, m.detail)
            b = []                                                             # the roof is glass that holds: one looks up into the sea
            slab(i, [(-crown - 2, tall), (crown + 2, tall), (crown + 2, tall + 5), (-crown - 2, tall + 5)], {"*": tex["pane"]}, b)
            m.ent("func_wall", b, rendermode=2, renderamt=40, zhlt_lightflags=0)
            for s in (-1, 1):
                slab(i, [(s * half, 0), (s * (half + 8), 0), (s * (half + 8), 14), (s * half, 14)], {"*": tex["steel"]}, m.detail)
                b = []
                slab(i, [(s * half, 14), (s * (half + 4), 14), (s * (half + 4), shoulder), (s * half, shoulder)], {"*": tex["pane"]}, b)
                slab(i, [(s * half, shoulder), (s * (half + 4), shoulder), (s * (crown + 4), tall), (s * crown, tall)], {"*": tex["pane"]}, b)
                m.ent("func_breakable", b, material=0, health=health, target=key, rendermode=2, renderamt=46, zhlt_lightflags=0)
            lo = [Q[i][2], Q[i + 1][2]]
            self.pocket([at(i, -half - 2, 0)[:2], at(i + 1, -half - 2, 0)[:2], at(i + 1, half + 2, 0)[:2], at(i, half + 2, 0)[:2]], [lo[0] - 8, lo[1] - 8, lo[1] - 8, lo[0] - 8], [lo[0] + tall + 6, lo[1] + tall + 6, lo[1] + tall + 6, lo[0] + tall + 6])
            if min(lo) < level - 2:
                c = [at(i, -half, 0), at(i + 1, -half, 0), at(i + 1, half, 0), at(i, half, 0)]
                if max(lo) > level:                                            # where the floor comes out of the water
                    f = (level - lo[0]) / (lo[1] - lo[0])
                    mid = [tuple(round(p + (q - p) * f) for p, q in zip(c[0], c[1])), tuple(round(p + (q - p) * f) for p, q in zip(c[3], c[2]))]
                    c = [c[0], mid[0], mid[1], c[3]] if lo[0] < level else [mid[0], c[1], c[2], mid[1]]
                m.hull(sorted({(x, y, min(z, level - 1) - lift) for x, y, z in c} | {(x, y, level - lift) for x, y, _ in c}), {"top": self.surface, "*": "NULL"}, flood)
        m.ent("func_water", flood, targetname=key, skin=-3, angles="-90 0 0", speed=round(lift / seconds, 1), wait=-1, lip=round(size - 2 - lift), spawnflags=256, rendermode=2, renderamt=150, rendercolor="0 0 0", WaveHeight=0, **NOSOUND)
        rib = "tuberib"
        for i in range(len(Q)):
            t = off[i]
            w.model(rib, lambda: ring(half, tall), Q[i][0], Q[i][1], Q[i][2], math.degrees(math.atan2(-t[0], t[1])))
        return Q


# ------------------------------------------------------------ pictures
def plates(low, high, w=256, h=256, line=96, rust=.0, seed=3, weld=(128,), band=None):
    """Ship's steel, painted in two colours with a line between them, welded and riveted. The old paint shows through."""
    a = np.array(F_.dyed("rusty_painted_metal", (200, 200, 200), w, h, contrast=.42, keep=0)).astype(float) / 200
    y = np.arange(h)[:, None, None]
    c = np.where(y < h - line, np.array(high, float), np.array(low, float))
    a = a * c
    if band:
        a[h - line - 7:h - line - 2] = a[h - line - 7:h - line - 2] * .3 + np.array(band, float) * .7
    if rust:
        r = np.array(F_.surface("rusty_metal_02", w, h)).astype(float)
        f = np.array(F_.dyed("rusty_painted_metal", (128, 128, 128), w, h, contrast=2.2)).astype(float)[..., :1] / 255
        k = np.clip((f - (1 - rust)) * 4, 0, 1)
        a = a * (1 - k) + r * k
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    s = Image.new("L", (w, h), 128)
    d = ImageDraw.Draw(s)
    for x in (0, *weld):
        d.line((x, 0, x, h), fill=64, width=2), d.line((x + 2, 0, x + 2, h), fill=176, width=1)
        for j in range(6, h, 16):
            for u in (x + 7, x - 6):
                d.ellipse((u % w - 1.6, j - 1.6, u % w + 1.6, j + 1.6), fill=168), d.point((u % w + 1, j + 2), fill=70)
    for q in (0, h // 2):
        d.line((0, q, w, q), fill=70, width=2), d.line((0, q + 2, w, q + 2), fill=170, width=1)
    k = np.array(s.filter(ImageFilter.GaussianBlur(.5))).astype(float)[..., None] / 128
    return Image.fromarray((np.array(im).astype(float) * k).clip(0, 255).astype(np.uint8))


def wreckside(w=512, h=512):
    """Side of a freighter after sixty years on the ground: rust, streaks, lime and weed."""
    a = np.array(F_.dyed("rusty_metal_02", (112, 74, 52), w, h, keep=.45, contrast=1.1)).astype(float)
    g = np.array(F_.dyed("mossy_rock", (64, 92, 78), w, h, keep=.25, contrast=1.2)).astype(float)
    r = np.random.default_rng(4)
    f = np.fft.fftfreq(w)
    q = np.hypot(*np.meshgrid(f, f))
    n = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((h, w))) * np.exp(-(q / .022) ** 2)))
    n = (n - n.min()) / np.ptp(n)
    k = np.clip((n - .52) * 5, 0, .8)[..., None]
    a = a * (1 - k) + g * k
    s = Image.new("L", (w, h), 128)
    d = ImageDraw.Draw(s)
    for y in range(0, h, 128):
        d.line((0, y, w, y), fill=52, width=3), d.line((0, y + 3, w, y + 3), fill=166, width=1)
        for x in range(8, w, 16):
            d.ellipse((x - 2, y + 7, x + 2, y + 11), fill=170)
    for i, x in enumerate(range(0, w, 256)):
        for y in range(0, h, 128):
            u = x + (128 if y // 128 % 2 else 0)
            d.line((u, y, u, y + 128), fill=58, width=2)
    a *= np.array(s.filter(ImageFilter.GaussianBlur(.6))).astype(float)[..., None] / 128
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def seasky(folder, name, size=256, deep=(4, 26, 44), mid=(10, 66, 92), top=(74, 168, 188)):
    """Looking up from the bottom of the sea: a bright window far above, shafts of light, blue that goes dark all round."""
    folder.mkdir(parents=True, exist_ok=True)
    k = 2
    n = size * k
    S, T = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, 1 - (np.arange(n) + .5) / n * 2)
    o = np.ones_like(S)
    r = random.Random(6)
    waves = [(r.uniform(3, 15), r.uniform(0, math.tau), r.uniform(0, 6)) for _ in range(22)]
    sun = np.array((.24, -.18, .95))
    sun /= np.linalg.norm(sun)
    for suf, q in {"rt": (o, -S, T), "lf": (-o, S, T), "bk": (S, o, T), "ft": (-S, -o, T), "up": (-T, -S, o), "dn": (T, -S, -o)}.items():
        d = np.stack(q, -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        e = d[..., 2]
        t = np.clip((e + .12) / .75, 0, 1)[..., None]
        c = np.array(deep, float) * (1 - t) + np.array(mid, float) * t
        glow = np.exp((d @ sun - 1) / .07)
        z = np.maximum(e, .12)
        px, py = d[..., 0] / z, d[..., 1] / z
        rip = sum(np.sin(f * (px * math.cos(a) + py * math.sin(a)) + p) for f, a, p in waves) / 6
        c += glow[..., None] * (np.array(top, float) + 60 * np.clip(rip, -1, 1.4)[..., None])
        a = np.arctan2(d[..., 1] - sun[1] * e, d[..., 0] - sun[0] * e)                     # shafts come down from the bright spot
        ray = (np.sin(a * 9 + 1) + np.sin(a * 17 + 2.2) + .7 * np.sin(a * 31 + .4)) / 2.7
        c += (np.clip(ray, 0, 1) ** 2 * np.clip(e + .1, 0, 1) * np.exp((d @ sun - 1) / .45))[..., None] * np.array((34, 74, 80.))
        Image.fromarray(c.clip(0, 255).astype(np.uint8)).resize((size, size), Image.BOX).save(folder / f"{name}{suf}.tga")


# ------------------------------------------------------------ things
def metal(m, name="steelgrey", rgb=(126, 136, 138), photo="rusty_painted_metal", k=.6):
    return m.skin(name, F_.dyed(photo, rgb, 64, 64, contrast=k))


def ring(half=62, tall=112, far=False):
    """Frame of a glass tunnel, across the way (x along it). About 50 triangles."""
    m = Mesh()
    k = metal(m, "ribpaint", (196, 158, 62), k=.8)
    c = half * .56
    inner = [(-half + 2, 0), (-half + 2, tall - 41), (-c + 1, tall - 2), (c - 1, tall - 2), (half - 2, tall - 41), (half - 2, 0)]
    outer = [(-half - 9, -10), (-half - 9, tall - 38), (-c - 5, tall + 11), (c + 5, tall + 11), (half + 9, tall - 38), (half + 9, -10)]
    w = 5
    for i in range(5):
        a, b, e, f = inner[i], inner[i + 1], outer[i + 1], outer[i]
        L = math.dist(a, b) / 64
        for x, s in ((-w, 1), (w, -1)):
            q = [(x, *a), (x, *b), (x, *e), (x, *f)]
            m.quad(k, *(q if s > 0 else q[::-1]), (0, 0, L, .2))
        m.quad(k, (-w, *b), (-w, *a), (w, *a), (w, *b), (0, 0, .2, L)), m.quad(k, (-w, *f), (-w, *e), (w, *e), (w, *f), (0, 0, .2, L))
    return m


def lathe(m, k, prof, n=12, both=False, turns=3, flip=False):
    """Body of revolution round z; prof: (radius, height) from below to above."""
    P = [[(r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau), z) for i in range(n + 1)] for r, z in prof]
    L = [0]
    for a, b in zip(prof, prof[1:]):
        L.append(L[-1] + math.dist(a, b))
    m.grid(k, P if not flip else [p[::-1] for p in P], np.linspace(0, turns, n + 1), [v / 64 for v in L], closed=False, both=both)


def airbell(n=14, far=False):
    """Steel bell on four chains, open below, a lamp inside. 150 wide; its mouth at z = 0."""
    m = Mesh()
    k, i = metal(m, "bellpaint", (206, 128, 44), k=1.0), metal(m, "bellinside", (150, 156, 150), k=.8)
    out = [(78, 0), (80, 8), (74, 14), (74, 78), (66, 100), (44, 116), (12, 122)]
    n = 8 if far else n
    lathe(m, k, out[::2] if far else out, n), lathe(m, i, [(r - 5, z - (3 if z > 90 else 0)) for r, z in out], n, flip=True)
    for a in range(4):
        x, y = 70 * math.cos(a * math.tau / 4 + .78), 70 * math.sin(a * math.tau / 4 + .78)
        m.tube(i, [(x, y, 4), (x * 1.5, y * 1.5, -150)], [2, 2], 3, 1, 24)
    return m


def algae(h=150, r=34, far=False):
    """Glass column in which weed grows, lit from below."""
    m = Mesh()
    rr = np.random.default_rng(2)
    a = np.zeros((128, 64, 3)) + (58, 132, 52)
    y = np.linspace(1.25, .75, 128)[:, None, None]
    a = a * y
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x, q, s = rr.integers(0, 64), rr.integers(0, 128), rr.uniform(.6, 2.6)
        d.ellipse((x - s, q - s, x + s, q + s), fill=(150, 214, 120))
    for _ in range(26):
        x, q = rr.integers(0, 64), rr.integers(20, 128)
        d.line([(x + 3 * math.sin(j / 4), q - j * 3) for j in range(10)], fill=(28, 84, 34), width=3)
    im = im.filter(ImageFilter.GaussianBlur(.7))
    d = ImageDraw.Draw(im)
    d.rectangle((9, 0, 13, 128), fill=(170, 226, 170))
    k, s = m.skin("algae", im), metal(m, "steelgrey")
    n = 7 if far else 12
    m.grid(k, [[(r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau), z) for i in range(n + 1)] for z in (14, h - 14)], np.linspace(0, 3, n + 1), (1, 0), closed=False)
    lathe(m, s, [(r + 4, 0), (r + 4, 14), (r - 2, 15)], n), lathe(m, s, [(r - 2, h - 15), (r + 4, h - 14), (r + 4, h - 2), (2, h)], n)
    return m


def weed(seed=1, h=190, blades=9, far=False):
    """Kelp: long blades that stand up in still water."""
    m, r = Mesh(), random.Random(seed)
    a = np.zeros((128, 32, 3)) + (104, 112, 40)
    x = np.abs(np.arange(32) - 15.5)[None, :, None] / 16
    a *= (1.12 - .42 * x) * (1 + .1 * np.sin(np.arange(128) / 5)[:, None, None])
    a[:, 15:17] *= .72
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    k = m.skin("kelp", im)
    for i in range(blades if not far else 5):
        t, s, b = r.uniform(0, math.tau), r.uniform(4, 26), r.uniform(0, math.tau)
        H, wd, sway = h * r.uniform(.6, 1.1), r.uniform(6, 10) * (1.5 if far else 1), r.uniform(10, 34)
        n = 3 if far else 5
        P = []
        for j in range(n + 1):
            u = j / n
            c = np.array((s * math.cos(t) + sway * u * u * math.cos(b), s * math.sin(t) + sway * u * u * math.sin(b), H * u))
            tw = b + 1.57 + u * 1.6
            v = np.array((math.cos(tw), math.sin(tw), 0)) * wd * (1 - .85 * u ** 3)
            P.append([tuple(c - v), tuple(c + v)])
        m.grid(k, P, (0, 1), np.linspace(1, 0, n + 1), closed=False, both=True)
    return m


def domerib(R=540, r0=70, z0=0, z1=120):
    """One rib of a glass dome: from the wall (x = R, z = 0) up to a ring round the middle."""
    m = Mesh()
    k = metal(m, "ribpaint", (196, 158, 62), k=.8)
    n = 5
    P = [(R * math.cos(a) * (1 - r0 / R) + r0, 0, z0 + (z1 - z0) * math.sin(a)) for a in np.linspace(0, math.pi / 2, n + 1)]
    m.tube(k, P, [9] * (n + 1), 4, 1, 64)
    s = math.tau / 8
    m.tube(k, [P[-1], (P[-1][0] * math.cos(s), P[-1][0] * math.sin(s), P[-1][2])], [8, 8], 4, 1, 64)
    q = P[2]
    m.tube(k, [q, (q[0] * math.cos(s), q[0] * math.sin(s), q[2])], [6, 6], 4, 1, 64)
    return m


def swim(m, R=260, period=40, side=1, bob=14):
    """The model swims round in a circle; it looks to +x at rest. The middle of the circle is the origin."""
    b = m.joint("round", 0, (0, 0, 0), lambda t: (0, 0, bob * math.sin(math.tau * 2 * t), 0, 0, side * math.tau * t))
    for k, q in m.strips.items():
        m.strips[k] = [[((p[0], p[1] - side * R, p[2]), n, u, v, b) for p, n, u, v, _ in s] for s in q]
    m.frames, m.fps = 49, 48 / period
    m.reach = (R + 130, R + 130, 90)
    m.eyes = [(R * math.cos(a), R * math.sin(a), z) for a in np.linspace(0, math.tau, 9)[:8] for z in (0, 40)]
    return m


def turned(m, yaw):
    """the same mesh turned about z, for scans that look the wrong way"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    r = lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])  # noqa: E731
    for k, q in m.strips.items():
        m.strips[k] = [[(r(p), r(n), *o) for p, n, *o in t] for t in q]
    return m


def pipes_a(w=92, h=112):
    """The letter A where the pipes of the station run over the wall: three pipes, flanges, a red wheel."""
    m = Mesh()
    k, f, r = metal(m, "pipegreen", (74, 118, 104), k=.7), metal(m, "flange", (150, 154, 148), k=.6), metal(m, "wheelred", (176, 50, 38), k=.6)
    y = 9
    a, b, c = (-w / 2, y, 0), (w / 2, y, 0), (0, y, h)
    for p in (a, b):
        m.tube(k, [p, (p[0] * .12, y, h - 6)], [6.5, 6.5], 7, 1, 40)
        for t in (.06, .5):
            q, e = np.array(p) * (1 - t) + np.array(c) * t, np.array((c[0] - p[0], 0, c[2] - p[2])) / math.dist(p, c) * 3
            m.tube(f, [q - e, q + e], [10, 10], 8, 1, 40, caps=f)
    m.tube(k, [(-w * .27, y, h * .4), (w * .27, y, h * .4)], [5.5, 5.5], 7, 1, 40)
    m.tube(f, [(0, y, h - 14), (0, y, h + 4)], [11, 11], 8, 1, 40, caps=f)
    m.tube(f, [(0, y, h * .4), (0, y + 12, h * .4)], [2.4, 2.4], 5, 1, 40)
    P = [(13 * math.cos(i / 10 * math.tau), y + 12, h * .4 + 13 * math.sin(i / 10 * math.tau)) for i in range(11)]
    m.tube(r, P, [2] * 11, 4, 1, 40)
    for i in range(3):
        m.tube(r, [(0, y + 12, h * .4), P[round(i * 10 / 3)]], [1.5, 1.5], 3, 1, 40)
    return m


def portholes_b(h=112):
    """The letter B in the hold: a frame of the hull, and two brass portholes beside it, one above the other."""
    m = Mesh()
    k, g, d = metal(m, "framerust", (120, 84, 62), k=1.1), metal(m, "brass", (196, 154, 74), k=.6), m.skin("portglass", F_.dyed("blue_metal_plate", (34, 74, 84), 32, 32, contrast=.4))
    from medina import bar
    bar(m, k, 24, 0, 0, 38, 10, h, "nsewtb")
    for z, R in ((h * .27, h * .27), (h * .76, h * .24)):
        P = [(8 + 0 - (R - 5) * math.cos(a) * 1.05, 5, z + (R - 5) * math.sin(a)) for a in np.linspace(0, math.tau, 15)]
        m.tube(g, P, [6] * 15, 5, 1, 40)
        m.fan(d, [(p[0], 2, p[2]) for p in P[:-1]][::-1], (0, 1, 0))
        for i in range(0, 14, 2):
            q = P[i]
            m.tube(k, [(q[0], 8, q[2]), (q[0], 13, q[2])], [2.6, 2.2], 5, 1, 40, caps=k)
    return m


def unslab(m, z, r=0, flat=False):
    """Takes the patch of ground away that came with a scan: triangles that lie wholly below z and farther than r from the middle. flat: only those that lie level."""
    import copy
    m = copy.copy(m)
    out = {}
    level = lambda s: np.ptp([c[0][2] for c in s]) < .12 * max(np.ptp([c[0][i] for c in s]) for i in (0, 1))  # noqa: E731
    for k, q in m.strips.items():
        out[k] = [s for s in q if not (max(c[0][2] for c in s) < z and max(math.hypot(*c[0][:2]) for c in s) > r and (not flat or level(s)))]
    m.strips = out
    return m


def ladled(*parts):
    """several meshes as one: (mesh, x, y, z, yaw)"""
    out = Mesh()
    for q, x, y, z, yaw in parts:
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for k, v in q.skins.items():
            out.skin(k, v)
        for k, st in q.strips.items():
            for t in st:
                out.strip(k, [((p[0] * c - p[1] * s + x, p[0] * s + p[1] * c + y, p[2] + z), (n[0] * c - n[1] * s, n[0] * s + n[1] * c, n[2]), u, v) for p, n, u, v, _ in t])
    return out


def trunking(L, D, seed=1, cols=((168, 172, 166), (196, 110, 44), (74, 118, 104)), beams=3, wide=300):
    """What runs under the ceiling of a room L x D (z = 0 is the ceiling): steel beams across the short side, pipes along two walls, with their clamps."""
    from medina import bar
    r, m = np.random.default_rng(seed), Mesh()
    b = metal(m, "beam", (118, 124, 124), k=.5)
    n = max(1, round(L / wide))
    for i in range(n + 1):
        x = -L / 2 + 6 + (L - 12) * i / n
        bar(m, b, x - 6, -D / 2, -9, x + 6, D / 2, 0, "ewb", 64)
    for s in (-1, 1):
        y, k = s * (D / 2 - 10), 0
        for j in range(2 if s < 0 else 1):
            c = int(r.integers(len(cols)))
            R = (6.5, 4.0, 3.0)[int(r.integers(3))]
            q = metal(m, f"pipe{c}", cols[c], k=.5)
            y -= s * R
            m.tube(q, [(-L / 2, y, -13 - R), (L / 2, y, -13 - R)], [R, R], 6, 1, 90)
            for i in range(n):
                x = -L / 2 + L * (i + .5 + .2 * j) / n
                m.tube(b, [(x - 2.5, y, -13 - R), (x + 2.5, y, -13 - R)], [R + 2, R + 2], 6, 1, 40, caps=b)
            y -= s * (R + 5)
    return m


def tanks(L=128, r=17, rows=(3, 2), cols=((206, 204, 194), (74, 118, 104), (196, 110, 44))):
    """Pressure tanks lying in a rack, long side along x, about 330 triangles."""
    from medina import bar
    m = Mesh()
    b = metal(m, "rackpaint", (88, 96, 100), k=.5)
    k = [metal(m, f"tank{i}", c, k=.6) for i, c in enumerate(cols)]
    W = rows[0] * (2 * r + 3)
    top = 8 + len(rows) * (2 * r + 5)
    for x in (-L * .34, L * .34):
        for y in (-W / 2 - 2, W / 2 + 2):
            bar(m, b, x - 3, y - 2, 0, x + 3, y + 2, top, "nsewt")
        for i in range(len(rows)):
            bar(m, b, x - 3, -W / 2, 4 + i * (2 * r + 5), x + 3, W / 2, 9 + i * (2 * r + 5), "ewtb")
    for i, n in enumerate(rows):
        for j in range(n):
            y, z = (j - (n - 1) / 2) * (2 * r + 3), 9 + r + i * (2 * r + 5)
            m.tube(k[(i + j) % 3], [(-L / 2, y, z), (-L / 2 + 7, y, z), (L / 2 - 7, y, z), (L / 2, y, z)], [r * .45, r, r, r * .45], 9, 1, 90, caps=b)
    return m


def lockers(n=3, w=24, d=20, h=88, col=(66, 98, 112)):
    """A row of steel lockers, front to +y, back at y = 0."""
    from PIL import ImageDraw
    from medina import bar
    m = Mesh()
    im = F_.dyed("rusty_painted_metal", col, 64, 128, contrast=.5).convert("RGB")
    D = ImageDraw.Draw(im)
    dark, lite = tuple(int(c * .35) for c in col), tuple(min(255, int(c * 1.35)) for c in col)
    D.rectangle((1, 1, 62, 126), outline=dark), D.line((3, 3, 3, 124), fill=lite)
    for y in (14, 19, 24, 104, 109, 114):
        D.line((18, y, 46, y), fill=dark), D.line((18, y + 1, 46, y + 1), fill=lite)
    D.rectangle((50, 58, 54, 72), fill=lite, outline=dark)
    f, s = m.skin("lockerdoor", im), m.skin("lockerside", F_.dyed("rusty_painted_metal", col, 64, 64, contrast=.5))
    W = n * w
    bar(m, s, -W / 2, 0, 5, W / 2, d, h, "nsewtb".replace("n", ""))
    bar(m, s, -W / 2 + 2, 2, 0, W / 2 - 2, d - 3, 5)
    for i in range(n):
        x = -W / 2 + i * w
        m.quad(f, (x + w, d, 5), (x, d, 5), (x, d, h), (x + w, d, h))
    return m
