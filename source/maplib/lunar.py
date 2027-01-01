"""lunar.py: maps on the moon. Ground lit from its normal map, a black sky with stars and the Earth, rock slopes, craters, zones of gravity, airlocks,
and the few big things that stand there. Gravity is trigger_gravity, a normal entity of the game: it needs no plugin."""
import math
import random
import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageEnhance
from scipy import ndimage
from shapely.ops import unary_union
import assets as A
import medina as M
import photo as F_
import sitemarks as K
import town
from mdl import Mesh

LIGHT = .33                                                                     # share of the normal gravity outside: a jump goes 136 units up, 154 with a crouch


class Base(town.Town):
    """A Town in open country: what lies under one of w.modules (plan polygons in the world) has walls of the base, all else is rock."""
    lone = 130000
    modules, walls = (), ("rock", ("panel", "panelfoot", 36))

    def divide(self):
        super().divide()
        home = unary_union(self.modules)
        self.quarters = [(0, 0, t, {}) for t in self.walls]
        self.cells = [(f, int(home.contains(f.representative_point()) and any(a[2].open for a in air)), air) for f, _, air in self.cells]
        shut = unary_union([f for f, _, air in self.cells if not any(a[2].open for a in air)])                                          # needles of rock that would stand alone on the roofs
        thick = shut.buffer(-60, join_style=2).buffer(62, join_style=2)
        roof = town.Area("filler", home, 160, 600, None, "roofing", "sky", 0, None)
        for i, (f, h, air) in enumerate(self.cells):                             # and blades of it, thinner than a man is tall
            if not any(a[2].open for a in air) and all(q[1] < 156 for q in air) and f.distance(home) < 60 and f.intersection(thick).area < .15 * f.area:
                self.cells[i] = (f, 1, [*air, (160, 600, roof)])
                print("blade of rock cut down at", [round(v) for v in f.bounds])
        for g in getattr(shut, "geoms", [shut]):
            if g.area < self.lone:
                self.cells = [(f, 1, [*air, (160, 600, roof)]) if g.contains(f.representative_point()) and not any(a[2].open for a in air) and all(q[1] < 156 for q in air) else (f, h, air) for f, h, air in self.cells]
                print("needle of rock cut down at", [round(v) for v in g.bounds])


# ------------------------------------------------------------ surfaces
def relit(name, sun, rgb, w=512, h=512, deep=1.0, contrast=1.0, part=(0, 0, 1, 1)):
    """A photo texture whose relief is lit by the sun of the map (from its normal map), for floors: right = east, up = north."""
    f = A._files(name)["nor_gl"]["1k"]["jpg"]["url"]
    n = Image.open(A._keep(name, "nor_gl.jpg", f)).convert("RGB")
    c = A.photo(name).resize(n.size)
    if part != (0, 0, 1, 1):
        box = [round(v * n.width) for v in part]
        n, c = n.crop(box), c.crop(box)
    N = np.array(n).astype(float) / 127.5 - 1
    N[..., :2] *= deep
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    s = np.array(sun, float) / np.linalg.norm(sun)
    k = np.clip(N @ s, 0, None)
    k = 1 + (k / k.mean() - 1) * contrast
    g = np.array(c).astype(float).mean(2)
    a = (g / g.mean() * k)[..., None] * np.array(rgb, float)
    return ImageEnhance.Sharpness(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)).enhance(1.2)


def panels(rgb=(204, 206, 204), w=256, h=256, rows=(0, 118), cols=(0, 128), stripe=None, seed=1):
    """Hull of a base: scanned painted metal, cut into plates with seams and rivets."""
    a = np.array(F_.dyed("blue_metal_plate", rgb, w, h, contrast=.35, keep=0)).astype(float)
    r = random.Random(seed)
    ys, xs = [*rows, h], [*cols, w]
    for i in range(len(rows)):
        for j in range(len(cols)):
            a[ys[i]:ys[i + 1], xs[j]:xs[j + 1]] *= r.uniform(.94, 1.03)
    if stripe:
        y0, y1, c = stripe
        a[y0:y1] = a[y0:y1] / 205 * np.array(c, float)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for y in rows:
        d.line((0, y, w, y), fill=(74, 78, 82), width=2), d.line((0, y + 2, w, y + 2), fill=(232, 234, 232), width=1)
    for x in cols:
        d.line((x, 0, x, h), fill=(74, 78, 82), width=2), d.line((x + 2, 0, x + 2, h), fill=(232, 234, 232), width=1)
    for y in rows:
        for x in cols:
            for i in range(8):
                for px, py in ((x + 8 + i * 16, y + 7), (x + 7, y + 8 + i * 15)):
                    d.point((px % w, py % h), fill=(110, 114, 118))
    return im


