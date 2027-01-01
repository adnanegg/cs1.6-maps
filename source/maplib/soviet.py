"""soviet.py: pieces of an abandoned Soviet town of the 1970s: panel facades, balconies, doors, ferris wheel, bumper cars, rink, street plates.

Wall pieces stand with their back to y = 0 and the front towards +y, like those in medina.py. Pictures are photographs (Poly Haven) with joints and frames drawn in."""
import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import assets as A
import photo as F_
import shapes as SH
from medina import bar, face, grain
from mdl import Mesh

PAINT = {"yellow": (186, 146, 44), "blue": (66, 104, 132), "green": (78, 112, 88), "red": (140, 52, 42), "white": (178, 176, 164), "teal": (88, 134, 132)}


@lru_cache(None)
def pic(name):
    if name == "white":
        return F_.dyed("rusty_painted_metal", PAINT[name], 128, 128, keep=.2, contrast=.55)
    if name in PAINT:
        return F_.dyed("rusty_painted_metal", PAINT[name], 128, 128, keep=.35, contrast=1.3)
    if name == "steel":
        return F_.surface("rusty_metal_02", 64, 64, .8, (.95, 1, 1.08), .35)
    if name == "slab":
        return F_.surface("concrete_wall_006", 128, 128, 1.15)
    if name == "frame":                                                                         # white oil paint after forty winters, as light as the painted windows
        return F_.dyed("rough_wood", (132, 130, 120), 64, 64, keep=.1, contrast=.6)
    if name == "rubber":
        return F_.dyed("rubber_tiles", (40, 40, 42), 32, 32)
    if name == "bark":
        return birch()
    if name == "wood":
        return F_.surface("weathered_brown_planks", 128, 128, 1.05, part=(0, 0, .5, .5))
    if name == "slats":
        return F_.dyed("weathered_brown_planks", (128, 56, 44), 128, 128, part=(0, 0, .5, .5), keep=.2, contrast=.9)
    if name == "boards":
        return F_.surface("old_planks_02", 128, 128, 1.05)
    raise KeyError(name)


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return names[0]


def birch():
    im = Image.new("RGB", (64, 256), (196, 192, 180))
    d, r = ImageDraw.Draw(im), random.Random(3)
    for _ in range(46):
        x, y, l = r.randint(-8, 64), r.randint(0, 256), r.randint(5, 26)
        d.line((x, y, x + l, y + r.randint(-2, 2)), fill=(58, 52, 46), width=r.choice((1, 2, 2, 4)))
    return grain(im.filter(ImageFilter.GaussianBlur(.7)), "bark_brown_01", .35)


# ------------------------------------------------------------ facades: 256 x 256 units, two bays wide and two floors high
def pane(d, r, x0, y0, x1, y1, kind):
    """One window: deep reveal, painted frame, old glass."""
    d.rectangle((x0 - 5, y0 - 5, x1 + 5, y1 + 5), fill=(92, 90, 84)), d.rectangle((x0 - 5, y0 - 5, x1 + 5, y0 - 1), fill=(52, 50, 48)), d.rectangle((x0 - 5, y0 - 5, x0 - 2, y1 + 5), fill=(60, 58, 54))
    for i in range(y1 - y0):                                                                  # sky in the glass, dark room below
        t = i / (y1 - y0)
        d.line((x0, y0 + i, x1, y0 + i), fill=tuple(int(a + (b - a) * t) for a, b in zip((74, 86, 94), (24, 27, 30))))
    m = x0 + int((x1 - x0) * .64)
    if kind == "curtain":
        d.polygon([(x0, y0), (x0 + 15, y0), (x0 + 9, y1), (x0, y1)], fill=(150, 138, 112)), d.polygon([(m, y0), (m - 9, y0), (m - 5, y1), (m, y1)], fill=(128, 118, 96))
    if kind == "broken":
        d.polygon([(x0 + 4, y0 + 8), (m - 6, y0 + 4), (m - 3, y1 - 14), (x0 + 16, y1 - 5), (x0 + 9, y0 + 34)], fill=(10, 11, 12))
    if kind == "boards":
        for i in range(4):
            y = y0 + 3 + i * (y1 - y0) // 4
            c = r.randint(96, 128)
            d.polygon([(x0 - 6, y + r.randint(-2, 2)), (x1 + 6, y + r.randint(-2, 2)), (x1 + 6, y + 11), (x0 - 6, y + 12)], fill=(c, int(c * .82), int(c * .6)), outline=(50, 42, 34))
        return
    f = (176, 172, 158)
    d.rectangle((x0, y0, x1, y1), outline=f, width=3), d.rectangle((m - 2, y0, m + 1, y1), fill=f), d.line((m, y0 + 18, x1, y0 + 18), fill=f, width=3)
    d.rectangle((x0 - 7, y1 + 4, x1 + 7, y1 + 8), fill=(148, 144, 134)), d.line((x0 - 7, y1 + 9, x1 + 7, y1 + 9), fill=(48, 46, 44), width=2)


