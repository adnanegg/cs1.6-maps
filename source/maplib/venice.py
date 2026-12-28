"""venice.py: pieces of an old lagoon town: pointed windows, stone doors, gondolas, mooring poles, chimneys, painted street names, stone bridges, a glass furnace.

Wall pieces stand with their back to the plane y = 0, the middle at x = 0 and the front towards +y (like medina.py).
"""
import hashlib
import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import photo as F_
from mdl import Mesh
from medina import face, bar, grain

SHUT = {"green": (52, 84, 66), "brown": (112, 72, 46), "blue": (70, 98, 112), "red": (120, 50, 40)}
GLASS = {"ruby": (150, 34, 40), "sea": (54, 132, 140), "amber": (206, 134, 40), "green": (62, 122, 72), "cobalt": (40, 66, 150), "milk": (206, 204, 192)}


def stone(size=128, light=1.0):
    return F_.dyed("concrete_wall_006", tuple(v * light for v in (206, 200, 184)), size, size, keep=.1, contrast=1.1)


def panes(cols=2, rows=3, curtain=0, lit=False, seed=1):
    """Window seen from outside: dark room, a little sky in the glass, wooden bars."""
    r = random.Random(seed)
    t = np.linspace(0, 1, 128)[:, None, None]
    a = np.array((92, 108, 122.)) * (1 - t) + np.array((26, 30, 34.)) * t if not lit else np.array((214, 164, 92.)) * (1 - t * .4)
    a = np.repeat(a, 128, 1)
    if curtain:
        for x0, x1 in ((0, 34), (94, 128)):
            f = .82 + .18 * np.sin(np.arange(x1 - x0) * .7 + r.random())
            a[:, x0:x1] = np.array((168, 160, 140.)) * f[None, :, None] * (1 - .35 * t)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(cols + 1):
        x = i * 127 / cols
        d.line((x, 0, x, 128), fill=(70, 58, 46), width=9 if i in (0, cols) else 7)
    for i in range(rows + 1):
        d.line((0, i * 127 / rows, 128, i * 127 / rows), fill=(70, 58, 46), width=8 if i in (0, rows) else 4)
    return grain(im, "plastered_wall_02", .35)


def leaf(rgb):
    """Door leaf: two rows of raised fields."""
    im = F_.dyed("rough_pine_door", rgb, 128, 256, part=(0, 0, .5, 1), keep=.12, contrast=1.2)
    d = ImageDraw.Draw(im)
    lo, hi = tuple(int(v * .4) for v in rgb), tuple(min(255, int(v * 1.4)) for v in rgb)
    d.line((63, 0, 63, 256), fill=lo, width=4)
    for x0 in (10, 74):
        for y0, y1 in ((14, 84), (100, 150), (166, 242)):
            d.rectangle((x0, y0, x0 + 44, y1), outline=lo, width=4), d.rectangle((x0 + 9, y0 + 9, x0 + 35, y1 - 9), outline=hi, width=2)
    d.ellipse((70, 124, 80, 134), fill=(186, 156, 84))
    return im


def shutter(rgb):
    im = F_.dyed("rough_pine_door", rgb, 64, 128, part=(0, 0, .25, 1), keep=.1, contrast=1.1)
    d = ImageDraw.Draw(im)
    lo, hi = tuple(int(v * .5) for v in rgb), tuple(min(255, int(v * 1.3)) for v in rgb)
    for y in range(8, 122, 5):
        if not 60 < y < 68:
            d.line((8, y, 55, y), fill=lo, width=2), d.line((8, y + 2, 55, y + 2), fill=hi)
    d.rectangle((0, 0, 63, 127), outline=lo, width=2)
    return im


def lacquer():
    return F_.dyed("dark_paneled_wood", (34, 32, 34), 64, 64, contrast=.7)


def stripes(rgb, pale=(206, 198, 180)):
    """Barber's stripes for a mooring pole."""
    im = Image.new("RGB", (64, 64), pale)
    d = ImageDraw.Draw(im)
    for k in (-64, 0, 64):
        d.polygon([(0, 64 + k), (0, 32 + k), (64, -32 + k), (64, k)], fill=rgb)
    return grain(im, "weathered_planks", .5)


