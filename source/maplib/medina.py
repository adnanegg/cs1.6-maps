"""medina.py: pieces of an old North African town: doors, lattice windows, tiled eaves, awnings, stalls, washing, dyer's gear.

Wall pieces stand with their back to the plane y = 0, the middle at x = 0 and the front towards +y. Every picture is a photograph (Poly Haven) in another
colour, with joints, studs and tiles drawn into it. Scans from Sketchfab are named sk_*, see lab/sketchfab.py.
"""
import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import assets as A
import photo as F_
from mdl import Mesh

GLAZE = {"blue": (36, 82, 150), "green": (34, 112, 82), "white": (204, 186, 150), "ochre": (206, 146, 52), "black": (40, 38, 44), "turq": (52, 146, 150), "red": (150, 58, 44)}
WOOL = {"red": (148, 46, 38), "saffron": (200, 138, 52), "indigo": (50, 66, 116), "green": (78, 106, 70), "rose": (174, 96, 92), "sand": (196, 172, 132), "white": (208, 198, 176), "sky": (98, 134, 156)}          # madder, saffron, indigo, henna: plant colours, never pure


def grain(im, photo, much=1.0, part=(0, 0, .5, .5)):
    """Give a drawn picture the dirt and light of a photograph."""
    a = np.array(im.convert("RGB")).astype(float)
    g = np.array(F_.surface(photo, im.width, im.height, part=part)).astype(float).mean(2, keepdims=True)
    return Image.fromarray((a * (1 + (g / g.mean() - 1) * much)).clip(0, 255).astype(np.uint8))


def zellige(a="blue", b="green", c="ochre", size=128, border=False):
    """Cut tiles: eight-pointed stars and crosses. Repeats without a seam."""
    n, k = 64, 4
    im = Image.new("RGB", (n * k, n * k), GLAZE["white"])
    d = ImageDraw.Draw(im)
    joint = (150, 140, 120)
    rnd = random.Random(5)

    def vary(rgb):
        f = rnd.uniform(.86, 1.12)
        return tuple(min(255, int(v * f)) for v in rgb)

    def star(cx, cy, r, col):
        for t in (0, 45):
            p = [((cx + r * math.cos(math.radians(t + 45 + 90 * i))) * k, (cy + r * math.sin(math.radians(t + 45 + 90 * i))) * k) for i in range(4)]
            d.polygon(p, fill=col)
    s = 32
    for i in range(-1, 3):
        for j in range(-1, 3):
            x, y = i * s, j * s
            rnd.seed((i % 2) * 7 + (j % 2) * 3)
            star(x, y, 17.6, joint), star(x, y, 16.4, vary(GLAZE[a if (i + j) % 2 else b]))
            star(x, y, 9, joint), star(x, y, 7.6, vary(GLAZE["white"])), d.ellipse(((x - 3) * k, (y - 3) * k, (x + 3) * k, (y + 3) * k), fill=GLAZE[c])
            u, v = x + s / 2, y + s / 2
            d.polygon([((u + p) * k, (v + q) * k) for p, q in ((0, -7), (7, 0), (0, 7), (-7, 0))], fill=joint)
            d.polygon([((u + p) * k, (v + q) * k) for p, q in ((0, -5.6), (5.6, 0), (0, 5.6), (-5.6, 0))], fill=vary(GLAZE[c]))
    im = im.resize((size, size), Image.LANCZOS)
    return grain(im, "worn_tile_floor", .55)


def foot(photo, rgb, light=1.0, size=128):
    """Lime wash in a strong colour for the lowest part of a wall, rubbed off along its upper edge."""
    return F_.dyed(photo, tuple(v * light for v in rgb), size, size, contrast=1.15)


def leafwood(rgb, studs=True):
    """Leaf of a door: boards in worn paint with rows of iron studs."""
    im = F_.dyed("rough_pine_door", rgb, 128, 256, part=(0, 0, .5, 1), keep=.18, contrast=1.25)
    d = ImageDraw.Draw(im)
    dark, hi = tuple(int(v * .35) for v in rgb), tuple(min(255, int(v * 1.35)) for v in rgb)
    d.line((63, 0, 63, 256), fill=dark, width=3)
    for y0, y1 in ((14, 84), (98, 168), (182, 246)):
        for x0 in (9, 73):
            d.rectangle((x0, y0, x0 + 45, y1), outline=dark, width=3)
            d.line((x0 + 3, y1 - 2, x0 + 43, y1 - 2), fill=hi), d.line((x0 + 44, y0 + 3, x0 + 44, y1 - 3), fill=hi)
    if studs:
        for y in (91, 175):
            for x in range(8, 126, 11):
                d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(52, 46, 40)), d.ellipse((x - 2, y - 3, x, y - 1), fill=(170, 156, 130))
    for x in (54, 73):
        d.ellipse((x - 6, 118, x + 6, 132), outline=(196, 160, 84), width=3)
    return im


def lattice(rgb):
    """Turned wood grille with the dark of a room behind it."""
    im = Image.new("RGB", (128, 128), (22, 18, 16))
    d = ImageDraw.Draw(im)
    lo, hi = tuple(int(v * .55) for v in rgb), rgb
    for i in range(-128, 256, 16):
        for w, c in ((5, lo), (3, hi)):
            d.line((i, 0, i + 128, 128), fill=c, width=w), d.line((i + 128, 0, i, 128), fill=c, width=w)
    for i in range(0, 129, 16):
        for j in range(0, 129, 16):
            d.ellipse((i - 3, j - 3, i + 3, j + 3), fill=hi)
            d.ellipse((i + 5, j + 5, i + 11, j + 11), fill=hi)
    d.rectangle((0, 0, 127, 127), outline=lo, width=7), d.rectangle((2, 2, 125, 125), outline=hi, width=4)
    return grain(im, "weathered_brown_planks", .7)