def panel(base="concrete_wall_006", colour=(1, 1, 1), light=1.0, kinds=("glass", "curtain", "broken", "glass"), seed=1, tile=None, joint=(70, 68, 64), glass=True):
    """Concrete panels with windows. The window of every bay lies 32 to 96 units along and 44 to 108 above the floor, so real openings fit exactly."""
    im = F_.surface(base, 256, 256, light, colour) if isinstance(base, str) else F_.dyed(base[0], base[1], 256, 256, keep=.06, contrast=.75)
    d, r = ImageDraw.Draw(im, "RGBA"), random.Random(seed)
    if tile:                                                                                   # band of small tiles under the windows
        t = F_.dyed("square_tiled_wall", tile, 256, 128, contrast=1.2)
        for y in (94, 222):
            im.paste(t.crop((0, 0, 256, 32)), (0, y))
    for x in (0, 128):
        d.line((x, 0, x, 256), fill=(*joint, 255), width=3), d.line((x + 2, 0, x + 2, 256), fill=(255, 255, 255, 40))
    for y in (0, 128):
        d.line((0, y, 256, y), fill=(*joint, 255), width=3), d.line((0, y + 2, 256, y + 2), fill=(255, 255, 255, 40))
    if glass:
        for i, k in enumerate(kinds):
            if k is None:
                continue
            x, y = 32 + i % 2 * 128, 20 + i // 2 * 128
            pane(d, r, x, y, x + 64, y + 64, k)
            for _ in range(5):                                                                 # water has run off the sill for decades
                a = r.randint(x - 6, x + 70)
                d.line((a, y + 74, a + r.randint(-1, 1), y + 74 + r.randint(12, 38)), fill=(38, 34, 28, r.randint(40, 90)), width=r.randint(1, 4))
    for _ in range(16):
        a, b = r.randint(0, 255), r.choice((2, 130))
        d.line((a, b, a + r.randint(-2, 2), b + r.randint(8, 50)), fill=(44, 38, 30, r.randint(24, 60)), width=r.randint(1, 5))
    return im.convert("RGB")


def halfpaint(rgb, line=(120, 44, 36), size=128):
    """Oil paint on the lower half of stairwell and school walls, coming off."""
    im = F_.dyed("peeling_painted_wall", rgb, size, size, keep=.45, contrast=1.2)
    ImageDraw.Draw(im).rectangle((0, 0, size, 3), fill=line)
    return im


# ------------------------------------------------------------ things on walls
def balcony(col="blue", w=116, deep=40, glazed=False, far=False):
    """Slab, sheet railing, and what people left behind. The floor of the balcony is z = 0."""
    m = Mesh()
    s, p, i = use(m, "slab"), use(m, col), use(m, "steel")
    bar(m, s, -w / 2, 0, -8, w / 2, deep, 0, "newtb")
    m.quad(p, (w / 2 - 3, deep - 2, 4), (-w / 2 + 3, deep - 2, 4), (-w / 2 + 3, deep - 2, 38), (w / 2 - 3, deep - 2, 38), (0, 0, 2, .6), both=True)
    if far:
        for x in (-w / 2 + 2, w / 2 - 2):
            m.quad(p, (x, deep - 2, 4), (x, 0, 4), (x, 0, 38), (x, deep - 2, 38), (0, 0, .7, .6), n=(math.copysign(1, x), 0, 0), both=abs(x) < 0)
        m.quad(i, (w / 2 - 2, deep - 2, 39), (-w / 2 + 2, deep - 2, 39), (-w / 2 + 2, deep - 2, 43), (w / 2 - 2, deep - 2, 43), (0, 0, 2, .1))
    for x in (-w / 2 + 2, w / 2 - 2) if not far else ():
        m.quad(p, (x, deep - 2, 4), (x, 0, 4), (x, 0, 38), (x, deep - 2, 38), (0, 0, .7, .6), both=True)
        m.tube(i, [(x, 0, 42), (x, deep - 2, 42)], 1.5, 4)
    if not far:
        m.tube(i, [(-w / 2 + 2, deep - 2, 42), (w / 2 - 2, deep - 2, 42)], 1.6, 4)
    if glazed:
        g = m.skin("bglass", glazing())
        for a, b, q in (((w / 2 - 3, deep - 2), (-w / 2 + 3, deep - 2), 2), ((-w / 2 + 2, deep - 2), (-w / 2 + 2, 0), .7), ((w / 2 - 2, 0), (w / 2 - 2, deep - 2), .7)):
            m.quad(g, (*a, 42), (*b, 42), (*b, 118), (*a, 118), (0, 0, q, 1), both=True)
    return m