def glow():
    y, x = np.mgrid[0:64, 0:64] / 31.5 - 1
    r = np.sqrt(x * x + y * y).clip(0, 1)[..., None]
    return Image.fromarray((np.array((255, 232, 170.)) * (1 - r) + np.array((206, 78, 18.)) * r).astype(np.uint8))


@lru_cache(None)
def pic(name):
    k, _, c = name.partition("_")
    if k == "leaf":
        return leaf(SHUT[c])
    if k == "shut":
        return shutter(SHUT[c])
    if k == "pane":
        return panes(curtain=int(c) % 2, seed=int(c), lit=int(c) == 4)
    if k == "pole":
        return stripes({"red": (134, 40, 36), "blue": (44, 68, 112), "green": (46, 86, 66)}[c])
    if k == "vase":
        return F_.dyed("plastered_wall_02", GLASS[c], 32, 32, contrast=.7)
    return {"stone": stone, "lacquer": lacquer, "hot": glow, "iron": lambda: F_.dyed("rusty_metal_02", (52, 48, 46), 64, 64, contrast=.7), "wood": lambda: F_.surface("weathered_brown_planks", 128, 128, .82, part=(0, 0, .5, .5)),
            "brick": lambda: F_.dyed("brick_wall_006", (150, 92, 72), 128, 128, keep=.35), "plush": lambda: F_.dyed("rough_linen", (112, 34, 36), 64, 64), "tarp": lambda: F_.dyed("rough_linen", (56, 82, 108), 64, 64, contrast=1.2),
            "tile": lambda: F_.surface("clay_roof_tiles", 128, 128, 1), "steel": lambda: F_.dyed("rusty_painted_metal", (150, 152, 150), 32, 32, contrast=.6), "firebrick": lambda: F_.surface("rough_plaster_brick_02", 128, 128, .8), "leafy": lambda: F_.dyed("grass_medium_02", (128, 156, 78), 64, 64),
            "petal": lambda: F_.dyed("grass_medium_02", (226, 84, 84), 64, 64)}[name]()


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return names[0]


def head(w, h, kind):
    """Upper edge of an opening from right to left, as (x, z)."""
    r = w / 2
    if kind == "square":
        return [(r, h), (-r, h)]
    if kind == "round":
        return [(r * math.cos(t), h - r + r * math.sin(t)) for t in np.linspace(0, math.pi, 7)]
    s = h - w * .95                                                                              # pointed, with the double curve of the lagoon
    half = [(r, s), (r * .96, s + w * .24), (r * .72, s + w * .48), (r * .34, s + w * .66), (r * .1, s + w * .78), (0, h)]
    return half + [(-x, z) for x, z in half[-2::-1]]


def flat(m, skin, P, y, uv):
    """Convex fan towards +y."""
    c = (0, P[0][1])
    for a, b in zip(P, P[1:] + P[:1]):
        if abs((a[0] - c[0]) * (b[1] - c[1]) - (a[1] - c[1]) * (b[0] - c[0])) > .5:
            t = [a, b, c]
            if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0:
                t = [a, c, b]
            m.strip(skin, [((x, y, z), (0, 1, 0), *uv(x, z)) for x, z in t])


def opening(m, skin, w, h, kind, frame=8, out=4, back=1.0, sill=True):
    """A picture in a frame of white stone."""
    H = head(w, h, kind)
    S = use(m, "stone")
    P = [(w / 2, 0), *H, (-w / 2, 0)]
    low = [(w / 2, 0), H[0], H[-1], (-w / 2, 0)]
    uv = lambda x, z: (.5 - x / w, 1 - z / h)  # noqa: E731
    flat(m, skin, P if kind != "square" else low, back, uv)
    O = []
    for i, (x, z) in enumerate(P):
        k = 1 + 2 * frame / w
        O.append((x * k, z if i in (0, len(P) - 1) else z + frame * (min(1, max(0, (z - H[0][1]) / max(1, h - H[0][1]))) if kind != "square" else 1)))
    for a, b, c, d in zip(P, P[1:], O[1:], O):
        m.quad(S, (a[0], out, a[1]), (b[0], out, b[1]), (c[0], out, c[1]), (d[0], out, d[1]), (0, 0, .12, .4)) if (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) < 0 else \
            m.quad(S, (d[0], out, d[1]), (c[0], out, c[1]), (b[0], out, b[1]), (a[0], out, a[1]), (0, 0, .12, .4))
        m.quad(S, (a[0], back, a[1]), (b[0], back, b[1]), (b[0], out, b[1]), (a[0], out, a[1]), (0, 0, .1, .1), both=True)
        m.quad(S, (d[0], 0, d[1]), (d[0], out, d[1]), (c[0], out, c[1]), (c[0], 0, c[1]), (0, 0, .1, .2), both=True)
    if sill:
        bar(m, S, -w / 2 - frame - 3, 0, -6, w / 2 + frame + 3, out + 5, 0)


