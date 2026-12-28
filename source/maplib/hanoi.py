"""hanoi.py: pieces of a Vietnamese railway town: enamel street plates, roller shutters, slatted windows, iron balconies, silk lanterns, stools, the track and a train that moves.

Wall pieces stand with their back to the plane y = 0, the middle at x = 0 and the front towards +y (like medina.py).
"""
import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import assets as A
import photo as F_
from mdl import Mesh
from medina import face, bar, grain
from venice import panes, shutter, leaf

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COL = {"green": (64, 98, 78), "teal": (62, 108, 112), "brown": (112, 74, 46), "blue": (72, 100, 132), "red": (134, 48, 38), "grey": (124, 126, 122)}


def roller(rgb):
    """Rolled steel shutter, dented and a little rusty."""
    a = np.array(F_.dyed("rusty_painted_metal", rgb, 128, 128, keep=.3, contrast=.8)).astype(float)
    y = np.arange(128)
    a *= (.78 + .3 * np.abs(np.sin(y * math.pi / 8)))[:, None, None]
    a[116:] *= .7
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def iron():
    """Balcony railing with a few bent bars: black iron on nothing."""
    im = Image.new("RGBA", (128, 64), (46, 48, 48, 0))
    d = ImageDraw.Draw(im)
    ink = (52, 56, 54, 255)
    for z, t in ((2, 5), (18, 3), (58, 5)):
        d.line((0, z, 128, z), fill=ink, width=t)
    for x in range(0, 128, 16):
        d.line((x + 2, 0, x + 2, 64), fill=ink, width=3)
        if x // 16 % 2:
            d.arc((x + 2, 22, x + 18, 38), 0, 360, fill=ink, width=2), d.arc((x + 2, 38, x + 18, 54), 0, 360, fill=ink, width=2)
    return im