@lru_cache(None)
def glazing():
    im = Image.new("RGB", (64, 96))
    d = ImageDraw.Draw(im)
    for y in range(96):
        d.line((0, y, 64, y), fill=(60 - y // 4, 72 - y // 3, 78 - y // 3))
    d.rectangle((0, 0, 63, 95), outline=(150, 140, 118), width=4), d.line((0, 26, 64, 26), fill=(150, 140, 118), width=4)
    return grain(im, "rusty_painted_metal", .5)


# ------------------------------------------------------------ finished walls: windows, portals round the doorways
@lru_cache(None)
def cast(tone):
    return F_.dyed("concrete_wall_006", tone, 128, 128, keep=.2, contrast=.8)


@lru_cache(None)
def mosaic(rgb):
    """Small glazed tiles, every one a shade different, a few of them gone."""
    im, r = Image.new("RGB", (96, 96), (104, 102, 96)), random.Random(rgb[0])
    d = ImageDraw.Draw(im)
    for i in range(12):
        for j in range(12):
            g = r.uniform(.8, 1.14)
            if r.random() > .03:
                d.rectangle((i * 8, j * 8, i * 8 + 6, j * 8 + 6), fill=tuple(int(min(255, v * g)) for v in rgb))
                d.line((i * 8, j * 8, i * 8 + 6, j * 8), fill=tuple(int(min(255, v * g * 1.14)) for v in rgb))
    return grain(im, "concrete_wall_006", .35)


def casing(tone, kind="glass", w=64, h=64, open_=False, outdoors=True):
    """Precast surround of a window of the series, 64 x 64, and the wooden frame in front of the painted glass. 0 is the sill. open_: a real opening, the frame has gone."""
    import finish
    m = Mesh()
    s = m.skin("cast%d" % tone[0], cast(tone))
    for q in (-1, 1):
        x0, x1 = sorted((q * w / 2, q * (w / 2 + 6)))
        finish.block(m, s, finish.rect(x0, 0, x1, h), 4, 1.3, seed=q)
    finish.block(m, s, finish.rect(-w / 2 - 6, h, w / 2 + 6, h + 7), 5, 1.4)
    finish.block(m, s, finish.rect(-w / 2 - 9, -7, w / 2 + 9, 0), 9, 1.5)
    if open_:
        finish.reveal(m, s, [(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)], -8, 4)
        m.quad(s, (w / 2, 8, .5), (-w / 2, 8, .5), (-w / 2, -8, .5), (w / 2, -8, .5), (0, 0, 1, .35), n=(0, 0, 1))
    elif kind == "boards":
        r, k = random.Random(tone[0]), use(m, "boards")
        for i in range(4):
            z = h - 9 - i * h / 4
            with m.at(0, 0, z, roll=0, pitch=r.uniform(-2.5, 2.5)):
                m.board(k, -w / 2 - 5, .5, -6, w / 2 + 5, 6 + i % 2, 6, "newtb", 64)
    else:
        f = use(m, "frame")
        for x in (w / 2 - 3.2, -9.8, -w / 2):
            bar(m, f, x, 0, 0, x + 3.2, 2.2, h, "new", 64)
        for z in (0, h - 3.2):
            bar(m, f, -w / 2, 0, z, w / 2, 2.6, z + 3.2, "ntb", 64)
        bar(m, f, -w / 2, 0, h - 20, -9, 2.4, h - 17, "ntb", 64)
    if not outdoors:
        m.sun = .34
    return m


@lru_cache(None)
def panepic(kind):
    im = Image.new("RGB", (80, 80), (92, 90, 84))
    pane(ImageDraw.Draw(im, "RGBA"), random.Random(len(kind)), 8, 6, 72, 70, kind)
    return im


def window(tone, kind="glass", near=True):
    """Window of the series, 64 x 64, 0 is the sill. near: with surround, sill and frame that stand out; otherwise the picture of it alone, two triangles."""
    m = casing(tone, kind) if near else Mesh()
    face(m, m.skin("pane_" + kind, panepic(kind)), -40, -10, 40, 70, 1)
    return m


def portal(tile, w, h, level=1, slab=30, deep=10):
    """Doorway of a public building: piers and lintel faced with small tiles, over them a thin concrete slab that is lifted at the front, as they liked it in the seventies. tile None: plain cast piers, for a block of flats."""
    import finish
    m = Mesh()
    c = m.skin("cast190", cast((190, 184, 170)))
    t = c if tile is None else m.skin("mosaic%d" % tile[0], mosaic(tile))
    a, W = w / 2 - 2, 12 if tile is None else 17
    for q in (-1, 1):
        x0, x1 = sorted((q * a, q * (a + W)))
        finish.block(m, t, finish.rect(x0, 0, x1, h - 2), 5 if tile is None else 7, 1.4, 64, 0)
    finish.block(m, t, finish.rect(-a - W, h - 2, a + W, h + 12), 6 if tile is None else 8, 1.4, 64)
    finish.reveal(m, t, [(a, 0), (a, h - 2), (-a, h - 2), (-a, 0)], -deep, 5)
    if level:
        finish.threshold(m, c, w, deep)
    if slab:
        X, z = a + W + 10, h + 12
        P = [(0, z), (slab, z + 5), (slab, z + 11), (0, z + 10)]                  # seen from the side: (out, up)
        m.quad(c, (X, P[1][0], P[1][1]), (X, 0, z), (-X, 0, z), (-X, P[1][0], P[1][1]), (0, 0, slab / 64, X / 32), n=(0, 0, -1))
        m.quad(c, (X, P[1][0], P[1][1]), (-X, P[1][0], P[1][1]), (-X, P[2][0], P[2][1]), (X, P[2][0], P[2][1]), (0, 0, X / 32, .1), n=(0, 1, 0))
        m.quad(c, (X, P[2][0], P[2][1]), (-X, P[2][0], P[2][1]), (-X, 0, P[3][1]), (X, 0, P[3][1]), (0, 0, X / 32, slab / 64), n=(0, 0, 1))
        for q in (-1, 1):
            m.quad(c, *[(q * X, y, u) for y, u in P], (0, 0, slab / 64, .16), n=(q, 0, 0), both=True)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (min(30, h / 2), h - 34)]
    return m


def canopy(w=150, deep=86, posts=True):
    """Concrete roof over the entrance of a block, z = 0 is the ground."""
    m = Mesh()
    s, i = use(m, "slab"), use(m, "steel")
    import finish
    finish.block(m, s, finish.rect(-w / 2, 122, w / 2, 132), deep, 1.6)
    m.quad(s, (w / 2, deep, 121.6), (w / 2, 0, 121.6), (-w / 2, 0, 121.6), (-w / 2, deep, 121.6), (0, 0, deep / 64, w / 64), n=(0, 0, -1))
    if posts:
        for x in (-w / 2 + 8, w / 2 - 8):
            m.tube(i, [(x, deep - 8, 0), (x, deep - 8, 122)], 3, 6)
    return m


def parapet(L, h=20, deep=8, tex="slab"):
    """Edge of a flat roof. Its top is at z = 0."""
    m = Mesh()
    bar(m, use(m, tex), -L / 2, 0, -h, L / 2, deep, 0, "newtb")
    bar(m, use(m, "steel"), -L / 2, 0, -2, L / 2, deep + 3, 2, "newtb")
    return m


def doors(col="teal", w=72, h=112, ajar=0):
    """Two leaves in oil paint with small panes."""
    im = F_.dyed("rough_pine_door", PAINT[col], 128, 192, part=(0, 0, .5, 1), keep=.2, contrast=1.3)
    d = ImageDraw.Draw(im)
    for x in (0, 64):
        d.rectangle((x + 1, 1, x + 62, 190), outline=(48, 48, 44), width=2)
        d.rectangle((x + 12, 16, x + 51, 92), fill=(30, 36, 40), outline=(150, 146, 132), width=3), d.line((x + 12, 54, x + 51, 54), fill=(150, 146, 132), width=3)
        d.rectangle((x + 12, 116, x + 51, 174), outline=(44, 44, 40), width=3)
    d.ellipse((56, 100, 62, 108), fill=(150, 130, 80)), d.ellipse((66, 100, 72, 108), fill=(150, 130, 80))
    m = Mesh()
    k, s = m.skin("door" + col, im), use(m, "wood")
    face(m, k, -w / 2, 0, w / 2, h, 2)
    import finish
    s = m.skin("cast190", cast((190, 184, 170)))
    for q in (-1, 1):
        x0, x1 = sorted((q * w / 2, q * (w / 2 + 11)))
        finish.block(m, s, finish.rect(x0, 0, x1, h), 6, 1.6, seed=q)
    finish.block(m, s, finish.rect(-w / 2 - 11, h, w / 2 + 11, h + 9), 7, 1.6)
    bar(m, use(m, "steel"), -w / 2 + 8, 2, 46, w / 2 - 8, 4.5, 50, "ntb")                             # locked with a bar on the day they left
    m.quad(s, (w / 2 + 9, 16, 5), (-w / 2 - 9, 16, 5), (-w / 2 - 9, 0, 5), (w / 2 + 9, 0, 5), (0, 0, 1.4, .25), n=(0, 0, 1))
    m.quad(s, (w / 2 + 9, 16.6, 0), (-w / 2 - 9, 16.6, 0), (-w / 2 - 9, 16, 5), (w / 2 + 9, 16, 5), (0, .4, 1.4, .48))
    for q in (-1, 1):
        m.quad(s, (q * (w / 2 + 9), 0, 0), (q * (w / 2 + 9), 16.6, 0), (q * (w / 2 + 9), 16, 5), (q * (w / 2 + 9), 0, 5), (0, .4, .25, .48), n=(q, 0, 0), both=True)
    return m


def boarded(w=80, h=70, seed=1):
    """Planks nailed over an opening."""
    m, r = Mesh(), random.Random(seed)
    s, z = use(m, "boards"), 2
    while z < h - 10:
        t = r.uniform(12, 16)
        with m.at(0, 0, z + t / 2, roll=0, pitch=r.uniform(-4, 4)):
            m.board(s, -w / 2 - r.uniform(2, 10), 0, -t / 2, w / 2 + r.uniform(2, 10), 2.5, t / 2, "newtbs", 64)
        z += t + r.uniform(1, 7)
    return m


def radiator():
    return A.fit("sk_radiator", 220, 52, 9, 34, size=64)


# ------------------------------------------------------------ the funfair
def ferris(R=236, n=12, far=False):
    """Observation wheel with yellow gondolas; the axle runs along x and is R + 58 high."""
    m = Mesh()
    i, y, s = use(m, "steel"), use(m, "yellow"), use(m, "white")
    H, D, sd = R + 58, 26, 3 if far else 4
    p = lambda a, r, x: (x, r * math.cos(a), H + r * math.sin(a))  # noqa: E731
    for x in (-D, D):
        for r, t in ((R, 2.6), (R * .60, 1.8)) if not far else ((R, 3),):
            m.tube(s, [p(a, r, x) for a in np.linspace(0, math.tau, n + 1)], t, 3, 1, 90)
        for k in range(n if not far else n // 2):
            a = math.tau * k / (n if not far else n // 2)
            m.tube(s, [p(a, 8, x * .5), p(a, R, x)], 1.7, 3, 1, 90)
        for d in (-1, 1):                                                                       # legs
            m.tube(i, [(x * 2.7, d * 132, 0), (x * 1.2, 0, H)], [6, 5], sd, 1, 90)
        if not far:
            m.tube(i, [(x * 2.0, -66, H / 2), (x * 2.0, 66, H / 2)], 3, 4, 1, 90)
    m.tube(i, [(-D * 1.5, 0, H), (D * 1.5, 0, H)], 8, 6, 1, 60, caps=i)
    for k in range(12):
        a = math.tau * (k + .5) / 12
        _, gy, gz = p(a, R, 0)
        if not far:
            m.tube(i, [(-D, gy, gz), (D, gy, gz)], 1.6, 3)
        with m.at(0, gy, gz - 46):
            m.lathe(y, [(6, 0), (17, 3), (20, 20), (18, 21)], 5 if far else 6)
            m.lathe(y, [(24, 40), (13, 47), (0, 49)], 5 if far else 6)
            if not far:
                m.tube(i, [(0, 0, 3), (0, 0, 46)], 1.4, 3)
                for q in range(3):
                    b = math.tau * q / 3
                    m.tube(i, [(18 * math.cos(b), 18 * math.sin(b), 20), (18 * math.cos(b), 18 * math.sin(b), 41)], .9, 3) if q else None
    return m


def bumper(col="red", pole=True):
    """Fairground car of the 1980s, 66 long."""
    m = Mesh()
    b, r, i, u = use(m, col), use(m, "rubber"), use(m, "steel"), use(m, "white")
    ring = lambda sx, sy, z, n=8: [(sx * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), sy * math.copysign(abs(math.sin(a)) ** .72, math.sin(a)), z) for a in np.linspace(0, math.tau, n + 1)]  # noqa: E731
    m.grid(r, [ring(32, 22, 5), ring(35, 25, 7), ring(35, 25, 13), ring(32, 22, 15)], None, None)
    m.grid(b, [ring(32, 22, 14), ring(31, 21, 24), ring(26, 17, 29), ring(24, 15, 27)], None, None)
    m.fan(r, ring(24, 15, 14)[:-1], (0, 0, 1))
    m.pillow(b, 6, -15, 22, 30, 15, 33, 6, 2)                                                    # bonnet
    m.pillow(r, -26, -14, 14, -10, 14, 23, 3, 2), m.pillow(r, -28, -14, 20, -22, 14, 42, 3, 2)      # seat
    m.tube(i, [(6, 0, 26), (-1, 0, 33)], 1.2, 4)
    m.tube(r, [(-1 + 1.5 * math.cos(a), 6 * math.sin(a), 33 + 5 * math.cos(a)) for a in np.linspace(0, math.tau, 9)], .9, 4)
    m.board(u, 31, -9, 16, 34.5, 9, 22, "nsewt", 32)
    if pole:
        m.tube(i, [(-30, 0, 20), (-31, 0, 118)], 1.1, 4)
    return m


def rink(L=512, W=384, h=150):
    """Steel roof of the bumper cars, its sheets half gone; the middle of the floor is the origin."""
    m, r = Mesh(), random.Random(5)
    i, b, t = use(m, "steel"), use(m, "blue"), use(m, "yellow")
    X, Y = L / 2 - 10, W / 2 - 10
    for x in np.linspace(-X, X, 5):
        for y in (-Y, Y):
            m.tube(i, [(x, y, 0), (x, y, h)], 4, 6, 1, 90)
        m.tube(i, [(x, -Y, h), (x, 0, h + 26), (x, Y, h)], 3, 4, 1, 90), m.tube(i, [(x, -Y, h), (x, Y, h)], 2.2, 4, 1, 90)
    for y, z in ((-Y, h), (-Y / 2, h + 13), (0, h + 26), (Y / 2, h + 13), (Y, h)):
        m.tube(i, [(-X, y, z), (X, y, z)], 2.4, 4, 1, 90)
    for k in range(8):                                                                          # what is left of the roof
        for s in (-1, 1):
            for j in range(2):
                if r.random() < .52:
                    x0, x1 = -X + 2 * X * k / 8, -X + 2 * X * (k + 1) / 8
                    y0, y1 = s * Y * j / 2, s * Y * (j + 1) / 2
                    q = [(x0, y0, h + 29 - 13 * j), (x1, y0, h + 29 - 13 * j), (x1, y1, h + 16 - 13 * j), (x0, y1, h + 16 - 13 * j)]
                    m.quad(b if (k + j) % 3 else t, *(q if s > 0 else q[::-1]), (0, 0, 1, 1), both=True)
    for y in (-Y, Y):
        for x0, x1 in ((-X, -56), (56, X)):
            for z in (18, 34):
                m.tube(t, [(x0, y, z), (x1, y, z)], 1.6, 4, 1, 90)
    return m


# ------------------------------------------------------------ trees that took the town back
AUTUMN = {"gold": (1.7, 1.12, .42), "rust": (1.5, .72, .36), "dull": (1.15, 1.0, .55), "green": (.86, 1.0, .5)}


@lru_cache(None)
def crown(col):
    return F_.kept(f"autumn_{col}", lambda: F_.ball(("pac2", "pac4", "per1"), 11 + len(col), 130, (90, 150), AUTUMN[col])) if False else F_.ball(("pac2", "pac4", "per1"), 11 + len(col), 130, (90, 150), AUTUMN[col])


def birchtree(seed=1, h=330, col="gold", far=False):
    m, r = Mesh(), random.Random(seed)
    b, c = use(m, "bark"), m.skin("crown_" + col, crown(col))
    a = r.uniform(0, 6.28)
    path = [(math.cos(a) * 26 * t * t, math.sin(a) * 26 * t * t, h * t - 6) for t in np.linspace(0, 1, 2 if far else 5)]
    m.tube(b, path, [7, 3] if far else [8, 7, 5.5, 4, 2], 3 if far else 6, 1, 110)
    m.bone = 0
    for j in range(3 if far else 6):
        q, t = j * 2.4, .52 + .5 * j / (2 if far else 5)
        d = 38 * (1.15 - t) * 2
        SH.clump(m, c, (path[-1][0] * t + math.cos(q) * d, path[-1][1] * t + math.sin(q) * d, h * t), (74 if far else 56) * (1.3 - .45 * t), r, 1 if far else 2, .4, 1.1)
    return m


def shrub(seed=1, col="dull", r_=34):
    m, r = Mesh(), random.Random(seed)
    c = m.skin("crown_" + col, crown(col))
    SH.clump(m, c, (0, 0, r_ * .8), r_, r, 2, .4, .9)
    return m


# ------------------------------------------------------------ street plates
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def letters(text, h=34, col=(150, 50, 40)):
    """Big roof or facade letters cut from sheet metal, cyrillic."""
    from PIL import ImageFont
    m = Mesh()
    f = ImageFont.truetype(FONT, 100)
    x = -sum(f.getlength(c) for c in text) * h / 145
    s = use(m, "steel")
    for i, c in enumerate(text):
        w_ = f.getlength(c)
        if c != " ":
            im = Image.new("RGBA", (96, 96), (*col, 0))
            ImageDraw.Draw(im).text((48, 48), c, font=ImageFont.truetype(FONT, 100), fill=(*col, 255), anchor="mm")
            W = h * .66
            cx = x + w_ * h / 145
            k = m.skin(f"let{ord(c)}", im)
            m.quad(k, (-cx + W, 6, 0), (-cx - W, 6, 0), (-cx - W, 6, h * 1.32), (-cx + W, 6, h * 1.32), both=True)
            m.tube(s, [(-cx, 0, h * .4), (-cx, 6, h * .4)], 1, 3)
        x += w_ * h / 72.5
    return m


# ------------------------------------------------------------ street furniture and rooms
def lamppost(h=300):
    """Concrete mast with a steel arm."""
    m = Mesh()
    m.tube(use(m, "slab"), [(0, 0, -8), (0, 0, h)], [7, 4.5], 6, 1, 90)
    m.tube(use(m, "steel"), [(0, 0, h - 6), (0, 22, h + 14), (0, 64, h + 18)], 2, 4)
    m.board("steel", -7, 58, h + 12, 7, 88, h + 19, "nsewtb", 32)
    return m


def kiosk(text="СОЮЗПЕЧАТЬ", col="blue"):
    """Newspaper stand, 128 x 88, 112 high."""
    from PIL import ImageFont
    m = Mesh()
    p, g, s = use(m, col), m.skin("bglass", glazing()), use(m, "slab")
    bar(m, p, -58, -38, 0, 58, 38, 42, "nsew")
    for a, b, n in (((58, 38), (-58, 38), 4), ((-58, 38), (-58, -38), 2.4), ((-58, -38), (58, -38), 4), ((58, -38), (58, 38), 2.4)):
        m.quad(g, (*a, 42), (*b, 42), (*b, 96), (*a, 96), (0, 0, n, 1))
    bar(m, s, -66, -46, 96, 66, 52, 104, "nsewtb")
    im = Image.new("RGB", (256, 32), tuple(int(v * .8) for v in PAINT[col]))
    ImageDraw.Draw(im).text((128, 16), text, font=ImageFont.truetype(FONT, 24), fill=(206, 202, 184), anchor="mm")
    face(m, m.skin("kiosk" + col, grain(im, "rusty_painted_metal", .4)), -60, 104, 60, 119, 50)
    bar(m, p, -60, 47, 104, 60, 49.8, 119, "sewt")
    bar(m, p, -40, 38, 38, 40, 48, 42, "newtb")
    return m


def blackboard(lines, w=150, h=62):
    from PIL import ImageFont
    im = F_.dyed("peeling_painted_wall", (44, 66, 56), 256, 106, keep=.1, contrast=.5)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf" if __import__("os").path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf") else FONT.replace("-Bold", ""), 17)
    for i, t in enumerate(lines):
        d.text((14, 10 + 25 * i), t, font=f, fill=(196, 198, 188))
    m = Mesh()
    face(m, m.skin("board" + str(len(lines[0])), im), -w / 2, 0, w / 2, h, 3)
    bar(m, use(m, "wood"), -w / 2 - 4, 0, -5, w / 2 + 4, 7, 0), bar(m, "wood", -w / 2 - 4, 0, h, w / 2 + 4, 4, h + 4)
    for x in (-w / 2 - 4, w / 2):
        bar(m, "wood", x, 0, 0, x + 4, 4, h, "new")
    return m