def window(kind="square", shut="green", w=40, h=72, look=1, flowers=False):
    m = Mesh()
    p = use(m, f"pane_{look}")
    opening(m, p, w, h, kind, 7 if kind != "square" else 6)
    if shut:
        s = use(m, "shut_" + shut)
        for side in (-1, 1):
            x0 = side * (w / 2 + 7)
            x1 = x0 + side * w * .52
            a, b = min(x0, x1), max(x0, x1)
            bar(m, s, a, 0, -1, b, 2.4, h + 2, "ewt"), face(m, s, a, -1, b, h + 2, 2.5)
    if flowers:
        use(m, "leafy", "petal"), bar(m, use(m, "wood"), -w / 2, 9, 0, w / 2, 17, 8)
        r = random.Random(3)
        for i in range(7):
            x, c = -w / 2 + 4 + i * (w - 8) / 6, r.choice(("leafy", "petal", "leafy"))
            for a in (.4, 1.9):
                u = (5 * math.cos(a), 5 * math.sin(a))
                m.quad(c, (x + u[0], 13 + u[1], 7), (x - u[0], 13 - u[1], 7), (x - u[0] * 1.3, 13 - u[1] * 1.3 + 2, 15 + r.random() * 5), (x + u[0] * 1.3, 13 + u[1] * 1.3 + 2, 15 + r.random() * 5), n=(0, .5, .8), both=True)
    return m


def triple(shut=None, w=34, h=92, look=1):
    """Three pointed windows on one stone balcony: the best room of a merchant's house."""
    m = Mesh()
    for k in (-1, 0, 1):
        with m.at(k * (w + 12)):
            opening(m, use(m, f"pane_{look}"), w, h, "gothic", 6, 4, sill=False)
    S, L = use(m, "stone"), 1.5 * w + 26
    bar(m, S, -L, 0, -8, L, 26, 0), bar(m, S, -L, 20, 30, L, 27, 35)
    for x in (-L, L - 7):
        bar(m, S, x, 0, 30, x + 7, 20, 35), bar(m, S, x, 20, 0, x + 7, 27, 30, "newt")
    for x in np.linspace(-L + 13, L - 13, 9):
        m.tube(S, [(x, 23.5, 0), (x, 23.5, 12), (x, 23.5, 30)], 2.4, 4)
    for x in (-L * .7, L * .7):
        m.quad(S, (x + 5, 0, -24), (x - 5, 0, -24), (x - 5, 22, -8), (x + 5, 22, -8), (0, 0, .2, .3))
        for q in (x - 5, x + 5):
            m.tri(S, (q, 0, -24), (q, 22, -8), (q, 0, -8), both=True)
    return m


def door(col="green", w=60, h=122, kind="round"):
    m = Mesh()
    d = use(m, "leaf_" + col)
    opening(m, d, w, h, kind, 9, 6, 1.2, sill=False)
    bar(m, use(m, "stone"), -w / 2 - 12, 0, 0, w / 2 + 12, 11, 5, "newt")
    return m


def cornice(L):
    """White stone edge under a tiled roof; its top is at z = 0."""
    m = Mesh()
    t, s = use(m, "tile"), use(m, "stone")
    n = max(1, round(L / 110))
    for i in range(n):
        a, b = L / 2 - L * i / n, L / 2 - L * (i + 1) / n
        m.quad(t, (a, 18, -12), (b, 18, -12), (b, 0, 0), (a, 0, 0), (0, 0, 1, .25))
        m.quad(s, (a, 4, -26), (b, 4, -26), (b, 17, -12), (a, 17, -12), (0, 0, 1, .16)), m.quad(s, (a, 4, -32), (b, 4, -32), (b, 4, -26), (a, 4, -26), (0, 0, 1, .08))
    return m