def cloth(rgb, rgb2=None, bands=6, size=128):
    im = np.array(F_.dyed("rough_linen", rgb, size, size, contrast=1.3)).astype(float)
    if rgb2:
        im2 = np.array(F_.dyed("rough_linen", rgb2, size, size, contrast=1.3)).astype(float)
        sel = (np.arange(size) * bands // size) % 2 == 1
        im[:, sel] = im2[:, sel]
    fold = 1 + .10 * np.sin(np.arange(size) / size * math.tau * 5 + 1)[None, :, None] * np.linspace(.3, 1, size)[:, None, None]
    return Image.fromarray((im * fold).clip(0, 255).astype(np.uint8))


def crate():
    a = np.array(A.shot(A.load("wooden_crate_01"), (200, 200), 90, 0, keep=False)[0].convert("RGB").crop((10, 11, 192, 197)).resize((128, 128))).astype(float)
    return Image.fromarray((a * (1.45, 1.45, 1.4)).clip(0, 255).astype(np.uint8))


@lru_cache(None)
def pic(name):
    k, _, c = name.partition("_")
    if k == "door":
        return leafwood({"blue": (58, 108, 158), "green": (62, 112, 88), "brown": (132, 84, 48), "red": (138, 58, 44)}[c])
    if k == "grille":
        return lattice({"blue": (92, 146, 188), "brown": (150, 100, 58), "green": (84, 136, 104)}[c])
    if k == "wool":
        return cloth(WOOL[c])
    if k == "band":
        a, b = c.split("+")
        return cloth(WOOL[a], WOOL[b])
    if k == "zel":
        return zellige(*c.split("+"))
    if k == "trim":                                                                             # plaster in the colour of the wall it sits on
        return F_.dyed("plastered_wall_02", tuple(int(v) for v in c.split("+")), 64, 64, contrast=1.3)
    if k == "lamp":
        return F_.dyed("rusty_painted_metal", (150, 112, 54), 128, 128, contrast=.9)
    return {"crate": crate, "soot": lambda: F_.dyed("clay_plaster", (30, 24, 20), 64, 64), "bricks": lambda: F_.surface("rough_plaster_brick_02", 128, 128, 1.0, part=(.5, .5, 1, 1)), "enamel": lambda: Image.new("RGB", (8, 8), (30, 62, 104)), "plaster": lambda: F_.surface("plastered_wall_02", 128, 128, 1.25, (1.05, 1, .92)), "tiles": lambda: F_.dyed("clay_roof_tiles", (44, 118, 84), 128, 128, part=(0, 0, .5, .5), keep=.12, contrast=1.3), "terra": lambda: F_.surface("clay_roof_tiles", 128, 128, 1.25, part=(0, 0, .5, .5)),
            "wood": lambda: F_.surface("weathered_brown_planks", 128, 128, .82, (1.06, .98, .88), part=(0, 0, .5, .5)), "old": lambda: F_.surface("old_planks_02", 128, 128, 1.05, part=(0, 0, .5, .5)), "iron": lambda: F_.dyed("rusty_painted_metal", (62, 56, 52), 64, 64), "clay": lambda: F_.dyed("clay_floor_001", (186, 104, 66), 128, 128, contrast=1.4),
            "ember": lambda: Image.new("RGB", (16, 16), (222, 96, 30)), "glow": lambda: Image.new("RGB", (16, 16), (255, 214, 140)), "leather": lambda: F_.dyed("brown_leather", (178, 112, 56), 128, 128, contrast=1.6), "hide": lambda: F_.dyed("brown_leather", (208, 168, 74), 128, 128, contrast=1.7), "sack": lambda: F_.dyed("hessian_230", (176, 146, 100), 128, 128, contrast=1.3),
            "bread": lambda: F_.dyed("clay_floor_001", (206, 148, 78), 64, 64, contrast=2)}[name]()


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return names[0]


def face(m, skin, x0, z0, x1, z1, y, uv=(0, 0, 1, 1)):
    """Upright picture towards +y."""
    m.quad(skin, (x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), uv)


def bar(m, skin, x0, y0, z0, x1, y1, z1, faces="newtb", scale=64):
    m.board(skin, x0, y0, z0, x1, y1, z1, faces, scale)


def keyhole(w, h, n=9):
    """Outline of a horseshoe arch from the lower right corner to the lower left, seen as (x, z)."""
    r, dip = w / 2 * 1.10, math.radians(24)
    spring = h - r
    a = np.linspace(-dip, math.pi + dip, n)
    return [(w / 2, 0), *[(r * math.cos(t), spring + r * math.sin(t)) for t in a], (-w / 2, 0)]


def door(col="blue", w=62, h=112, tile="zel_blue+green+ochre", trim="plaster"):
    """House door under a horseshoe arch, in a frame of cut tiles."""
    m = Mesh()
    d, T, P, W = use(m, "door_" + col), use(m, tile), use(m, trim), use(m, "wood")
    H = h - 10
    O = keyhole(w, H)
    X, Y, y, mz = w / 2 + 15, 6, 1.2, h * .5
    front = lambda sk, tri, yy, f: m.strip(sk, [((q[0], yy, q[1]), (0, 1, 0), *f(q)) for q in (tri if (tri[1][0] - tri[0][0]) * (tri[2][1] - tri[0][1]) - (tri[1][1] - tri[0][1]) * (tri[2][0] - tri[0][0]) < 0 else tri[::-1])])  # noqa: E731
    leaf = lambda q: (min(1, max(0, .5 - q[0] / (w * 1.12))), 1 - q[1] / H)  # noqa: E731
    front(d, [O[-1], O[0], (0, mz)], y, leaf)
    for a, b in zip(O, O[1:]):
        front(d, [a, b, (0, mz)], y, leaf)
        m.quad(P, (a[0], y, a[1]), (a[0], Y, a[1]), (b[0], Y, b[1]), (b[0], y, b[1]), (0, 0, .3, .3), both=True)

    def outer(q):
        dx, dz = q[0], q[1] - mz
        if dz <= 0:
            return (math.copysign(X, dx), q[1])
        k = min(X / max(abs(dx), 1e-6), (h - mz) / dz)
        return (dx * k, mz + dz * k)
    R = [outer(q) for q in O]
    for a, b, c, e in zip(O, O[1:], R[1:], R):
        corner = [(math.copysign(X, c[0] + e[0]), h)] if abs(abs(c[0]) - abs(e[0])) > .1 and abs(c[1] - e[1]) > .1 else []
        ring = [a, b, c, *corner, e]
        for i in range(1, len(ring) - 1):
            t = [ring[0], ring[i], ring[i + 1]]
            front(T, t, Y, lambda q: ((q[0] + X) / (2 * X), 1 - q[1] / h))
    m.skins[T] = pic(tile).resize((96, 96), Image.LANCZOS)
    big = Image.new("RGB", (192, 256))                                                          # the frame is covered once by one picture of many tiles
    q = pic(tile).resize((64, 64), Image.LANCZOS)
    for u in range(3):
        for v in range(4):
            big.paste(q, (u * 64, v * 64))
    m.skins.pop(T)
    T2 = m.skin("frame" + tile, big)
    m.strips[T2] = m.strips.pop(T)
    for x0, x1 in ((-X - 5, -X), (X, X + 5)):
        bar(m, P, x0, 0, 0, x1, Y + 3, h + 5)
    bar(m, P, -X, 0, h, X, Y + 3, h + 5)
    bar(m, W, -w / 2 - 6, 0, 0, w / 2 + 6, 10, 4, "newt")
    return m


def window(col="blue", w=52, h=64, hood=True, box=0):
    """Wooden grille; with box > 0 a lattice bay that hangs over the street."""
    m = Mesh()
    g, s = use(m, "grille_" + col), use(m, "wood")
    if box:
        face(m, g, -w / 2, 0, w / 2, h, box)
        for x, n in ((-w / 2, -1), (w / 2, 1)):
            q = [(x, box, 0), (x, 0, 0), (x, 0, h), (x, box, h)]
            m.quad(g, *(q if n > 0 else [q[1], q[0], q[3], q[2]]), (0, 0, box / w, 1))
        bar(m, s, -w / 2 - 3, 0, -5, w / 2 + 3, box + 3, 0), bar(m, s, -w / 2 - 3, 0, h, w / 2 + 3, box + 3, h + 4)
        for x in (-w / 2 + 6, w / 2 - 6):
            m.quad(s, (x + 3, 0, -26), (x - 3, 0, -26), (x - 3, box, -5), (x + 3, box, -5))
            m.tri(s, (x + 3, 0, -26), (x + 3, box, -5), (x + 3, 0, -5)), m.tri(s, (x - 3, 0, -5), (x - 3, box, -5), (x - 3, 0, -26))
    else:
        face(m, g, -w / 2, 0, w / 2, h, 1.5)
        for x in (-w / 2 - 5, w / 2):
            bar(m, s, x, 0, 0, x + 5, 5, h, "new")
        bar(m, s, -w / 2 - 8, 0, -5, w / 2 + 8, 8, 0), bar(m, s, -w / 2 - 5, 0, h, w / 2 + 5, 5, h + 4)
    if hood:                                                                                    # little roof of glazed tiles
        t, z, D, W = use(m, "tiles"), h + (18 if not box else 16), (box or 0) + 16, w / 2 + 10
        m.quad(t, (W, D, z - 12), (-W, D, z - 12), (-W, 0, z + 6), (W, 0, z + 6), (0, 0, 1, .4))
        for x in (-W, W):
            q = [(x, 0, z - 12), (x, D, z - 12), (x, 0, z + 6)]
            m.tri(s, *(q if x > 0 else (q[0], q[2], q[1]))) if False else m.tri(s, *(q if x < 0 else (q[0], q[2], q[1])), both=True)
        m.quad(s, (W, 0, z - 12), (-W, 0, z - 12), (-W, D, z - 12), (W, D, z - 12))
    return m


def eaves(L, tile="tiles", deep=13, trim="plaster"):
    """Cornice with a row of tiles along the top of a wall. Its top is at z = 0."""
    m = Mesh()
    t, p = use(m, tile), use(m, trim)
    n = max(1, round(L / 96))
    for i in range(n):
        a, b = L / 2 - L * i / n, L / 2 - L * (i + 1) / n
        m.quad(t, (a, deep, -13), (b, deep, -13), (b, 0, -1), (a, 0, -1), (0, 0, 1, .3))
    m.quad(p, (L / 2, 3, -21), (-L / 2, 3, -21), (-L / 2, deep - 1, -13), (L / 2, deep - 1, -13), (0, 0, 1, .15))
    return m


def lantern(arm=26):
    """Brass lantern on an iron arm; its top hangs at z = 0."""
    m = Mesh()
    i = use(m, "iron")
    q = A.thing("sk_lantern_b", 384, 26)
    P = np.array([c[0] for v in q.strips.values() for s in v for c in s])
    c = (P.min(0) + P.max(0)) / 2
    top = P[:, 2].max()
    k, g = use(m, "lamp_"), use(m, "glow")
    H = np.ptp(P[:, 2])
    zl, zh = -6 - H * .72, -6 - H * .52
    for v in q.strips.values():
        for s in v:
            z = np.mean([p[0][2] for p in s]) - top
            m.strips.setdefault(k, []).append([((p[0][0] - c[0], p[0][1] - c[1] + arm, p[0][2] - top - 6), *p[1:]) for p in s])
    R = np.ptp(P[:, 0]) / 2 * .84
    for t in np.arange(8) * math.tau / 8 + .39:                                                 # lit panes between the ribs
        x, y = math.cos(t) * R, math.sin(t) * R
        u = np.array((-math.sin(t), math.cos(t))) * R * .24
        m.quad(g, (x - u[0], y - u[1] + arm, zl), (x + u[0], y + u[1] + arm, zl), (x + u[0], y + u[1] + arm, zh), (x - u[0], y - u[1] + arm, zh))
    if not arm:
        m.tube(i, [(0, 0, -9), (0, 0, 22)], .8, 4)                                          # chain up to the ceiling
    if arm:
        m.tube(i, [(0, 0, -14), (0, arm * .5, 2), (0, arm, 0), (0, arm, -6)], 1.1, 4)
        bar(m, i, -3, 0, -22, 3, 2, 4, "newtb")
    return m


def awning(span, wide=110, col="band_red+sand", sag=22, n=5):
    """Cloth from house to house: hangs between x = -span/2 and span/2."""
    m = Mesh()
    c, r = use(m, col), use(m, "sack")
    xs = np.linspace(-span / 2, span / 2, n + 1)
    z = lambda x: -sag * (1 - (2 * x / span) ** 2)  # noqa: E731
    for a, b in zip(xs, xs[1:]):
        for s in (1, -1):
            q = [(a, -wide / 2, z(a)), (b, -wide / 2, z(b)), (b, wide / 2, z(b)), (a, wide / 2, z(a))]
            nn = (0, 0, s)
            m.quad(c, *(q if s > 0 else [q[1], q[0], q[3], q[2]]), ((a + span / 2) / span, 0, (b + span / 2) / span, 1), n=nn)
    for y in (-wide / 2, wide / 2):
        for a, b in zip(xs, xs[1:]):
            m.quad(c, (a, y, z(a) - 9), (b, y, z(b) - 9), (b, y, z(b)), (a, y, z(a)), (0, .8, 1, 1), both=True)
    return m


def washing(span, seed=1, sag=14, posts=0):
    """Clothes and dyed wool on a line across the street."""
    m, r = Mesh(), random.Random(seed)
    k = use(m, "sack")
    z = lambda x: -sag * (1 - (2 * x / span) ** 2)  # noqa: E731
    xs = np.linspace(-span / 2, span / 2, 5)
    m.tube(k, [(x, 0, z(x)) for x in xs], .7, 3)
    for x in (-span / 2, span / 2) if posts else ():
        m.tube(use(m, "wood"), [(x, 0, -posts), (x, 0, 4)], 2.2, 5)
    x = -span / 2 + 16
    names = [n for n in WOOL]
    while x < span / 2 - 30:
        w, h = r.uniform(18, 36), r.uniform(28, 52)
        if x + w > span / 2 - 10:
            break
        c = use(m, "wool_" + r.choice(names))
        y = r.uniform(-2, 2)
        m.quad(c, (x, y, z(x) - h), (x + w, -y, z(x + w) - h), (x + w, 0, z(x + w)), (x, 0, z(x)), (0, 0, w / 50, 1), both=True)
        x += w + r.uniform(5, 16)
    return m


def skeins(L, seed=1):
    """Pole with hanks of wet wool, for the dyers' street."""
    m, r = Mesh(), random.Random(seed)
    w = use(m, "wood")
    m.tube(w, [(-L / 2, 0, 0), (L / 2, 0, 0)], 2.2, 5)
    cols, x, i = ["red", "saffron", "indigo", "green", "rose"], -L / 2 + 12, r.randrange(5)
    while x < L / 2 - 14:
        c = use(m, "wool_" + cols[(i + int((x + L) // 60)) % 5])
        h = r.uniform(44, 60)
        for y in (-3.5, 3.5):
            m.quad(c, (x - 5, y, -h), (x + 5, y, -h), (x + 6, y * .4, 2), (x - 6, y * .4, 2), (0, 0, .3, 1), both=True)
        x += 14
    return m


def goods(seed, n=3, spices=True):
    """Row of open sacks with coloured heaps."""
    m, r = Mesh(), random.Random(seed)
    s = use(m, "sack")
    cols = ["saffron", "red", "green", "sand", "rose", "white"]
    r.shuffle(cols)
    for i in range(n):
        x, y, R, h = (i - (n - 1) / 2) * 27 + r.uniform(-2, 2), r.uniform(-3, 3), r.uniform(11, 13), r.uniform(20, 27)
        with m.at(x, y, 0):
            m.lathe(s, [(R * .9, 0), (R * 1.08, h * .4), (R, h), (R * 1.12, h + 3), (R * .9, h + 2)], 8)
            m.lathe(use(m, "wool_" + cols[i % 6]), [(R * .95, h + 1), (R * .5, h + 9), (0, h + 15)], 8)
    return m


def stall(L=120, D=54, col="band_red+sand", seed=1, step=0):
    """Market stall: a sloping table of bowls under striped cloth. step 1 or -1 adds a crate on that side, the way up onto the roof."""
    m, r = Mesh(), random.Random(seed)
    w, c = use(m, "wood"), use(m, col)
    X = L / 2
    for x in (-X + 2, X - 2):
        for y, h in ((2, 109), (D - 2, 87)):
            bar(m, w, x - 2, y - 2, 0, x + 2, y + 2, h, "nsew")
    m.quad(w, (X, D, 30), (-X, D, 30), (-X, 4, 42), (X, 4, 42), (0, 0, 1, .5))
    m.quad(w, (X, D, 0), (-X, D, 0), (-X, D, 30), (X, D, 30), (0, 0, 1, .4))
    m.quad(w, (-X, 4, 0), (X, 4, 0), (X, 4, 42), (-X, 4, 42), (0, 0, 1, .55), both=True)                 # the seller's side is closed too: nothing hangs in the air from behind
    for x, s in ((X, 1), (-X, -1)):
        q = [(x, 4, 0), (x, 4, 42), (x, D, 30), (x, D, 0)]
        m.quad(w, *(q if s < 0 else q[::-1]), (0, 0, .5, .4), both=True)
    n = 4
    for i in range(n):
        a, b = X + 8 - (L + 16) * i / n, X + 8 - (L + 16) * (i + 1) / n
        for s in (1, -1):
            q = [(a, D + 14, 82), (b, D + 14, 82), (b, -2, 111), (a, -2, 111)]
            m.quad(c, *(q if s > 0 else [q[1], q[0], q[3], q[2]]), (i / n, 0, (i + 1) / n, 1), n=(0, .3, s))
        m.quad(c, (a, D + 14, 72), (b, D + 14, 72), (b, D + 14, 82), (a, D + 14, 82), (i / n, .8, (i + 1) / n, 1), both=True)
    cols = ["saffron", "red", "green", "rose", "white", "indigo"]
    r.shuffle(cols)
    if step:
        x = X + 6 if step > 0 else -X - 50
        m.board(use(m, "crate"), x, 6, 0, x + 44, 50, 42, "nsewt", 42)
    k = max(2, int(L // 34))
    for i in range(k):
        x = -X + L * (i + .5) / k
        for j, y in enumerate((18, 38)):
            z = 42 - 12 * (y - 4) / (D - 4)
            with m.at(x, y, z - .6, roll=-math.degrees(math.atan2(12, D - 4))):                          # the bowls lie flat on the slope
                m.lathe(use(m, "clay"), [(7, 0), (12, 5), (11, 6)], 7)
                m.lathe(use(m, "wool_" + cols[(i * 2 + j) % 6]), [(11, 5), (5, 11), (0, 15)], 7)
    return m


def jar(h=34, r=12, skin="clay", sides=9):
    m = Mesh()
    use(m, skin)
    m.lathe(skin, [(r * .55, 0), (r * .95, h * .3), (r, h * .55), (r * .7, h * .82), (r * .45, h * .9), (r * .6, h)], sides)
    m.lathe(use(m, "iron"), [(r * .56, h - 1), (0, h - 6)], sides)
    return m


def jars(seed=1):
    r = random.Random(seed)
    return A.join(*[shifted(jar(r.uniform(24, 46), r.uniform(9, 14)), x, y) for x, y in ((0, 0), (25, 6), (10, 24), (-20, 14))[:3 + seed % 2]])


def shifted(m, x=0, y=0, z=0, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for v in m.strips.values():
        for q in v:
            q[:] = [((p[0][0] * c - p[0][1] * s + x, p[0][0] * s + p[0][1] * c + y, p[0][2] + z), (p[1][0] * c - p[1][1] * s, p[1][0] * s + p[1][1] * c, p[1][2]), *p[2:]) for p in q]
    return m


def carpet(k=0, L=110, hang=True, fold=0):
    """A real carpet (Sketchfab): on a wall with its top at z = 0, or on the floor."""
    name = ("sk_carpet_a", "sk_carpet_b", "sk_carpet_c", "sk_carpet_d")[k % 4]
    m = Mesh()
    im = A.load(name)[0][4].convert("RGB")
    w = L * im.width / im.height if im.width < im.height else L * .68
    s = m.skin(name, im.resize((128, 256), Image.LANCZOS))
    P, uv = A.load(name)[0][0], A.load(name)[0][2]
    u0, v0, u1, v1 = uv[:, 0].min(), uv[:, 1].min(), uv[:, 0].max(), uv[:, 1].max()
    m.skins[s] = im.crop([round(q) for q in (u0 * im.width, v0 * im.height, u1 * im.width, v1 * im.height)]).resize((128, 256), Image.LANCZOS)
    size = np.sort(np.ptp(P, axis=0))[::-1]
    w = L * size[1] / size[0]
    if hang:
        m.quad(s, (w / 2, 2, -L), (-w / 2, 2, -L), (-w / 2, 1.5, 0), (w / 2, 1.5, 0), n=(0, 1, .2))
        use(m, "wood"), m.tube("wood", [(-w / 2 - 5, 2.5, 0), (w / 2 + 5, 2.5, 0)], 1.8, 5)
    else:
        m.quad(s, (-w / 2, -L / 2, .8), (w / 2, -L / 2, .8), (w / 2, L / 2, .8), (-w / 2, L / 2, .8), n=(0, 0, 1))
    return m


def bales(k=0):
    """Rolled carpets, stacked."""
    m = Mesh()
    r = random.Random(k)
    cols = ["wool_red", "wool_indigo", "wool_saffron", "wool_rose", "wool_green"]
    r.shuffle(cols)
    for i, (y, z) in enumerate(((-20, 10), (0, 10), (20, 10), (-10, 27), (10, 27), (0, 44))):
        c = use(m, cols[i % 5])
        with m.at(0, y, z, yaw=r.uniform(-3, 3)):
            m.tube(c, [(-50, 0, 0), (50, 0, 0)], 10, 8, 2, 40, caps=use(m, "sack"))
    return m


def hides(L=130, n=3, seed=1):
    """Frame with skins hung to dry."""
    m, r = Mesh(), random.Random(seed)
    w = use(m, "wood")
    for x in (-L / 2, L / 2):
        for y in (-14, 14):
            m.tube(w, [(x, y, 0), (x, 0, 78)], 2.2, 4)
    m.tube(w, [(-L / 2 - 8, 0, 78), (L / 2 + 8, 0, 78)], 2.4, 5)
    for i in range(n):
        x, s = -L / 2 + L * (i + .5) / n, L / n * .44
        c = use(m, ("hide", "leather", "wool_red")[(i + seed) % 3])
        for y in (-3, 3):
            pts = [(x - s, y * .5, 78), (x - s * .8, y, 50), (x - s, y * 1.6, 22), (x, y * 2, 14), (x + s * .9, y * 1.6, 24), (x + s * .75, y, 52), (x + s, y * .5, 78)]
            mid = (x, y, 50)
            for a, b in zip(pts, pts[1:]):
                f = lambda p: ((p[0] - x) / (2 * s) + .5, 1 - (p[2] - 14) / 64)  # noqa: E731
                m.tri(c, a, b, mid, (f(a), f(b), f(mid)), n=(0, 1 if y > 0 else -1, 0), both=True)
    return m


def oven(wall="trim_190+132+84"):
    """Neighbourhood bread oven built against a wall: clay hump, brick arch with the fire inside, a chimney, a shelf of loaves and the baker's peel."""
    m = Mesh()
    c, b, k = use(m, wall), use(m, "soot"), use(m, "bricks")
    W, n = 58, 9
    rows = []
    for y, r in ((0, 1.0), (26, .98), (40, .88), (48, .70)):                                    # half dome that comes out of the wall
        rows.append([(-W * r * math.cos(a), y, 96 * r * math.sin(a) ** .8) for a in np.linspace(0, math.pi, n)])
    m.grid(c, rows, np.linspace(0, 1, n), np.linspace(0, 1, 4), closed=False, both=True)
    m.fan(c, [(x, 48, z) for x, _, z in rows[-1]], (0, 1, 0))
    arch = lambda r, z0, h: [(r, z0), *[(r * math.cos(a), z0 + h + r * math.sin(a)) for a in np.linspace(0, math.pi, 7)], (-r, z0)]  # noqa: E731
    out, ins = arch(27, 22, 10), arch(19, 26, 8)
    m.fan(k, [(x, 56, z) for x, z in out[::-1]], (0, 1, 0))
    for (x0, z0), (x1, z1) in zip(out, out[1:]):
        m.quad(k, (x0, 44, z0), (x0, 56, z0), (x1, 56, z1), (x1, 44, z1), (0, 0, .4, .3), both=True)
    m.fan(b, [(x, 56.6, z) for x, z in ins[::-1]], (0, 1, 0))
    m.fan(use(m, "ember"), [(x, 57, z) for x, z in ((-15, 27), (-10, 33), (-3, 35), (4, 33), (10, 34), (15, 27))], (0, 1, 0))
    bar(m, k, -32, 44, 18, 32, 66, 23, "newtb")
    bar(m, c, -13, 0, 60, 13, 22, 190, "newt", 128), bar(m, k, -16, 0, 186, 16, 25, 192, "newtb")
    w = use(m, "wood")
    bar(m, w, 64, 0, 40, 116, 24, 43, "newtb"), bar(m, w, 68, 2, 0, 72, 20, 40, "newt"), bar(m, w, 108, 2, 0, 112, 20, 40, "newt")
    for x in (76, 90, 104):
        with m.at(x, 12, 43):
            m.lathe(use(m, "bread"), [(6.5, 0), (7, 2), (4, 4.6), (0, 5)], 7)
    m.tube(w, [(-72, 14, 0), (-76, 3, 92)], 1.4, 5)                                               # the peel leans on the wall
    m.quad(w, (-66, 4.5, 86), (-86, 4.5, 86), (-86, 2, 112), (-66, 2, 112), both=True)
    return m


def loom():
    """Upright loom with a half-finished carpet."""
    m = Mesh()
    w = use(m, "wood")
    for x in (-52, 48):
        bar(m, w, x, -3, 0, x + 4, 3, 92, "nsewt")
    for z in (12, 84):
        m.tube(w, [(-52, 0, z), (52, 0, z)], 3, 6)
    c = carpet(1, 80)
    for k, v in c.skins.items():
        if k != "wood":
            m.skin(k, v), m.quad(k, (44, 1, 14), (-44, 1, 14), (-44, 1, 46), (44, 1, 46), (0, .6, 1, 1), both=True)
    s = use(m, "wool_white")
    m.quad(s, (44, 0, 46), (-44, 0, 46), (-44, 0, 84), (44, 0, 84), both=True)
    bar(m, w, -40, 16, 14, 40, 28, 18, "nsewt"), bar(m, w, -38, 18, 0, -34, 26, 14, "nsew"), bar(m, w, 34, 18, 0, 38, 26, 14, "nsew")
    return m


def tray():
    """Low table with tea and a tajine."""
    m = Mesh()
    w = use(m, "wood")
    m.lathe(w, [(17, 0), (15, 13), (22, 14), (22, 17), (0, 17)], 10)
    t = A.thing("sk_tajine_b", 298, 17)
    P = np.array([c[0] for v in t.strips.values() for s in v for c in s])
    return A.join(m, shifted(t, -P[:, 0].mean() - 4, -P[:, 1].mean() + 2, 17 - P[:, 2].min()))


def cat():
    m = A.thing("sk_cat", 500, 40)
    P = np.array([c[0] for v in m.strips.values() for s in v for c in s])
    return shifted(m, 0, 0, -P[:, 2].min())


def banquette(L=120, D=34, a="red", b="saffron"):
    """Low sofa along a wall, with cushions."""
    m = Mesh()
    bar(m, use(m, "wood"), -L / 2, 0, 0, L / 2, D, 9, "newt")
    m.pillow(use(m, f"band_{a}+{b}"), -L / 2, 0, 9, L / 2, D, 19, 3, 2)
    n = max(2, int(L // 36))
    for i in range(n):
        x = -L / 2 + L * (i + .5) / n
        with m.at(x, 7, 27, pitch=0, roll=-14):
            m.pillow(use(m, "wool_" + (a, b)[i % 2]), -15, -4, -8, 15, 4, 10, 3, 2)
    return m


def pigeons(seed=2, n=7):
    """Birds that sit and pick at the roof."""
    m, r = Mesh(), random.Random(seed)
    m.frames, m.fps = 40, 10
    g, d = m.skin("dove", F_.dyed("rough_linen", (132, 136, 148), 32, 32)), m.skin("doved", F_.dyed("rough_linen", (74, 80, 96), 32, 32))
    for i in range(n):
        x, y, a, ph = r.uniform(-70, 70), r.uniform(-70, 70), r.uniform(0, 360), r.random()
        with m.at(x, y, 0, yaw=a):
            m.bone = 0
            m.ball(g, 0, 0, 5, 5.5, 3, 3, 6, 4)
            m.quad(d, (-3, -2, 6), (-3, 2, 6), (-11, 1.6, 4), (-11, -1.6, 4), both=True)
            m.bone = m.joint(f"neck{i}", 0, (4, 0, 6), lambda t, ph=ph: (0, 0, 0, 0, math.radians(55) * max(0, math.sin(math.tau * (2 * t + ph))) ** 3, 0))
            m.tube(d, [(3.5, 0, 6), (5.5, 0, 9.5)], (2, 1.3), 5), m.ball(d, 6, 0, 10.4, 1.9, sides=5, rings=3)
    m.bone = 0
    return m


def takeoff(seed=2, n=7, spread=1.0):
    """The birds of pigeons() with the same seed in the air, wings beating, heading for +x. Something else has to move them."""
    m, r = Mesh(), random.Random(seed)
    m.frames, m.fps = 24, 30
    g, d = m.skin("dove", F_.dyed("rough_linen", (132, 136, 148), 32, 32)), m.skin("doved", F_.dyed("rough_linen", (74, 80, 96), 32, 32))
    for i in range(n):
        x, y, _, ph = r.uniform(-70, 70), r.uniform(-70, 70), r.uniform(0, 360), r.random()
        with m.at(x * spread, y * spread, 14 * math.sin(i * 2.4), yaw=24 * math.sin(i * 1.9), pitch=-14):
            m.bone = 0
            m.ball(g, 0, 0, 0, 7.5, 2.8, 2.6, 7, 4), m.ball(d, 7.6, 0, 1.6, 2, sides=5, rings=3)
            m.quad(d, (-6, -1.6, .4), (-6, 1.6, .4), (-14, 4, .4), (-14, -4, .4), both=True)
            for s in (-1, 1):
                m.bone = m.joint(f"w{i}{s}", 0, (0, 1.6 * s, 1.4), lambda t, s=s, ph=ph: (0, 0, 0, s * math.radians(12 + 52 * math.sin(math.tau * (6 * t + ph))), 0, 0))
                m.quad(g, (4, 1.6 * s, 1.4), (-4, 1.6 * s, 1.4), (-5, 9 * s, 1.6), (4.5, 9 * s, 1.6), both=True)
                m.tri(d, (4.5, 9 * s, 1.6), (-5, 9 * s, 1.6), (-5, 17 * s, 1.4), both=True)
    m.bone = 0
    return m


def cart():
    """Porter's handcart, standing on its two wheels and a prop."""
    m = Mesh()
    w, o, i = use(m, "wood"), use(m, "old"), use(m, "iron")
    for y in (-26, 26):
        ring = [(18 * math.cos(a), y, 19 + 18 * math.sin(a)) for a in np.linspace(0, math.tau, 13)]
        m.tube(w, ring, 1.7, 5, 1, 40)
        for a in np.arange(4) * math.pi / 4:
            c, q = 17 * math.cos(a), 17 * math.sin(a)
            m.tube(o, [(-c, y, 19 - q), (c, y, 19 + q)], .9, 4)
        m.tube(i, [(0, y - 3, 19), (0, y + 3, 19)], 3, 6, caps=i)
        bar(m, w, -46, y * .72 - 2, 24, 82, y * .72 + 2, 28, "nsewtb")
        bar(m, w, -46, y * .8 - 1, 30, 40, y * .8 + 1, 42, "nsewt")
    m.tube(i, [(0, -26, 19), (0, 26, 19)], 1.4, 5)
    m.board(o, -46, -21, 28, 40, 21, 30, "nsewtb", 64)
    bar(m, w, 78, -21, 24, 81, 21, 27, "nsewtb"), bar(m, w, 52, -2, 0, 55, 2, 25, "nsew"), bar(m, w, 52, -19, 23, 55, 19, 25, "nsewtb")
    for x, y, c in ((-28, -7, "wool_indigo"), (-28, 8, "wool_saffron"), (8, 0, "sack")):
        with m.at(x, y, 30, yaw=x):
            m.pillow(use(m, c), -13, -8, 0, 15, 8, 15, 6, 2)
    return m


def wellhead():
    """Two posts, a roller, the rope and a bucket over a well; the middle of the well is the origin, on the ground."""
    m = Mesh()
    w, i, s = use(m, "wood"), use(m, "iron"), use(m, "sack")
    for y in (-70, 70):
        bar(m, w, -5, y - 5, 0, 5, y + 5, 128, "nsewt")
    bar(m, w, -6, -82, 128, 6, 82, 136, "nsewtb")
    m.tube(w, [(0, -66, 104), (0, 66, 104)], 5, 8, 1, 40), m.tube(s, [(0, -14, 104), (0, 12, 104)], 6.4, 8, 3, 10)
    m.tube(i, [(0, 74, 104), (0, 84, 104), (12, 84, 104), (12, 94, 104)], 1.4, 5)
    m.tube(s, [(-6, 0, 104), (-6, 0, 46)], .9, 4)
    q = A.fit("wooden_bucket_01", 260, 20, 20, 24, size=64, at=(-16, -10, 24))
    return A.join(m, q)


def spout():
    """Marble bowl on a stem, in the middle of a fountain."""
    m = Mesh()
    s = m.skin("marble", F_.surface("marble_01", 64, 64, 1.0) if False else pic("trim_204+194+174"))
    m.lathe(s, [(9, 0), (5, 6), (4, 22), (7, 28), (17, 33), (18, 36), (15, 35), (0, 32)], 10)
    return m


def slippers(n=3, odd=False, seed=1):
    """Pairs of leather slippers in a row; with odd, one of them is alone."""
    r, out = random.Random(seed), []
    cols = ((214, 172, 62), (150, 62, 44), (206, 190, 156), (214, 172, 62))
    for i in range(n):
        for s in (0, 1):
            if odd and i == n - 1 and s:
                continue
            q = A.thing("sk_slipper", 60, 13, tag="babouche")
            k = list(q.skins)[0]
            g = np.array(q.skins[k].convert("L").resize((64, 64))).astype(float)[..., None]
            c = cols[i % 4]
            q.skins = {f"bab{i % 4}": Image.fromarray((np.array(c) * (.62 + .5 * g / max(g.mean(), 1) * .7)).clip(0, 255).astype(np.uint8))}
            q.strips = {f"bab{i % 4}": q.strips[k]}
            out.append(shifted(q, i * 19 + s * 7.5, r.uniform(-1.5, 1.5), 0, r.uniform(-9, 9)))
    return A.join(*out)


FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def plate(arabic, latin, letter="", arrow=0):
    """Street plate in blue enamel. arrow: 1 points to the reader's right, -1 left, 2 straight on, 0 none."""
    from PIL import ImageFont
    W, H = 512, 176
    im = Image.new("RGB", (W, H), (28, 60, 108))
    d = ImageDraw.Draw(im)
    pale = (222, 216, 198)
    d.rounded_rectangle((9, 9, W - 10, H - 10), 16, outline=pale, width=5)
    x0, x1 = 28, W - 28
    if arrow:
        c = x1 - 34 if arrow in (1, 2) else x0 + 34
        p = [(-34, -9), (4, -9), (4, -28), (36, 0), (4, 28), (4, 9), (-34, 9)]
        p = [(-a, b) for a, b in p] if arrow == -1 else [(b, -a) for a, b in p] if arrow == 2 else p
        d.polygon([(c + a, H / 2 + b) for a, b in p], fill=pale)
        x0, x1 = (x0, x1 - 82) if arrow in (1, 2) else (x0 + 82, x1)
    if letter:
        c = x0 + 34 if arrow != -1 else x1 - 34
        d.ellipse((c - 34, H / 2 - 34, c + 34, H / 2 + 34), fill=(164, 44, 34), outline=pale, width=4)
        d.text((c, H / 2), letter, font=ImageFont.truetype(FONT, 46), fill=pale, anchor="mm")
        x0, x1 = (x0 + 80, x1) if arrow != -1 else (x0, x1 - 80)
    for t, y, size, kw in ((arabic, 58, 56, dict(direction="rtl", language="ar")), (latin, 124, 44, {})):
        while size > 14 and d.textlength(t, font=ImageFont.truetype(FONT, size), **kw) > x1 - x0:
            size -= 2
        d.text(((x0 + x1) / 2, y), t, font=ImageFont.truetype(FONT, size), fill=pale, anchor="mm", **kw)
    r = random.Random(latin + letter)
    for x, y in ((18, 18), (W - 18, 18), (18, H - 18), (W - 18, H - 18)):                        # rust around the screws and on chipped edges
        k = r.randint(7, 15)
        d.ellipse((x - k, y - k, x + k, y + k), fill=(104, 58, 34)), d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(60, 50, 44))
    for _ in range(4):
        x, k = r.randint(20, W - 20), r.randint(8, 18)
        y = r.choice((2, H - 3))
        d.ellipse((x - k, y - k * .6, x + k, y + k * .6), fill=(96, 56, 36))
    return grain(im.resize((256, 88), Image.LANCZOS), "rusty_painted_metal", .28)


def signs(rows, wide=74):
    """Plates one under the other; the middle is the origin. rows: arguments for plate()."""
    m = Mesh()
    h = wide * 88 / 256
    e = use(m, "iron")
    for i, a in enumerate(rows):
        z = (len(rows) / 2 - i - 1) * (h + 3)
        face(m, m.skin(f"plate{i}", plate(*a)), -wide / 2, z, wide / 2, z + h, 2.5)
        bar(m, e, -wide / 2, 0, z, wide / 2, 2.4, z + h, "ewtb")
    return m


def slate(lines, w=30, h=38):
    """Shopkeeper's blackboard in chalk."""
    from PIL import ImageFont
    im = Image.new("RGB", (240, 304), (44, 46, 44))
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        ar = any(ord(c) > 1500 for c in t)
        size, kw = 60, dict(direction="rtl", language="ar") if ar else {}
        while d.textlength(t, font=ImageFont.truetype(FONT, size), **kw) > 204:
            size -= 2
        d.text((120, 304 * (i + 1) / (len(lines) + 1)), t, font=ImageFont.truetype(FONT, size), fill=(204, 200, 188), anchor="mm", **kw)
    m = Mesh()
    s, q = m.skin("slate", grain(im.resize((120, 152), Image.LANCZOS), "clay_plaster", .8)), use(m, "wood")
    face(m, s, -w / 2, 0, w / 2, h, 1.5)
    for x0, z0, x1, z1 in ((-w / 2 - 2, -2, -w / 2, h + 2), (w / 2, -2, w / 2 + 2, h + 2), (-w / 2, h, w / 2, h + 2), (-w / 2, -2, w / 2, 0)):
        bar(m, q, x0, 0, z0, x1, 3, z1)
    return m


def crenel(L, h=26):
    """Battlements on a fort wall; they stand on z = 0 and end at z = h."""
    m = Mesh()
    s = m.skin("rampart", F_.surface("medieval_wall_01", 128, 128, 1.05, part=(0, 0, .5, .5)))
    n = max(1, round(L / 56))
    for i in range(n):
        x = -L / 2 + L * (i + .5) / n
        bar(m, s, x - 15, 0, 0, x + 15, 12, h, "newt", 96)
    return m


def recorded(clip, start=0, sec=None, gain=1.0):
    """A real recording from assets/sound, as samples for w.sounds."""
    import wave
    f = wave.open(str(A.STORE / "sound" / f"{clip}.wav"))
    x = np.frombuffer(f.readframes(-1), "<i2").astype(float) / 32768
    x = (x[::2][:len(x) // 2] + x[1::2][:len(x) // 2]) / 2                                     # 44.1 to 22.05 kHz
    x = x[int(start * 22050):][:int(sec * 22050) if sec else None]
    k = min(1200, len(x) // 4)
    x = x.copy()
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    return x * gain


def loop(x, blend=.6):
    """Tie the end of a sound to its beginning."""
    k = int(blend * 22050)
    y = x[k // 8:-k // 8].copy()
    t = np.linspace(0, 1, k)
    y[:k] = y[:k] * np.sqrt(t) + y[-k:] * np.sqrt(1 - t)
    return y[:-k]


def clean(x, low=700, cut=1.0):
    """Take the hiss, hum and wind out of a field recording: whatever is there all the time goes, calls stay."""
    from scipy.signal import istft, stft
    f, _, Z = stft(x, 22050, nperseg=1024, noverlap=768)
    a = np.abs(Z)
    floor = np.percentile(a, 40, axis=1, keepdims=True) * 2.2 * cut
    g = np.clip((a - floor) / np.maximum(a, 1e-9), 0, 1) ** 1.3
    g = np.apply_along_axis(lambda r: np.convolve(r, np.ones(5) / 5, "same"), 1, g)
    g[f < low] *= 0
    return istft(Z * g, 22050, nperseg=1024, noverlap=768)[1]


def bed(clips, sec, seed=1, low=700, gap=(1.0, 3.0), level=.35):
    """Long quiet loop: cleaned recordings one after another with silence between, each time at another loudness. Ends in silence, so it closes by itself."""
    r, out, t, i = random.Random(seed), np.zeros(int(sec * 22050)), .5, 0
    parts = [clean(recorded(c), low) for c in clips]
    parts = [p / max(np.percentile(np.abs(p), 99.7), 1e-6) for p in parts]
    while True:
        p = parts[i % len(parts)]
        n, at = len(p), int(t * 22050)
        if at + n > len(out):
            return np.tanh(out * level)
        k = min(6000, n // 3)
        w = np.ones(n)
        w[:k], w[-k:] = np.linspace(0, 1, k), np.linspace(1, 0, k)
        out[at:at + n] += p * w * r.uniform(.45, 1)
        t, i = t + n / 22050 + r.uniform(*gap), i + 1


def flap():
    """Pigeons taking off: soft wing claps, nine a second for every bird, thinning out."""
    from scipy.signal import butter, sosfilt
    r = np.random.default_rng(4)
    n = int(2.4 * 22050)
    out, band = np.zeros(n + 3000), butter(2, (180, 1500), "band", fs=22050, output="sos")
    for b in range(5):
        t, k = r.uniform(0, .22), 0
        while t < 2.2:
            q = int(.055 * 22050)
            e = np.minimum(np.linspace(0, 8, q), 1) * np.exp(-np.linspace(0, 5, q))
            i = int(t * 22050)
            out[i:i + q] += sosfilt(band, r.normal(size=q)) * e * math.exp(-1.5 * t) * r.uniform(.6, 1)
            t, k = t + r.normal(.108, .008), k + 1
    out = out[:n] * np.clip(np.linspace(6, 0, n), 0, 1)
    return out / np.abs(out).max() * .5


def smoke(h=230):
    """Thin smoke that leans and curls; stands on the chimney."""
    m = Mesh()
    r = np.random.default_rng(3)
    x, y = np.meshgrid(np.linspace(-1, 1, 64), np.linspace(0, 1, 128))                           # y = 0 is the top
    lane = .22 * np.sin(y * 9) + .10 * np.sin(y * 21 + 1)
    v = np.exp(-((x - lane) / (.16 + .42 * (1 - y))) ** 2) * np.clip(y * 1.5, 0, 1) * np.clip((1 - y) * 10, 0, 1)
    n = np.array(Image.fromarray((r.uniform(0, 255, (9, 5))).astype(np.uint8)).resize((64, 128), Image.BICUBIC)).astype(float) / 255
    a = (v * (.45 + .8 * n) * 44 * np.clip((1 - abs(x)) * 5, 0, 1))[..., None] * (1, .97, .92)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    im.info["glow"] = True
    s = m.skin("smoke", im)
    m.frames, m.fps = 60, 8
    b = 0
    for i in range(4):
        b = m.joint(f"puff{i}", b, (0, 0, h * i / 4), lambda t, i=i: (0, 0, 0, .10 * math.sin(math.tau * t + i), .13 * math.sin(math.tau * t + i * 1.3 + 1), 0))
        z0, z1, w0, w1 = h * i / 4, h * (i + 1) / 4, 12 + 11 * i, 12 + 11 * (i + 1)
        m.bone = b
        for c, q in ((1, 0), (0, 1)):
            m.quad(s, (-w0 * c, -w0 * q, z0), (w0 * c, w0 * q, z0), (w1 * c, w1 * q, z1), (-w1 * c, -w1 * q, z1), (0, 1 - (i + 1) / 4, 1, 1 - i / 4), n=(0, 0, 1), both=True)
    m.bone = 0
    return m


def pulley():
    """Post with a wheel and a hook, for the rope from the pigeon roof."""
    m = Mesh()
    w, i = use(m, "wood"), use(m, "iron")
    bar(m, w, -4, -4, 0, 4, 4, 96, "nsewt"), bar(m, w, -3, 0, 86, 3, 40, 92, "newtb")
    m.tube(i, [(-1.5, 34, 80), (1.5, 34, 80)], 6, 9, caps=i)
    m.tube(use(m, "sack"), [(0, 34, 74), (0, 34, 58)], .8, 4)
    return m


def line(L, drop):
    """Rope that runs down over `drop` along +y."""
    m = Mesh()
    m.tube(use(m, "sack"), [(0, 0, 0), (0, L / 2, -drop / 2 - 5), (0, L, -drop)], 1.1, 4)
    return m