def gate(col="red", w=150, h=128, text=""):
    """Folding gate of a garage."""
    from PIL import ImageFont
    im = F_.dyed("rusty_painted_metal", PAINT[col], 256, 224, keep=.3, contrast=1.3)
    d = ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle((i * 64 + 2, 3, i * 64 + 61, 222), outline=(50, 34, 30), width=3), d.rectangle((i * 64 + 14, 30, i * 64 + 49, 76), fill=(28, 34, 38), outline=(120, 110, 96), width=3)
    if text:
        d.text((128, 140), text, font=ImageFont.truetype(FONT, 60), fill=(210, 206, 190), anchor="mm")
    m = Mesh()
    face(m, m.skin("gate" + col + text, im), -w / 2, 0, w / 2, h, 3)
    import finish
    s = use(m, "slab")
    for q in (-1, 1):
        x0, x1 = sorted((q * w / 2, q * (w / 2 + 10)))
        finish.block(m, s, finish.rect(x0, 0, x1, h), 9, 1.8, seed=q)
    finish.block(m, s, finish.rect(-w / 2 - 10, h, w / 2 + 10, h + 12), 10, 1.8)
    return m


def tower(h=108, long=144, wide=84):
    """Diving platform: its back is at y = 0, it reaches out over the water towards +y."""
    m = Mesh()
    s, i = use(m, "slab"), use(m, "blue")
    bar(m, s, -wide / 2, 0, h - 8, wide / 2, long, h, "nsewtb")
    for x in (-wide / 2 + 8, wide / 2 - 8):
        m.tube(s, [(x, 40, 0), (x, 60, h - 8)], 6, 6, 1, 90)
        for y in range(8, long - 30, 34):
            m.tube(i, [(x * 1.2, y, h), (x * 1.2, y, h + 34)], 1.3, 4)
        m.tube(i, [(x * 1.2, 8, h + 34), (x * 1.2, long - 36, h + 34)], 1.6, 4)
    return m