def chimney(h=110):
    """The bell-shaped chimneys that keep sparks off the roofs."""
    m = Mesh()
    b, s = use(m, "brick"), use(m, "stone")
    bar(m, b, -13, -13, 0, 13, 13, h - 44, "nsew")
    q = lambda r, z: [(r * x, r * y, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731
    for (r0, z0), (r1, z1), k in (((13, h - 44), (27, h - 8), b), ((27, h - 8), (27, h), s), ((27, h), (17, h + 6), s)):
        A, B = q(r0, z0), q(r1, z1)
        for i in range(4):
            j = (i + 1) % 4
            m.quad(k, A[i], A[j], B[j], B[i])
    m.quad(s, *q(17, h + 6))
    return m


def pole(col="red", h=170):
    """Mooring pole; stands on the bed of the canal."""
    m = Mesh()
    p, w = use(m, "pole_" + col), use(m, "wood")
    n, R = 7, 5.5
    ring = [(R * math.cos(t), R * math.sin(t)) for t in np.linspace(0, math.tau, n + 1)]
    for z0, z1, k in ((0, h * .55, w), (h * .55, h, p)):
        for i in range(n):
            a, b = ring[i], ring[i + 1]
            nn = [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], 0), (a[0], a[1], 0)]
            m.quad(k, (*a, z0), (*b, z0), (*b, z1), (*a, z1), (i / n, 0, (i + 1) / n, 1), n=[tuple(v / R for v in q) for q in nn])
    for i in range(n):
        m.tri(use(m, "stone"), (*ring[i], h), (*ring[i + 1], h), (0, 0, h + 9))
    return m


def gondola(L=400, cover=None, bare=False, seg=17):
    """The long black boat, prow towards +x. bare: unpainted wood, as it stands in the yard."""
    m = Mesh()
    k, w = use(m, "wood") if bare else use(m, "lacquer"), use(m, "wood")
    T = np.linspace(-1, 1, seg)
    half = lambda t: 25 * max(.03, 1 - abs(t) ** 2.3)  # noqa: E731
    low, top = (lambda t: 34 * abs(t) ** 3.4), (lambda t: 21 + 34 * abs(t) ** 3)
    row = lambda f: [f(t) for t in T]  # noqa: E731
    for s in (1, -1):
        outer = [[(t * L / 2, s * half(t) * a, low(t) + (top(t) - low(t)) * b) for t in T] for a, b in ((.62, 0), (.9, .45), (1, 1))]
        inner = [[(t * L / 2, s * half(t) * a, low(t) + (top(t) - low(t)) * b) for t in T] for a, b in ((.9, 1), (.6, .2))]
        m.grid(k, outer, closed=False, both=True), m.grid(w if bare else k, inner, closed=False, both=True)
        m.grid(k, [outer[-1], inner[0]], closed=False, both=True)
    m.grid(w, [[(t * L / 2, s * half(t) * .62, low(t) + 4) for t in T] for s in (-1, 1)], closed=False, both=True)
    if not bare:
        f = use(m, "steel")
        x = L / 2 - 4
        prow = [(-9, 50), (3, 40), (7, 62), (6, 84), (-4, 92), (-14, 88), (-4, 80), (-2, 64)]            # the iron with its teeth
        for s in (1, -1):
            for i in range(1, len(prow) - 1):
                m.tri(f, *[(x + a, s * .8, b) for a, b in (prow[0], prow[i], prow[i + 1])], both=True)
        for i in range(5):
            bar(m, f, x - 14, -.8, 56 + i * 5, x - 2, .8, 58.5 + i * 5, "nstb")
        m.tube(w, [(-L * .22, -20, 22), (-L * .22, -21, 36), (-L * .215, -24, 42)], 1.8, 4)                # rest for the oar
        m.tube(w, [(-L * .42, -6, 33), (L * .12, -15, 27)], 1.6, 4)
    if cover:
        c = use(m, "tarp")
        U = np.linspace(-.72, .72, 9 if seg > 9 else 4)
        m.grid(c, [[(t * L / 2, half(t) * a * 1.06, top(t) + z) for t in U] for a, z in ((1, -4), (.94, 2), (.4, 11), (-.4, 11), (-.94, 2), (-1, -4))], closed=False, both=True)
    elif not bare:
        p = use(m, "plush")
        bar(m, p, -34, -15, 10, -12, 15, 19), bar(m, p, -40, -16, 10, -34, 16, 42)
        for x in (24, 62):
            bar(m, k, x, -20, 14, x + 10, 20, 18, "tnsew")
        bar(m, w, -L * .36, -13, 26, -L * .2, 13, 29, "tew")
    else:
        for t in (-.6, -.3, 0, .3, .6):
            bar(m, w, t * L / 2 - 2, -half(t) * .9, top(t) - 7, t * L / 2 + 2, half(t) * .9, top(t) - 3)
    return m