def silk(rgb):
    a = np.array(F_.dyed("rough_linen", rgb, 64, 64, contrast=.6)).astype(float)
    x = np.arange(64)
    a *= (.86 + .2 * np.cos(x * math.pi / 4) ** 2)[None, :, None] * (1.15 - .3 * np.abs(np.linspace(-1, 1, 64)))[:, None, None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


@lru_cache(None)
def pic(name):
    k, _, c = name.partition("_")
    if k == "roll":
        return roller(COL[c])
    if k == "slat":
        return shutter(COL[c])
    if k == "leaf":
        return leaf(COL[c])
    if k == "glass":
        return panes(2, 3, curtain=int(c) % 2, seed=int(c))
    if k == "silk":
        return silk({"red": (184, 46, 34), "gold": (214, 160, 58), "blue": (62, 104, 146)}[c])
    if k == "tarp":
        return F_.dyed("rough_linen", COL[c], 64, 64, contrast=1.1)
    return {"frame": lambda: F_.dyed("concrete_wall_006", (188, 182, 166), 64, 64, keep=.1), "iron": lambda: F_.dyed("rusty_metal_02", (62, 60, 58), 64, 64, contrast=.7), "rail": iron, "wood": lambda: F_.surface("brown_planks_03", 128, 128, .8, part=(0, 0, .5, .5)),
            "tin": lambda: F_.surface("worn_corrugated_iron", 128, 128, .95), "slab": lambda: F_.surface("concrete_wall_006", 128, 128, .85), "sleeper": lambda: F_.surface("old_planks_02", 128, 64, .62, part=(0, 0, .5, .12)), "shine": lambda: F_.dyed("rusty_metal_02", (148, 140, 132), 32, 32, contrast=.5),
            "redlamp": lambda: Image.new("RGB", (8, 8), (255, 52, 30)), "offlamp": lambda: Image.new("RGB", (8, 8), (66, 20, 18)), "black": lambda: F_.dyed("rusty_metal_02", (34, 34, 36), 32, 32, contrast=.5), "tea": lambda: F_.dyed("rough_linen", (150, 92, 40), 16, 16)}[name]()


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return names[0]


def shopfront(kind="roll", col="green", w=104, h=112):
    """Ground floor of a tube house: a roller shutter or four wooden leaves, in a cement frame."""
    m = Mesh()
    f = use(m, "frame")
    for s in (-1, 1):
        bar(m, f, s * (w / 2 + 3) - 5, 0, 0, s * (w / 2 + 3) + 5, 6, h + 10, "newt")
    bar(m, f, -w / 2 - 8, 0, h, w / 2 + 8, 7, h + 11)
    if kind == "roll":
        face(m, use(m, "roll_" + col), -w / 2, 0, w / 2, h, 1.5, (0, 0, w / 64, h / 64))
        bar(m, use(m, "iron"), -10, 1, 4, 10, 4, 7)
    else:
        face(m, use(m, "leaf_" + col), -w / 2, 0, w / 2, h, 1.5, (0, 0, 2, 1))
    return m


def window(col="green", look=1, w=44, h=76, open_=True):
    """Slatted shutters folded back beside a barred window, or closed."""
    m = Mesh()
    f = use(m, "frame")
    bar(m, f, -w / 2 - 5, 0, -5, w / 2 + 5, 8, 0), bar(m, f, -w / 2 - 4, 0, h, w / 2 + 4, 5, h + 6)
    s = use(m, "slat_" + col)
    if open_:
        face(m, use(m, f"glass_{look}"), -w / 2, 0, w / 2, h, .8)
        for k in (-1, 1):
            a, b = k * w / 2, k * (w / 2 + w * .47)
            bar(m, s, min(a, b), 1, 1, max(a, b), 3.5, h - 1, "newt", 64)
    else:
        for k in (-1, 0):
            face(m, s, k * w / 2 + .5, 0, (k + 1) * w / 2 - .5, h, 2)
    return m


def balcony(w=128, deep=44, h=38, base=8, gap=False):
    """Slab with an iron railing; its floor lies at z = 0. gap: half of the front has rusted away."""
    m = Mesh()
    bar(m, use(m, "slab"), -w / 2, 0, -base, w / 2, deep, 0, "nsewtb")
    k = use(m, "rail")
    u = w / 84
    e = 0 if gap else w / 2
    m.quad(k, (e, deep - 2, h), (-w / 2, deep - 2, h), (-w / 2, deep - 2, 0), (e, deep - 2, 0), (0, 0, u * (.5 if gap else 1), 1), both=True)
    for s in (-1, 1):
        m.quad(k, (s * (w / 2 - 2), 0, h), (s * (w / 2 - 2), deep - 2, h), (s * (w / 2 - 2), deep - 2, 0), (s * (w / 2 - 2), 0, 0), (0, 0, deep / 84, 1), both=True)
    return m


def awning(w=120, deep=56, kind="tin", drop=16):
    m = Mesh()
    k = use(m, kind)
    a, b, c, d = (-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, deep, -drop), (-w / 2, deep, -drop)
    m.quad(k, b, a, d, c, (0, 0, w / 64, deep / 64), both=True)
    if kind != "tin":
        m.quad(k, c, d, (-w / 2, deep, -drop - 9), (w / 2, deep, -drop - 9), (0, 0, w / 64, .15), both=True)
    i = use(m, "iron")
    for s in (-1, 1):
        x = s * (w / 2 - 6)
        m.tube(i, [(x, 0, -34), (x, deep - 6, -drop - 2)], 1, 4)
    return m


def silklamp(col="red", drop=26, lite=False):
    m = Mesh()
    k, i = use(m, "silk_" + col), use(m, "iron")
    m.lathe(k, [(4, 0), (14.5, 9), (14.5, 19), (4, 28)] if lite else [(4, 0), (11, 4), (15, 11), (15, 17), (11, 24), (4, 28)], 7 if lite else 8)
    m.tube(i, [(0, 0, 28), (0, 0, 28 + drop)], .5, 3)
    m.tube(k, [(0, 0, -12), (0, 0, 0)], [2.4, 1], 4)
    return m


def brasslamp():
    """Street lamp: the scanned lantern of the bazaar with fewer triangles, on its arm."""
    import medina as M
    q, m = A.low(M.lantern(0), 200, "brasslamp", 128), Mesh()
    for k, v in q.strips.items():
        m.skin(k, q.skins[k])
        for t in v:
            m.strip(k, [((c[0][0], c[0][1] + 26, c[0][2]), *c[1:4]) for c in t])
    i = use(m, "iron")
    m.tube(i, [(0, 0, -16), (0, 13, 2), (0, 26, 0), (0, 26, -8)], 1.5, 4)
    bar(m, i, -3, 0, -22, 3, 2, 4, "newtb")
    return m


def cable(L, sag=16, n=5):
    """A bundle of wires from (-L/2) to (L/2), hanging."""
    m = Mesh()
    k = use(m, "black")
    for j in range(n):
        r = random.Random(j)
        s, dy, dz = sag * r.uniform(.6, 1.5), r.uniform(-5, 5), r.uniform(-7, 7)
        p = [(-L / 2 + L * t, dy, dz - s * 4 * t * (1 - t)) for t in np.linspace(0, 1, 6)]
        m.tube(k, p, .7, 3)
    return m


def lampstring(L, cols=("red", "gold", "red"), sag=22):
    """Silk lanterns on a wire across the street."""
    m = Mesh()
    p = lambda t: (-L / 2 + L * t, 0, -sag * 4 * t * (1 - t))  # noqa: E731
    m.tube(use(m, "black"), [p(t) for t in np.linspace(0, 1, 7)], .5, 3)
    for i, c in enumerate(cols):
        x, _, z = p((i + 1) / (len(cols) + 1))
        q = silklamp(c, 4, True)
        for k, v in q.strips.items():
            m.skin(k, q.skins[k])
            for s in v:
                m.strip(k, [((a[0][0] + x, a[0][1], a[0][2] + z - 32), *a[1:4]) for a in s])
    return m


def pots():
    """Shelf of herbs under a window."""
    m = Mesh()
    bar(m, use(m, "wood"), -26, 0, 0, 26, 12, 3, "nsewtb")
    m.skin("clay", F_.surface("planter_pot_clay", 32, 32, .9) if (A.STORE / "planter_pot_clay" / "planter_pot_clay_diff_1k.jpg").exists() else F_.dyed("concrete_wall_006", (150, 84, 56), 32, 32))
    from photo import tuft
    m.skin("herb", tuft(3, ("ant1", "per1"), 14, 64, 64))
    for x in (-17, 0, 17):
        m.tube("clay", [(x, 6, 3), (x, 6, 11)], [3.5, 4.8], 6)
        for a in (0, 90):
            r = 8 * np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
            m.card("herb", (x, 6, 18), tuple(r), (0, 0, 8), n=(0, 0, 1))
    return m


def screen(w=100, h=74):
    """Folding screen of dark wood and rice paper."""
    m = Mesh()
    k = use(m, "wood")
    m.skin("paper", F_.dyed("rough_linen", (206, 190, 152), 64, 64, contrast=.5))
    for i in range(3):
        x0, x1 = -w / 2 + i * w / 3, -w / 2 + (i + 1) * w / 3
        y0, y1 = (-5, 5) if i % 2 else (5, -5)
        q = lambda t, z: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z)  # noqa: E731
        for a, b, z0, z1, sk in ((0, 1, 0, 26, k), (.1, .9, 26, h - 5, "paper"), (0, .1, 26, h - 5, k), (.9, 1, 26, h - 5, k), (0, 1, h - 5, h, k)):
            m.quad(sk, q(a, z1), q(b, z1), q(b, z0), q(a, z0), (0, 0, (b - a) * .7, (z1 - z0) / 64), both=True)
    return m