def startblock():
    m = Mesh()
    s = use(m, "slab")
    m.hexa if False else None
    bar(m, s, -13, -14, 0, 13, 14, 18, "nsew")
    m.quad(s, (15, 17, 18), (-15, 17, 18), (-15, -17, 24), (15, -17, 24), (0, 0, .3, .3))
    for x in (-15, 15):
        m.quad(s, (x, 17, 18), (x, -17, 24), (x, -17, 18), (x, 17, 15), (0, 0, .3, .1), both=True)
    m.quad(s, (15, 17, 15), (-15, 17, 15), (-15, 17, 18), (15, 17, 18), (0, 0, .3, .1)), m.quad(s, (-15, -17, 18), (15, -17, 18), (15, -17, 24), (-15, -17, 24), (0, 0, .3, .1))
    return m


def clock(r=26):
    """Four-coloured hands of the training clock in every Soviet pool."""
    im = Image.new("RGB", (128, 128), (190, 188, 174))
    d = ImageDraw.Draw(im)
    for k in range(60):
        a = math.tau * k / 60
        d.line((64 + 58 * math.cos(a), 64 + 58 * math.sin(a), 64 + (48 if k % 5 else 42) * math.cos(a), 64 + (48 if k % 5 else 42) * math.sin(a)), fill=(30, 30, 30), width=1 if k % 5 else 3)
    for a, c in ((.4, (150, 40, 34)), (1.97, (40, 70, 120)), (3.54, (30, 30, 30)), (5.11, (180, 140, 40))):
        d.line((64, 64, 64 + 46 * math.cos(a), 64 + 46 * math.sin(a)), fill=c, width=5)
    m = Mesh()
    k, s = m.skin("clock", grain(im, "rusty_painted_metal", .3)), use(m, "steel")
    P = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, math.tau, 13)]
    for (a, b), (c, e) in zip(P, P[1:]):
        m.tri(k, (0, 5, r), (c, 5, r + e), (a, 5, r + b), both=True) if False else m.quad(k, (0, 5, r), (0, 5, r), (c, 5, r + e), (a, 5, r + b), both=True)
        m.quad(s, (a, 0, r + b), (c, 0, r + e), (c, 5, r + e), (a, 5, r + b), (0, 0, .2, .1), both=True)
    for n, v in m.strips.items():
        if n == k:
            for st in v:
                st[:] = [(q[0], q[1], .5 - q[0][0] / r / 2.06, .5 + (q[0][2] - r) / r / 2.06, *q[4:]) for q in st]
    return m