def trestle(w=70, h=30):
    m = Mesh()
    k = use(m, "wood")
    bar(m, k, -w / 2, -4, h - 7, w / 2, 4, h)
    for s in (-1, 1):
        for y in (-1, 1):
            m.tube(k, [(s * w * .4, y * 12, 0), (s * w * .36, y * 2, h - 4)], 2.2, 4)
    return m


# ------------------------------------------------------------ names painted on the walls
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def plate(top, low="", letter="", arrow=0):
    """White field with a black edge on the plaster, as on every corner in Venice. arrow: 1 to the reader's right, -1 left, 2 straight on."""
    W, H = 512, 168
    im, ink = Image.new("RGB", (W, H), (222, 216, 200)), (44, 40, 38)
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, W - 4, H - 4), outline=ink, width=6)
    x0, x1 = 24, W - 24
    if arrow:
        c = x1 - 34 if arrow != -1 else x0 + 34
        p = [(-34, -7), (4, -7), (4, -26), (36, 0), (4, 26), (4, 7), (-34, 7)]
        p = [(-a, b) for a, b in p] if arrow == -1 else [(b, -a) for a, b in p] if arrow == 2 else p
        d.polygon([(c + a, H / 2 + b) for a, b in p], fill=(150, 44, 34))
        x0, x1 = (x0, x1 - 80) if arrow != -1 else (x0 + 80, x1)
    if letter:
        c = x0 + 32 if arrow != -1 else x1 - 32
        d.rectangle((c - 32, H / 2 - 34, c + 32, H / 2 + 34), fill=(150, 44, 34))
        d.text((c, H / 2), letter, font=ImageFont.truetype(FONT, 50), fill=(232, 226, 210), anchor="mm")
        x0, x1 = (x0 + 78, x1) if arrow != -1 else (x0, x1 - 78)
    for t, y, size in ((top, 60 if low else H / 2, 54), (low, 120, 36)):
        while t and d.textlength(t, font=ImageFont.truetype(FONT, size)) > x1 - x0:
            size -= 2
        d.text(((x0 + x1) / 2, y), t, font=ImageFont.truetype(FONT, size), fill=ink, anchor="mm")
    return grain(im.resize((256, 84), Image.LANCZOS), "plastered_wall_04", .55)


def signs(rows, wide=84):
    m = Mesh()
    h = wide * 84 / 256
    for i, a in enumerate(rows):
        z = (len(rows) / 2 - i - 1) * (h + 2)
        face(m, m.skin("name" + "_".join(map(str, a)), plate(*a)), -wide / 2, z, wide / 2, z + h, .8)
    return m


# ------------------------------------------------------------ the glass workshop
def furnace(R=62, H=128):
    """Domed kiln of fire bricks with a glowing mouth towards +y and a flue."""
    m = Mesh()
    b, i, g = use(m, "firebrick"), use(m, "iron"), use(m, "hot")
    n = 12
    ring = lambda r, z: [(r * math.cos(t), r * math.sin(t), z) for t in np.arange(n) * math.tau / n + math.pi / n]  # noqa: E731
    m.grid(b, [ring(R, 0), ring(R, 62), ring(R * .9, 88), ring(R * .62, 112), ring(R * .24, H)], us=np.linspace(0, 6, n + 1), vs=np.linspace(0, 2, 5))
    m.tube(i, [(0, 0, H - 6), (0, 0, 262)], 11, 7)
    for z in (22, 64):
        m.grid(i, [ring(R + 1.5, z), ring(R + 1.5, z + 5)])
    y = R * math.cos(math.pi / n) + 2
    face(m, g, -15, 34, 15, 62, y + 1)
    for x0, z0, x1, z1 in ((-21, 28, -15, 68), (15, 28, 21, 68), (-15, 62, 15, 68)):
        bar(m, i, x0, y - 4, z0, x1, y + 5, z1)
    bar(m, i, -24, y - 4, 27, 24, y + 14, 33)
    return m