def hazard(w=64, h=64, step=16):
    a = np.array(F_.dyed("rusty_painted_metal", (206, 158, 44), w, h, contrast=.6)).astype(float)
    y, x = np.mgrid[0:h, 0:w]
    a[((x + y) // step) % 2 == 0] *= .16
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def cells(w=256, h=128):
    """Solar cells."""
    y, x = np.mgrid[0:h, 0:w]
    a = np.zeros((h, w, 3)) + (22, 34, 70)
    r = np.random.default_rng(2)
    a *= (.85 + .35 * np.kron(r.random((h // 32, w // 32)), np.ones((32, 32))))[..., None]
    a[(x % 32 < 1) | (y % 32 < 1)] = (150, 158, 170)
    a[(x % 32 % 8 == 4)] = a[(x % 32 % 8 == 4)] * .7 + 28
    cx, cy = np.minimum(x % 32, 32 - x % 32), np.minimum(y % 32, 32 - y % 32)
    a[cx + cy < 5] = (168, 174, 184)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# ------------------------------------------------------------ the sky
def sky(folder, name, sun, earth=(210, 34), wide=9.0, size=256, seed=5):
    """Black, stars, the Earth at (turn, height in degrees), hills along the horizon."""
    from pathlib import Path
    folder.mkdir(parents=True, exist_ok=True)
    pic = next(p for p in sorted((A.STORE / "sk_earthball").rglob("*")) if p.suffix.lower() in (".png", ".jpg", ".jpeg") and "ormal" not in p.name)
    E = np.array(Image.open(Path(pic)).convert("RGB").resize((1024, 512), Image.LANCZOS)).astype(float)
    r = np.random.default_rng(seed)
    v = r.standard_normal((2600, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    band = np.array((.5, .3, .81)) / np.linalg.norm((.5, .3, .81))
    v = v[(np.abs(v @ band) < .22) | (r.random(len(v)) < .45)]
    mag = 34 + 215 * r.random(len(v)) ** 5
    tint = np.array(((1, .92, .82), (1, 1, 1), (.84, .91, 1)))[r.integers(0, 3, len(v))]
    s = np.array(sun, float) / np.linalg.norm(sun)
    a, e = map(math.radians, earth)
    c = np.array((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    right = np.cross(c, (0, 0, 1.))
    right /= np.linalg.norm(right)
    up, R = np.cross(right, c), math.radians(wide)
    k = 3
    n = size * k
    S, T = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, 1 - (np.arange(n) + .5) / n * 2)
    o = np.ones_like(S)
    t = np.linspace(0, math.tau, 4097)
    rr = random.Random(seed)
    ridge = lambda lo, hi, ks: lo + (hi - lo) * (lambda q: (q - q.min()) / np.ptp(q))(sum(np.sin(j * t + rr.uniform(0, 6)) / j ** .8 for j in ks))  # noqa: E731
    hills = [(ridge(.045, .15, range(2, 24)), (74, 73, 71)), (ridge(.01, .075, range(5, 60)), (104, 102, 98))]
    for suf, q in {"rt": (o, -S, T), "lf": (-o, S, T), "bk": (S, o, T), "ft": (-S, -o, T), "up": (-T, -S, o), "dn": (T, -S, -o)}.items():
        d = np.stack(q, -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        out = np.zeros((n, n, 3)) + (3, 3, 5)
        glow = np.exp(-((d @ band) / .16) ** 2)
        out += glow[..., None] * np.array((9, 9, 12))
        for p, g, h in zip(v, mag, tint):                                      # each star two of the coarse points wide
            m = {"rt": (p[0], -p[1], p[2]), "lf": (-p[0], p[1], p[2]), "bk": (p[1], p[0], p[2]), "ft": (-p[1], -p[0], p[2]), "up": (p[2], -p[1], -p[0]), "dn": (-p[2], -p[1], p[0])}[suf]
            if m[0] > .3 and abs(m[1]) < m[0] and abs(m[2]) < m[0]:
                x, y = int((m[1] / m[0] + 1) / 2 * n), int((1 - m[2] / m[0]) / 2 * n)
                w = 3 if g < 150 else 5
                out[max(0, y - w // 2):y + w // 2 + 1, max(0, x - w // 2):x + w // 2 + 1] += g * h
        z = np.arccos(np.clip(d @ c, -1, 1)) / R                               # the Earth: a ball lit by the same sun
        on = z < 1.12
        if on.any():
            X, Y = (d @ right) / math.sin(R), (d @ up) / math.sin(R)
            Z = np.sqrt(np.clip(1 - X ** 2 - Y ** 2, 0, 1))
            P = X[..., None] * right + Y[..., None] * up - Z[..., None] * c
            day = np.clip((P @ np.array((s[0], s[1], .12)) + .28) * 1.5, 0, 1)
            lon, lat = np.arctan2(X, Z) + .35, np.arcsin(np.clip(Y, -1, 1))
            col = E[np.clip(((.5 - lat / math.pi) * 511).astype(int), 0, 511), (((lon / math.tau) + .02) % 1 * 1023).astype(int)] * 1.15 + 8
            rim = np.clip(1 - Z, 0, 1)[..., None] ** 3 * np.array((70, 120, 190.))
            ball = (col + rim) * (day[..., None] * .97 + .03)
            edge = np.clip((1 - z) * R / (2 / n) / 2, 0, 1)[..., None]
            air = np.exp(-np.clip(z - 1, 0, None) / .035)[..., None] * day[..., None] * np.array((40, 78, 130.)) * (z > .97)[..., None]
            out = np.where((z < 1)[..., None], out * (1 - edge) + ball * edge, out + air)
        el, az = np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])), np.arctan2(d[..., 1], d[..., 0]) % math.tau
        for H, rgb in hills:
            j = (az / math.tau * 4096).astype(int)
            top, dip = H[j], np.gradient(ndimage.gaussian_filter1d(H, 3, mode="wrap"))[j]
            side = np.clip(.72 + 260 * dip * np.sin(math.atan2(s[1], s[0]) - az) * -1 - .3 * np.cos(math.atan2(s[1], s[0]) - az), .22, 1.35)
            under = el < top
            shade = side * (1 - .22 * np.clip((top - el) / .1, 0, 1))
            out = np.where(under[..., None], np.array(rgb, float) * shade[..., None], out)
        Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((size, size), Image.BOX).save(folder / f"{name}{suf}.tga")


# ------------------------------------------------------------ gravity
def gravity(w, dense=()):
    """Every bit of air belongs to a zone: light under the open sky, normal in rooms and in the areas named in `dense`. Call after carve_town()."""
    zones = {}
    for f, _, air in w.cells:
        for z0, z1, a in air:
            n = a.name.rstrip("0123456789")
            light = (a.open or n in w.airless) and n not in dense
            top = z1
            if n in dense and a.open:
                top = a.z0 + 132
                zones.setdefault((True, top, z1), []).append(f)
            zones.setdefault((light, z0 - 12, top), []).append(f)
    bodies = {True: [], False: []}
    for (light, z0, z1), F in zones.items():
        g = unary_union(F)
        for p in getattr(g, "geoms", [g]):
            for P in town.merged(town.triangles(p.simplify(0))):
                w.m.hull([(int(x), int(y), int(z)) for x, y in P for z in (z0, z1)], "AAATRIGGER", bodies[light])
    for light, b in bodies.items():
        for i in range(0, len(b), 60):
            w.m.ent("trigger_gravity", b[i:i + 60], gravity=LIGHT if light else 1)
    print("gravity:", {k: len(v) for k, v in bodies.items()})


def airlock(w, x, y, yaw, wide=96, h=108, z=0, name="lock", wait=3):
    """Two leaves that slide into the walls when somebody comes near. yaw: the way through. Position in plan units."""
    X, Y = w.P(x, y)
    c, s = round(math.cos(math.radians(yaw))), round(math.sin(math.radians(yaw)))
    q = lambda u, v: (X + c * u - s * v, Y + s * u + c * v)  # noqa: E731
    for k in (-1, 1):
        b = []
        for v0, v1, t in ((0, 10, "hazard"), (10, wide / 2 + 4, "lockdoor")):
            a, e = q(-6, k * v0), q(6, k * v1)
            w.m.box(min(a[0], e[0]), min(a[1], e[1]), z, max(a[0], e[0]), max(a[1], e[1]), z + h, t, b)
        w.m.ent("func_door", b, targetname=name, angles=f"0 {(yaw + 90 * k) % 360:.0f} 0", speed=110, wait=wait, lip=6, dmg=0, movesnd=3, stopsnd=2, spawnflags=0, zhlt_lightflags=0)
    b = []
    a, e = q(-140, -wide / 2 + 4), q(140, wide / 2 - 4)
    w.m.box(min(a[0], e[0]), min(a[1], e[1]), z, max(a[0], e[0]), max(a[1], e[1]), z + 80, "AAATRIGGER", b)
    w.m.ent("trigger_multiple", b, target=name, wait=.4)


# ------------------------------------------------------------ ground
def talus(w, tex="rock", seed=3, reach=104, skip=()):
    """Slopes of broken rock against the foot of every cliff: no straight wall stands bare. skip: [(x, y, r)] in plan units."""
    r, n = random.Random(seed), 0
    away = [(*w.P(x, y), q) for x, y, q in skip]
    for a, b, lo, hi, t, q, home, nn in sorted(w.fronts(120), key=lambda f: (f[0][0], f[0][1], f[2])):
        if t != tex or not q.open or lo > q.z0 + 4 or q.base:
            continue
        L = math.dist(a, b)
        k = max(2, round(L / 150))
        far = reach if q.rank == 2 else reach * .62
        node = []
        for i in range(k + 1):
            end = i in (0, k)
            p = a + (b - a) * (i + (0 if end else r.uniform(-.25, .25))) / k
            tall = min(hi - lo - 30, r.uniform(130, 300)) * (.75 if end else 1)
            d = 18 if end else r.uniform(.45, 1) * far
            if any(math.dist(p, s[:2]) < s[2] for s in away):
                d = 0
            node.append((p, tall, d, r.uniform(.35, .6)))
        for (p0, h0, d0, m0), (p1, h1, d1, m1) in zip(node, node[1:]):
            if not d0 or not d1 or d0 + d1 < 40:                                # too thin a sliver breaks the compiler
                continue
            P = []
            for p, h, d, m_ in ((p0, h0, d0, m0), (p1, h1, d1, m1)):
                P += [(*(p - nn * 4), lo - 8), (*(p - nn * 4), lo + h), (*(p + nn * d), lo - 8), (*(p + nn * d * .62), lo + h * m_)]
            w.m.hull([tuple(round(v) for v in p) for p in P], tex, w.m.detail)
            n += 1
    print("slopes:", n)


def crater(w, x, y, r, high=28, wide=62, z=0, n=10, seed=0, tex="regolith"):
    """Rim of a small crater: one can walk over it, and lie behind it."""
    X, Y = w.P(x, y)
    q = random.Random(seed)
    k = [(math.tau * i / n + q.uniform(-.1, .1), q.uniform(.9, 1.1), q.uniform(.75, 1.15) * high) for i in range(n)]
    for (a0, s0, h0), (a1, s1, h1) in zip(k, k[1:] + k[:1]):
        P = []
        for a, s, h in ((a0, s0, h0), (a1, s1, h1)):
            for d, e in ((r * s - wide * .42, -4), (r * s, h), (r * s + wide * .7, -4)):
                P.append((round(X + math.cos(a) * d), round(Y + math.sin(a) * d), round(z + e)))
        w.m.hull(P, tex, w.m.detail)


def rock(kind, units, n=90, squash=(1, 1, 1)):
    """Scanned moon rock."""
    return A.thing(f"moon_rock_0{kind}", n, units, size=128, light=.8, sat=.2, squash=squash)


# ------------------------------------------------------------ things
def metal(m, name="alu", rgb=(168, 172, 176), k=.4):
    return m.skin(name, F_.dyed("rusty_painted_metal", rgb, 64, 64, contrast=k))


def solar(L=190, D=104, low=26, high=92):
    """Tilted field of cells on two posts, about 40 triangles. Faces -y."""
    m = Mesh()
    c, f = m.skin("solar", cells()), metal(m)
    dy, dz = D / 2 * .8, (high - low) / 2
    mid = (low + high) / 2
    P = lambda x, s, o: (x, s * dy - o * .5, mid + s * dz + o * .8)  # noqa: E731
    m.quad(c, P(-L / 2, -1, 3), P(L / 2, -1, 3), P(L / 2, 1, 3), P(-L / 2, 1, 3))
    m.quad(f, P(L / 2, -1, 0), P(-L / 2, -1, 0), P(-L / 2, 1, 0), P(L / 2, 1, 0))
    for s in (-1, 1):
        q = [P(-L / 2, s, 0), P(L / 2, s, 0), P(L / 2, s, 3), P(-L / 2, s, 3)]
        m.quad(f, *(q if s < 0 else q[::-1]))
    for x in (-L * .3, L * .3):
        m.tube(f, [(x, 0, 0), (x, 0, mid)], [4, 4], 6, 1, 64)
        m.tube(f, [(x, 0, mid * .5), (x, dy * .7, mid + dz * .7)], [2, 2], 4, 1, 64)
    return m


def shelves(w=92, d=22, h=92):
    """Steel shelves, about 70 triangles."""
    m = Mesh()
    f, b = metal(m, "shelfpost", (92, 98, 104)), metal(m, "shelfboard", (150, 154, 156))
    for i in range(4):
        z = 6 + i * (h - 10) / 3
        m.board(b, -w / 2, -d / 2, z, w / 2, d / 2, z + 2.5, "nsewt", 64)
    for x in (-1, 1):
        for y in (-1, 1):
            m.board(f, x * w / 2 - 1.5, y * d / 2 - 1.5, 0, x * w / 2 + 1.5, y * d / 2 + 1.5, h, "nsew", 64)
    return m


def gantry(H=330, a=60):
    """Steel tower beside the rocket: posts and braces, floors are brushes."""
    m = Mesh()
    f = metal(m, "gantry", (188, 98, 48), .7)
    for x in (-a, a):
        for y in (-a, a):
            m.tube(f, [(x, y, 0), (x, y, H)], [4.5, 4.5], 4, 1, 96)
    for i in range(3):
        z0, z1 = H * i / 3 + 6, H * (i + 1) / 3 - 8
        for s in (-1, 1):
            m.tube(f, [(-a * s, a, z0), (a * s, a, z1)], [2, 2], 3, 1, 96)
    return m


def derrick(H=300, a=150, b=40):
    """Four legs that meet over the shaft."""
    m = Mesh()
    f = metal(m, "derrick", (206, 158, 52), .7)
    q = lambda t: a + (b - a) * t  # noqa: E731
    for x in (-1, 1):
        for y in (-1, 1):
            m.tube(f, [(x * a, y * a, 0), (x * b, y * b, H)], [7, 5], 5, 1, 96)
    for t in (.36, .68, 1):
        r = q(t)
        P = [(-r, -r), (r, -r), (r, r), (-r, r)]
        for u, v in zip(P, P[1:] + P[:1]):
            m.tube(f, [(*u, H * t), (*v, H * t)], [3, 3], 4, 1, 96)
    return m


def porthole(r=17):
    m = Mesh()
    ring, glass = metal(m, "portring", (150, 154, 158), .5), Image.new("RGB", (32, 32), (20, 26, 34))
    ImageDraw.Draw(glass).polygon([(0, 22), (22, 0), (30, 0), (0, 30)], fill=(64, 84, 104))
    g = m.skin("portglass", glass)
    at = lambda q, y: [(-q * math.cos(i / 10 * math.tau), y, q * math.sin(i / 10 * math.tau)) for i in range(10)]  # noqa: E731
    m.fan(g, at(r - 4, 2), (0, 1, 0))
    a, b, c = at(r + 3, 0), at(r, 5), at(r - 4, 2)
    m.grid(ring, [a, b, c], np.linspace(0, 3, 11), (0, .5, 1), both=True)
    return m


def quilt_a(w=96, h=104):
    """A: gold thermal blanket laced to the wall, the letter sewn on in black tape."""
    m, s = Mesh(), 2
    n = np.random.default_rng(4)
    z = ndimage.gaussian_filter(n.standard_normal((h * s, w * s)), 3)
    z += .5 * ndimage.gaussian_filter(n.standard_normal((h * s, w * s)), 1.2) / 2
    gy, gx = np.gradient(z / z.std())
    k = np.clip(.62 + 1.5 * (gx + gy), .18, 1.7)
    a = k[..., None] * np.array((206, 148, 52.)) + np.clip(k - 1.2, 0, 1)[..., None] * 160
    yy, xx = np.mgrid[0:h * s, 0:w * s]
    seam = (xx % 48 < 2) | (yy % 52 < 2)
    a[seam] *= .55
    g = np.array(K.glyph("A", w * s, h * s, round(h * s * .66)).convert("L")).astype(float)[..., None] / 255
    a = a * (1 - g) + g * np.array((26, 26, 30.)) * (.8 + .35 * k[..., None])
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((128, 128), Image.LANCZOS)
    c = m.skin("foilA", im)
    cols = np.linspace(0, 1, 7)
    rows = [[(w * (.5 - u), 3 + 2.4 * math.sin(u * 14 + v * 5) + 3 * v, h * (1 - v)) for u in cols] for v in (0, .5, 1)]
    m.grid(c, rows, cols, (0, .5, 1), closed=False, both=True)
    e = metal(m)
    for x in (-w / 2, w / 2):
        m.tube(e, [(x, 3, h + 2), (x, 3, -2)], [2, 2], 4, 1, 64)
    m.tube(e, [(-w / 2 - 3, 3, h + 1), (w / 2 + 3, 3, h + 1)], [2, 2], 4, 1, 64)
    return m


def cores_b(w=74, h=104):
    """B: drill cores, the long round stones that come out of a core drill, bolted to the wall as a letter."""
    m = Mesh()
    a = np.array(F_.dyed("rock_face_03", (176, 172, 164), 64, 128, contrast=.9)).astype(float)
    r = np.random.default_rng(6)
    for y in np.sort(r.integers(0, 128, 7)):
        a[y:y + r.integers(4, 16)] *= r.uniform(.6, 1.3)
    k = m.skin("core", Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    end, c = m.skin("coreend", F_.dyed("rock_face_03", (190, 186, 178), 32, 32)), metal(m, "clamp", (206, 158, 52))
    for s in K.strokes("B", w, h):
        p = [(-x, 9, z) for x, z in s]
        if len(p) > 2:
            p = p[::2] if len(p) % 2 else p[:1] + p[1:-1:2] + p[-1:]
        for u, v in zip(p, p[1:]):
            u, v = np.array(u, float), np.array(v, float)
            d = (v - u) / np.linalg.norm(v - u)
            m.tube(k, [tuple(u + d * 1.5), tuple(v - d * 1.5)], [7, 7], 8, 1, 60, caps=end)
        x, _, z = p[len(p) // 2]
        m.tube(c, [(x, 0, z - 5), (x, 17.4, z - 5)], [1.8, 1.8], 4, 1, 30)
    return m