def hoop():
    m = Mesh()
    b, i = use(m, "white"), use(m, "red")
    bar(m, b, -34, 22, 0, 34, 25, 42, "nsewtb")
    m.tube(use(m, "steel"), [(0, 0, 14), (0, 22, 14)], 3, 4)
    m.tube(i, [(12 * math.cos(a), 39 + 12 * math.sin(a), 8) for a in np.linspace(0, math.tau, 11)], 1.2, 4)
    return m


def hazard():
    """Yellow triangle on a post: radiation."""
    im = Image.new("RGBA", (128, 128), (190, 150, 40, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(64, 6), (124, 114), (4, 114)], fill=(196, 156, 44, 255), outline=(40, 34, 28, 255)), d.line([(64, 14), (115, 109), (13, 109), (64, 14)], fill=(40, 34, 28, 255), width=5)
    for a in (90, 210, 330):
        d.pieslice((40, 52, 88, 100), a - 30, a + 30, fill=(40, 34, 28, 255))
    d.ellipse((57, 69, 71, 83), fill=(196, 156, 44, 255)), d.ellipse((60, 72, 68, 80), fill=(40, 34, 28, 255))
    m = Mesh()
    k = m.skin("hazard", im)
    m.quad(k, (17, 2, 46), (-17, 2, 46), (-17, 2, 80), (17, 2, 80), both=True)
    m.tube(use(m, "steel"), [(0, 0, -4), (0, 0, 78)], 1.4, 4)
    return m