def vase(m, x, y, z, col, r=6, h=20, seed=0):
    k = use(m, "vase_" + col)
    q = random.Random(seed)
    prof = q.choice((((.45, 0), (1, .3), (.95, .5), (.35, .78), (.6, 1)), ((.6, 0), (.35, .12), (.8, .5), (1, 1)), ((.7, 0), (1, .25), (.5, .6), (.28, .8), (.34, 1)), ((.4, 0), (.75, .4), (1, .75), (.8, 1))))
    n = 6
    m.grid(k, [[(x + r * a * math.cos(t), y + r * a * math.sin(t), z + h * b) for t in np.arange(n) * math.tau / n] for a, b in prof], both=False)


def shelf(L=120, h=84, seed=1, D=22):
    """Rack full of finished glass."""
    m, r = Mesh(), random.Random(seed)
    w = use(m, "wood")
    for x in (-L / 2, L / 2 - 4):
        bar(m, w, x, 0, 0, x + 4, D, h, "newt")
    for z in (10, 36, 62):
        bar(m, w, -L / 2 + 4, 0, z, L / 2 - 4, D, z + 3, "ntb")
        x = -L / 2 + 13
        while x < L / 2 - 10:
            s = r.uniform(4, 7)
            vase(m, x, D / 2, z + 3, r.choice(list(GLASS)), s, r.uniform(11, 20), r.random())
            x += s * 2 + r.uniform(3, 7)
    return m


def bench(L=110, seed=1):
    """Glass blower's bench: iron table, pipes, a few pieces."""
    m, r = Mesh(), random.Random(seed)
    w, i = use(m, "wood"), use(m, "iron")
    bar(m, w, -L / 2, -22, 32, L / 2, 22, 37)
    for x in (-L / 2 + 3, L / 2 - 8):
        for y in (-19, 14):
            bar(m, w, x, y, 0, x + 5, y + 5, 32, "nsew")
    bar(m, i, -L / 2 + 8, -16, 37, -4, 16, 39, "tnsew")
    for y in (-8, 0, 7):
        m.tube(i, [(-L / 2 - 14, y, 40), (L / 2 - 30, y + 3, 40)], .9, 4)
    for x in (18, 34, 46):
        vase(m, x, r.uniform(-12, 12), 37, r.choice(list(GLASS)), 6, 18, r.random())
    return m