def cage():
    m = A.fit("sk_birdcage", 420, 17, 17, 26, at=(-8.5, -8.5, 0), size=128)
    m.tube(use(m, "iron"), [(0, 0, 26), (0, 0, 58)], .5, 3)
    return m


def lowtable(glasses=3, seed=1):
    """Knee-high table of a street cafe with glasses on it."""
    m = Mesh()
    k = use(m, "wood")
    bar(m, k, -17, -13, 17, 17, 13, 19.5, "nsewtb")
    for x in (-14, 14):
        for y in (-10, 10):
            bar(m, k, x - 1.5, y - 1.5, 0, x + 1.5, y + 1.5, 17, "nsew")
    r = random.Random(seed)
    for _ in range(glasses):
        x, y = r.uniform(-12, 12), r.uniform(-8, 8)
        m.tube(use(m, "tea"), [(x, y, 19.5), (x, y, 25)], [1.7, 2.2], 5)
    return m


def railing(L, h=40):
    m = Mesh()
    m.quad(use(m, "rail"), (L / 2, 0, h), (-L / 2, 0, h), (-L / 2, 0, 0), (L / 2, 0, 0), (0, 0, L / 84, 1), both=True)
    return m


def centred(m):
    """The same with the middle of its box at the origin: a func_train puts the middle on its path."""
    P = np.array([c[0] for v in m.strips.values() for s in v for c in s])
    c = (P.min(0) + P.max(0)) / 2
    for v in m.strips.values():
        for s in v:
            s[:] = [(tuple(np.array(q[0]) - c), *q[1:]) for q in s]
    return m