def pipe(L, r=13):
    """Lagged heating pipe along x."""
    m = Mesh()
    m.tube(use(m, "slab"), [(-L / 2, 0, 0), (L / 2, 0, 0)], r, 7, 1, 80)
    for x in np.arange(-L / 2 + 30, L / 2, 90):
        m.tube(use(m, "steel"), [(x, 0, 0), (x + 5, 0, 0)], r + 1.2, 7, 1, 30)
    return m


def masks(n=9, seed=2):
    """Children's gas masks, thrown on the floor."""
    r, out = random.Random(seed), []
    for i in range(n):
        a, d = i * 2.4, 34 * math.sqrt((i + .3) / n)
        out.append(turned(A.fit("sk_gasmask", 90, 15, None, None, pick=0, size=64, at=(0, 0, 0)), r.uniform(0, 360), math.cos(a) * d * 1.3, math.sin(a) * d))
    return A.join(*out)


def turned(m, deg, x=0, y=0, z=0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for v in m.strips.values():
        for st in v:
            st[:] = [((q[0][0] * c - q[0][1] * s + x, q[0][0] * s + q[0][1] * c + y, q[0][2] + z), (q[1][0] * c - q[1][1] * s, q[1][0] * s + q[1][1] * c, q[1][2]), *q[2:]) for q in st]
    return m


def ticks(sec=1.0, seed=4, n=17):
    """Dosimeter: dry, irregular clicks."""
    r, out = random.Random(seed), np.zeros(int(sec * 22050))
    for _ in range(n):
        i = int(r.uniform(0, sec - .02) * 22050)
        t = np.arange(260) / 22050
        out[i:i + 260] += np.sin(t * math.tau * 2300) * np.exp(-t * 900) * r.uniform(.4, 1)
    return np.tanh(out * .8)


def bench(L=104):
    """Park bench: slats on two concrete feet."""
    m = Mesh()
    s, b = use(m, "slab"), use(m, "slats")
    for x in (-L / 2 + 16, L / 2 - 16):
        bar(m, s, x - 4, -13, 0, x + 4, 13, 14, "newst")
        m.quad(s, (x - 4, -12, 14), (x + 4, -12, 14), (x + 4, -19, 40), (x - 4, -19, 40), (0, 0, .2, .4), both=True)
    for y in (-11, -3, 5):
        bar(m, b, -L / 2, y, 14, L / 2, y + 6.5, 17, "newtb")
    for y, z in ((-13, 22), (-15.5, 31)):
        bar(m, b, -L / 2, y, z, L / 2, y + 2, z + 7, "nsewt")
    return m


@lru_cache(None)
def veneer(kind):
    """Polished veneer of the wall units that stood in every flat."""
    im = F_.dyed("dark_paneled_wood" if kind else "wood_floor_worn", (112, 62, 38), 128, 128, part=(0, 0, .5, .5), keep=.15, contrast=.5)
    d = ImageDraw.Draw(im)
    if kind == "doors":
        for x in (0, 64):
            d.rectangle((x + 1, 1, x + 62, 126), outline=(48, 26, 18), width=2), d.rectangle((x + (52 if not x else 8), 54, x + (54 if not x else 10), 74), fill=(176, 150, 90))
    if kind == "drawers":
        for y in (0, 32, 64, 96):
            d.rectangle((1, y + 1, 126, y + 30), outline=(48, 26, 18), width=2), d.rectangle((54, y + 14, 74, y + 17), fill=(176, 150, 90))
    if kind == "glass":
        d.rectangle((6, 4, 121, 123), fill=(34, 32, 32))
        r = random.Random(2)
        for y in (44, 84, 121):
            x = 12
            while x < 112:
                q, h = r.randint(4, 9), r.randint(12, 26)
                d.rectangle((x, y - h, x + q, y), fill=r.choice(((112, 52, 44), (60, 78, 84), (150, 140, 116), (80, 92, 66), (128, 104, 60)))) if r.random() < .75 else None
                x += q + 1
            d.rectangle((6, y, 121, y + 3), fill=(92, 52, 34))
    return im


def wallunit(kinds=("doors", "glass", "drawers"), w=46, h=92, deep=22):
    """Row of cupboards along a wall."""
    m, L = Mesh(), w * len(kinds)
    s = m.skin("veneer", veneer(""))
    for i, k in enumerate(kinds):
        x = L / 2 - w * (i + 1)
        if k == "drawers":                                                                      # low part with an open niche above
            face(m, m.skin("ven_drawers", veneer(k)), x, 4, x + w, 42, deep), bar(m, s, x, 0, 42, x + w, deep, 44, "ntb"), bar(m, s, x, 0, h - 4, x + w, deep, h, "ntb")
            face(m, m.skin("ven_doors", veneer("doors")), x, 44, x + w, h - 4, 2)
        else:
            face(m, m.skin("ven_" + k, veneer(k)), x, 4, x + w, h, deep)
    bar(m, s, -L / 2, 0, 0, L / 2, deep, h, "ewt")
    return m


def couch(col=(112, 84, 52), L=150):
    """Fold-out sofa with wooden arms."""
    m = Mesh()
    c, s = m.skin("couch", F_.dyed("wool_boucle", col, 64, 64, keep=.1)), m.skin("veneer", veneer(""))
    for x0, x1 in ((-L / 2 + 5, -1), (1, L / 2 - 5)):
        m.pillow(c, x0, 6, 10, x1, 46, 26, 4, 2), m.pillow(c, x0, 3, 24, x1, 15, 52, 4, 2)
    bar(m, s, -L / 2 + 5, 6, 3, L / 2 - 5, 44, 11, "new")
    for x in (-L / 2, L / 2 - 5):
        bar(m, s, x, 2, 0, x + 5, 46, 36, "newst")
    return m


def litter(seed=1, r=70, kind="paper"):
    """Paper and plaster that came down over the years: one flat picture on the floor."""
    q = random.Random(seed)
    im = Image.new("RGBA", (256, 256), (150, 146, 134, 0))
    d = ImageDraw.Draw(im)
    for i in range(46 if kind == "paper" else 80):
        a, t = q.uniform(0, math.tau), 112 * math.sqrt(q.random())
        x, y, b = 128 + math.cos(a) * t, 128 + math.sin(a) * t, q.uniform(0, math.tau)
        if kind == "paper" and i % 2:
            u, v, c = q.uniform(9, 13), q.uniform(6, 9), q.choice(((176, 170, 150), (158, 152, 132), (142, 140, 128), (150, 122, 96)))
            p = [(x + math.cos(b) * i_ * u - math.sin(b) * j * v, y + math.sin(b) * i_ * u + math.cos(b) * j * v) for i_, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        else:
            u, c = q.uniform(2, 9), q.choice(((150, 148, 138), (122, 120, 112), (134, 128, 112)))
            p = [(x + math.cos(b + k) * u * q.uniform(.5, 1), y + math.sin(b + k) * u * q.uniform(.5, 1)) for k in (0, 1.2, 2.3, 3.6, 5)]
        d.polygon(p, fill=(*c, 255), outline=(*[int(v_ * .55) for v_ in c], 255))
    m = Mesh()
    m.quad(m.skin(f"litter{seed}{kind[:2]}", im), (-r, -r, .8), (r, -r, .8), (r, r, .8), (-r, r, .8), n=(0, 0, 1)) if False else m.quad(m.skin(f"litter{seed}{kind[:2]}", im), (-r, -r, .8), (r, -r, .8), (r, r, .8), (-r, r, .8))
    return m


def wallrack(*a, **kv):
    """The same, for a wall: its back at y = 0."""
    m = rack(*a, **kv)
    d = kv.get("deep", a[2] if len(a) > 2 else 40) / 2
    m.strips = {k: [[((p[0][0], p[0][1] + d, p[0][2]), *p[1:]) for p in t] for t in v] for k, v in m.strips.items()}
    return m


def rack(L=128, h=76, deep=40, goods=True, seed=1):
    """Shop shelf that stands free, with what was left in it."""
    m, r = Mesh(), random.Random(seed)
    s, w_ = use(m, "steel"), use(m, "white")
    for x in (-L / 2, L / 2 - 3):
        bar(m, s, x, -deep / 2, 0, x + 3, deep / 2, h, "newst")
    bar(m, w_, -L / 2 + 3, -1, 4, L / 2 - 3, 1, h - 3, "ns")
    for z in (6, 28, 50, h - 3):
        bar(m, w_, -L / 2 + 3, -deep / 2, z, L / 2 - 3, deep / 2, z + 2.5, "nstb")
    if goods:
        for z in (8.5, 30.5, 52.5):
            for sd in (-1, 1):
                x = -L / 2 + 8
                while x < L / 2 - 18:
                    if r.random() < .38:
                        c = use(m, r.choice(("yellow", "blue", "red", "white")))
                        m.tube(c, [(x + 5, sd * 11, z), (x + 5, sd * 11, z + r.choice((8, 11)))], 4.4, 6, 1, 20, caps=c)
                    x += r.uniform(10, 16)
    return m


def chair():
    """Plain bent-tube chair with a plywood seat."""
    m = Mesh()
    s, i = m.skin("veneer", veneer("")), use(m, "steel")
    bar(m, s, -10, -9, 22, 10, 10, 24, "nsewtb"), bar(m, s, -10, 9.5, 34, 10, 11, 47, "nsewtb")
    for x in (-9, 9):
        m.tube(i, [(x, -8, 0), (x, -8, 22)], .9, 4), m.tube(i, [(x, 11, 0), (x, 8.5, 24), (x, 10.5, 46)], .9, 4)
    return m