# ------------------------------------------------------------ bridges made of blocks
def bridge(w, x0, y0, x1, y1, z=0, rise=56, quay=52, n=14, wall="mattone", stone="istria", under=-70):
    """Stone bridge with steps over the box in world units (the water it crosses); it spans the longer side and reaches `quay` units onto the land at both ends."""
    m, along = w.m, x1 - x0 >= y1 - y0
    a, b, c, d = (x0, x1, y0, y1) if along else (y0, y1, x0, x1)
    P = (lambda u, v, h: (u, v, h)) if along else (lambda u, v, h: (v, u, h))  # noqa: E731
    U = [round(a - quay + (b - a + 2 * quay) * i / n) for i in range(n + 1)]
    tread = [z + round(rise * min(i + 1, n - i) / (n // 2)) for i in range(n)]
    line = lambda u: z + rise * (1 - abs(2 * (u - a + quay) / (b - a + 2 * quay) - 1))  # noqa: E731
    mid, half = (a + b) / 2, (b - a) / 2

    def arch(u):
        t = (u - mid) / half
        return z + under + (rise - under - 16) * math.sqrt(max(0, 1 - t * t)) if abs(t) < 1 else z - 4
    cuts = sorted({*U, a, b})
    for u0, u1 in zip(cuts, cuts[1:]):
        i = max(k for k in range(n) if U[k] <= u0)
        out = u1 <= a or u0 >= b
        lo = [z - 4, z - 4] if out else [round(arch(u0)), round(arch(u1))]
        q = lambda v0, v1, h0, h1: [P(u, v, h) for u, L_, h_ in ((u0, lo[0], h0), (u1, lo[1], h1)) for v in (v0, v1) for h in (L_, h_)]  # noqa: E731
        
        m.hull(q(c + 10, d - 10, tread[i], tread[i]), stone, m.detail)
        p0, p1 = round(line(u0)) + 38, round(line(u1)) + 38
        for v0, v1 in ((c, c + 10), (d - 10, d)):
            m.hull(q(v0, v1, p0 - 7, p1 - 7), wall, m.detail)
            o = 2
            m.hull([P(u, v, h) for u, h_ in ((u0, p0), (u1, p1)) for v in (v0 - o, v1 + o) for h in (h_ - 7, h_)], stone, m.detail)


def flat_view(mesh, size=(64, 96)):
    """The same wall piece as one picture on two triangles, for looking at it from far away."""
    import assets as A
    parts = []
    for k, strips in mesh.strips.items():
        P, N_, U, I = [], [], [], []
        for s in strips:
            for j in range(len(s) - 2):
                f = [s[j], s[j + 1], s[j + 2]] if j % 2 == 0 else [s[j + 1], s[j], s[j + 2]]
                I.append((len(P), len(P) + 1, len(P) + 2))
                P += [c[0] for c in f]
                N_ += [c[1] for c in f]
                U += [c[2:4] for c in f]
        parts.append((np.array(P, float), np.array(N_, float), np.array(U, float), np.array(I), mesh.skins[k], ""))
    im = A.shot(parts, (256, 256), 180, 0, over=2, light=(0, .8, .6), amb=.85)[0]
    im = im.crop(im.getbbox()).resize(size, Image.LANCZOS)
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
    q = np.concatenate([p[0] for p in parts])
    lo, hi = q.min(0), q.max(0)
    m = Mesh()
    face(m, m.skin("view" + hashlib.md5(a.tobytes()).hexdigest()[:8], Image.fromarray(a)), lo[0], lo[2], hi[0], hi[2], 4)
    return m


def upper(mesh, w, h, size=(96, 128)):
    """Window that people only see from below: a sharp picture with a real sill and a frame that throws an edge."""
    m = flat_view(mesh, size)
    s = use(m, "stone")
    bar(m, s, -w / 2 - 9, 0, -6, w / 2 + 9, 11, 0, "newtb")
    return m


def balcony(L):
    m = Mesh()
    S = use(m, "stone")
    bar(m, S, -L, 0, -8, L, 26, 0, "newtb"), bar(m, S, -L, 20, 30, L, 27, 35, "nstb")
    for x in (-L, L - 7):
        bar(m, S, x, 0, 30, x + 7, 20, 35, "ewtb"), bar(m, S, x, 20, 0, x + 7, 27, 30, "newt")
    for x in np.linspace(-L + 16, L - 16, 6):
        bar(m, S, x - 2.5, 21, 0, x + 2.5, 25, 30, "nse")
    return m


def triple_lite():
    import assets as A
    w = Mesh()
    for k in (-1, 0, 1):
        with w.at(k * 46):
            opening(w, use(w, "pane_1"), 34, 92, "gothic", 6, 4, sill=False)
    return A.join(flat_view(w, (192, 128)), balcony(77))


def far_lantern():
    m = Mesh()
    i = use(m, "iron")
    bar(m, i, -.9, 0, -3, .9, 26, -1, "ewtb"), bar(m, i, -3, 0, -22, 3, 2, 4, "n")
    q = lambda r, z: [(r * x, 26 + r * y, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731
    m.skin("lamp_", __import__("medina").pic("lamp_"))
    for (r0, z0), (r1, z1) in (((5, -30), (10, -22)), ((10, -22), (3, -7))):
        A_, B_ = q(r0, z0), q(r1, z1)
        for k in range(4):
            j = (k + 1) % 4
            m.quad("lamp_", A_[k], A_[j], B_[j], B_[k])
    return m