def rumble(sec=23):
    """A train that comes, passes and goes: one recording tied to itself, swelling and fading."""
    from medina import loop, recorded
    x = loop(recorded("3-136451-A-45", .6), .8)
    x = np.tile(x, int(sec * 22050 / len(x)) + 1)[:int(sec * 22050)]
    t = np.arange(len(x)) / 22050
    e = np.interp(t, (0, 5, 8.5, 11, 17, 20, sec), (0, .12, .55, 1, 1, .35, 0))
    return x / np.percentile(np.abs(x), 99.8) * e * .8


def signal(on=False):
    """Crossing lamp on a pole: two lamps, lit only while a train comes."""
    m = Mesh()
    i = use(m, "iron")
    m.tube(i, [(0, 0, 0), (0, 0, 118)], 2.6, 6)
    bar(m, use(m, "black"), -17, -3, 92, 17, 4, 110, "nsewtb")
    for x in (-8.5, 8.5):
        for y, s in ((4.6, 1), (-3.6, -1)):
            m.fan(use(m, "redlamp" if on else "offlamp"), [(x - 6 * math.cos(t) * s, y, 101 + 6 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], (0, s, 0))
    return m


def stool():
    """The red plastic stool of every pavement: four pierced sides, photographed from the scan, and a seat."""
    m, q = Mesh(), A.fit("sk_redstool", 160, 17, 17, 15, at=(-8.5, -8.5, 0), size=64)
    side, top = A.shot(A.parts(q), (64, 64), 0, 0, keep=False, over=4)[0], A.shot(A.parts(q), (64, 64), 0, 90, keep=False, over=4)[0]
    b, t = m.skin("stoolside", side), m.skin("stooltop", top)
    m.quad(t, (-8.5, -8.5, 14.9), (8.5, -8.5, 14.9), (8.5, 8.5, 14.9), (-8.5, 8.5, 14.9), (0, 0, 1, 1), (0, 0, 1))
    for a in range(4):
        c, s = (1, 0, -1, 0)[a], (0, 1, 0, -1)[a]
        r = lambda x, y, z: (x * c - y * s, x * s + y * c, z)  # noqa: E731
        m.quad(b, r(-8.5, -7.4, 0), r(8.5, -7.4, 0), r(8.5, -7.4, 15), r(-8.5, -7.4, 15), (0, 0, 1, 1), None, True)
    return m


def streettree(seed=1, h=300, blooms=0, far=False):
    """Old tree of a back yard: a leaning trunk that forks, broad green crown, some with red flowers."""
    import shapes as SH
    m, r = Mesh(), random.Random(seed)
    m.skin("bark", F_.surface("bark_platanus", 64, 128, .8))
    c = m.skin(f"leaves{blooms}", F_.kept(f"hanoi_crown{blooms}", lambda: F_.ball(("pac2", "pac4", "per1"), 5 + blooms, 130, (90, 150), (.86, 1, .72), blooms=blooms))())
    top = (r.uniform(-24, 24), r.uniform(-24, 24), h * .55)
    n = 4 if far else 7
    m.tube("bark", [(0, 0, -6), (top[0] * .3, top[1] * .3, h * .28), top], [11, 8.5, 7], n, 1, 110)
    for j in range(3):
        a = j * 2.1 + r.random()
        e = (top[0] + 62 * math.cos(a), top[1] + 62 * math.sin(a), h * r.uniform(.8, .95))
        if not far:
            m.tube("bark", [top, e], [5, 2], 4, 1, 110)
        SH.clump(m, c, e, 92 if far else 80, r, 1 if far else 2, .4, 1.1)
    SH.clump(m, c, (top[0], top[1], h), 96, r, 1 if far else 2, .4, 1.1)
    return m


def track(L=256, gauge=58, step=32):
    """Rails and sleepers along y, 0..L."""
    m = Mesh()
    s, r = use(m, "sleeper"), use(m, "shine")
    for i in range(int(L / step)):
        y = (i + .5) * step
        bar(m, s, -gauge / 2 - 14, y - 6, 0, gauge / 2 + 14, y + 6, 3, "nsewt", 96)
    for x in (-gauge / 2, gauge / 2):
        bar(m, r, x - 2.4, 0, 3, x + 2.4, L, 8, "ewt")
    return m


def recolour(m, f):
    for k, im in list(m.skins.items()):
        a = np.array(im.convert("RGB")).astype(float)
        m.skins[k] = Image.fromarray(np.dstack([f(a).clip(0, 255), np.array(im.convert("RGBA"))[..., 3:]]).astype(np.uint8), "RGBA") if im.mode == "RGBA" else Image.fromarray(f(a).clip(0, 255).astype(np.uint8))
    return m


def _coach(a):
    """The yellow paint of the scan becomes bottle green, everything else stays."""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = np.clip((np.minimum(r, g) - b) / 60, 0, 1)[..., None]
    lum = (r * .4 + g * .5 + b * .1)[..., None] / 150
    return a * (1 - y) + np.array((52, 96, 74.)) * lum * y


def coach(L=342, H=150, n=3200, light=1.5):
    m = A.fit("sk_pcar", n, 116, L, H - 6, turn=0, at=(-58, -L / 2, 6), size=512, light=light)
    recolour(m, _coach)
    k, d = m.skin("coachend", F_.dyed("rusty_painted_metal", (52, 92, 72), 64, 64, keep=.2, contrast=.6)), use(m, "leaf_green")          # the scan is open at its ends: a wall with a door in it
    for s_ in (-1, 1):
        y = s_ * (L / 2 - 9)
        P = [(-49, 26), (49, 26), (49, 106), (36, 124), (0, 131), (-36, 124), (-49, 106)]
        P = [(x, y, z) for x, z in (P[::-1] if s_ > 0 else P)]
        m.fan(k, P, (0, s_, 0))
        a, b = (17, -17) if s_ > 0 else (-17, 17)
        m.quad(d, (a, y + s_, 116), (b, y + s_, 116), (b, y + s_, 30), (a, y + s_, 30), (0, 0, 1, 1))
        bar(m, k, -46, min(y, y + s_ * 7), 20, 46, max(y, y + s_ * 7), 27, "nsewtb")
    return m


def onwheels(m, L=342):
    """The coach with its wheels on: they stand on z = 0."""
    k = use(m, "rail")
    for y in (-L * .36, -L * .24, L * .24, L * .36):
        for s_ in (-1, 1):
            m.tube(k, [(s_ * 34, y, 15), (s_ * 40, y, 15)], 15, 10, 1, 40, k)
        bar(m, k, -34, y - 2.5, 12, 34, y + 2.5, 17, "nstb")
    return m


def rails(L=420, z=5, posts=0):
    """Two rails to stand a coach on, on sleepers; posts: on legs that go so far down, over a pit."""
    m = Mesh()
    k, d = use(m, "rail"), use(m, "wood")
    for s_ in (-1, 1):
        bar(m, k, s_ * 37 - 3, -L / 2, 0 if not posts else -4, s_ * 37 + 3, L / 2, z, "nsewtb")
    if posts:
        for y in np.linspace(-L / 2 + 24, L / 2 - 24, 5):
            for s_ in (-1, 1):
                bar(m, k, s_ * 37 - 4, y - 4, -posts, s_ * 37 + 4, y + 4, -4, "nsew")
    else:
        for y in np.arange(-L / 2 + 14, L / 2, 36):
            bar(m, d, -56, y - 6, 0, 56, y + 6, 2, "nsewt")
    return m


def _engine(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = np.clip((g - np.maximum(r, b)) / 50, 0, 1)[..., None]
    lum = g[..., None] / 170
    a = a * (1 - green) + np.array((44, 92, 116.)) * lum * green
    return a * 1.35


def engine(L=590, H=154, n=3900):
    m = A.fit("sk_chme3", n, 96, L, H, turn=0, at=(-48, -L / 2, 0), size=512)
    return recolour(m, _engine)


def scooter(n=460):
    return A.fit("sk_scooter", n, None, 72, None, turn=0, at=(-15, -36, 0), size=128, pick=1)


# ------------------------------------------------------------ street plates
def plate(top, low="", letter="", arrow=0):
    """White letters on blue enamel. arrow: 1 to the reader's right, -1 left, 2 straight on."""
    W, H = 512, 168
    im, ink = Image.new("RGB", (W, H), (34, 62, 122)), (232, 232, 224)
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W - 7, H - 7), outline=ink, width=4)
    x0, x1 = 24, W - 24
    if arrow:
        c = x1 - 34 if arrow != -1 else x0 + 34
        p = [(-34, -7), (4, -7), (4, -26), (36, 0), (4, 26), (4, 7), (-34, 7)]
        p = [(-a, b) for a, b in p] if arrow == -1 else [(b, -a) for a, b in p] if arrow == 2 else p
        d.polygon([(c + a, H / 2 + b) for a, b in p], fill=ink)
        x0, x1 = (x0, x1 - 80) if arrow != -1 else (x0 + 80, x1)
    if letter:
        c = x0 + 32 if arrow != -1 else x1 - 32
        d.rectangle((c - 32, H / 2 - 34, c + 32, H / 2 + 34), fill=(178, 44, 34))
        d.text((c, H / 2), letter, font=ImageFont.truetype(FONT, 50), fill=ink, anchor="mm")
        x0, x1 = (x0 + 78, x1) if arrow != -1 else (x0, x1 - 78)
    for t, y, size in ((top, 60 if low else H / 2, 50), (low, 120, 34)):
        while t and d.textlength(t, font=ImageFont.truetype(FONT, size)) > x1 - x0:
            size -= 2
        d.text(((x0 + x1) / 2, y), t, font=ImageFont.truetype(FONT, size), fill=ink, anchor="mm")
    return grain(im.resize((256, 84), Image.LANCZOS), "plastered_wall_02", .4)


def signs(rows, wide=84):
    m = Mesh()
    h = wide * 84 / 256
    for i, a in enumerate(rows):
        z = (len(rows) / 2 - i - 1) * (h + 2)
        face(m, m.skin("plate" + "_".join(map(str, a)), plate(*a)), -wide / 2, z, wide / 2, z + h, .8)
    return m


def board(text, sub="", col="red", w=120, h=30):
    """Painted shop board above a door."""
    rgb = {"red": (146, 40, 32), "green": (40, 92, 66), "blue": (42, 74, 124), "yellow": (206, 158, 54)}[col]
    ink = (240, 222, 160) if col != "yellow" else (130, 34, 26)
    W, H = 256, 64
    im = Image.new("RGB", (W * 2, H * 2), rgb)
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, W * 2 - 7, H * 2 - 7), outline=ink, width=3)
    for t, y, s in ((text, 50 if sub else 64, 62), (sub, 100, 28)):
        while t and d.textlength(t, font=ImageFont.truetype(FONT, s)) > W * 2 - 40:
            s -= 2
        d.text((W, y), t, font=ImageFont.truetype(FONT, s), fill=ink, anchor="mm")
    m = Mesh()
    k = m.skin("board" + text.replace(" ", ""), grain(im.resize((W, H), Image.LANCZOS), "weathered_planks", .4))
    face(m, k, -w / 2, 0, w / 2, h, 4)
    bar(m, use(m, "wood"), -w / 2, 0, 0, w / 2, 4, h, "ewtb")
    return m
