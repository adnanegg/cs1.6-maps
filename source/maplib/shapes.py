"""The models themselves: nature, vehicles, animals, furniture. Each function returns a Mesh in units, standing on z = 0."""
import math
import random
from functools import lru_cache
import numpy as np
import skins as K
from mdl import Mesh, unit

TAU = math.tau
UP = (0, 0, 1)


@lru_cache(None)
def pic(name):
    """Every picture is painted once."""
    f, *a = PICS[name]
    return f(*a)


PICS = {"leaves": (lambda: K.foliage(1, n=240, spread=.54),), "leaves2": (lambda: K.foliage(5, ((70, 118, 40), (88, 134, 46), (58, 100, 36), (110, 150, 58)), 230, (26, 38), spread=.54),), "flower": (lambda: K.foliage(9, n=210, spread=.52, flowers=((214, 64, 86), 9)),),
        "frond": (lambda: K.frond(1),), "frondd": (lambda: K.frond(4, (128, 112, 58)),), "fern": (lambda: K.frond(2, (78, 132, 50), n=36, wide=.44, drop=.3),), "banana": (lambda: K.bigleaf(),), "grass": (lambda: K.grass(),), "reed": (lambda: K.grass(3, (112, 126, 56), reed=True),),
        "vine": (lambda: K.creeper(),), "vine2": (lambda: K.creeper(6, (76, 120, 46)),), "bark": (lambda: K.bark(),), "bark2": (lambda: K.bark(5, (116, 100, 80), .15),), "rock": (lambda: K.rockface(),), "mossy": (lambda: K.rockface(4, (112, 112, 98), .62),),
        "wood": (lambda: K.wood(),), "dark": (lambda: K.paint((40, 40, 44)),), "plank1": (lambda: K.wood((132, 96, 60), 1, 3),), "oldwood": (lambda: K.wood((112, 92, 70), 4, 5),), "rings": (lambda: K.rings(),), "rope": (lambda: K.cloth((176, 146, 92), 2, 32, 32),),
        "canvas": (lambda: K.cloth((112, 118, 82), 3),), "canvas2": (lambda: K.cloth((168, 148, 104), 4),), "steel": (lambda: K.paint((150, 154, 160)),), "rust": (lambda: K.paint((134, 96, 72), 3, 128, 128, .5, (.33, .66)),), "white": (lambda: K.paint((232, 232, 226), 1, 64, 64, 0, (), 2),), "rubber": (lambda: K.paint((34, 34, 36)),),
        "glass": (lambda: K.screen(),), "plane": (lambda: K.fuselage(),), "planeb": (lambda: K.paint((58, 92, 150), 6, 128, 128, .3, (.5,)),), "leather": (lambda: K.cloth((96, 60, 38), 7),), "cushion": (lambda: K.cloth((226, 214, 188), 8),), "clay": (lambda: K.paint((176, 100, 62), 2),),
        "caiman": (lambda: K.speckle((84, 90, 54), (44, 50, 30), 2, 64, 64, 90, belly=(188, 178, 122)),), "capy": (lambda: K.speckle((132, 92, 56), (100, 68, 40), 3, 64, 64, 120, (1, 3)),), "fur": (lambda: K.speckle((96, 62, 36), (66, 42, 26), 4, 64, 64, 130, (1, 3)),), "macaw": (lambda: K.feather((206, 44, 36), ((236, 190, 50), (40, 90, 190))),), "macawb": (lambda: K.feather((44, 100, 200), ((40, 90, 190), (240, 190, 50))),),
        "red": (lambda: K.feather((206, 44, 36), ()),), "beak": (lambda: K.paint((60, 56, 54)),), "bfly": (lambda: butterfly(),), "eye": (lambda: K.paint((20, 18, 16), 1, 16, 16),), "lily": (lambda: lily(),), "lamp": (lambda: K.paint((255, 240, 200), 1, 32, 32, 0, (), 1),), "tyre": (lambda: K.paint((40, 40, 42), 3, 64, 64, 0, (.2, .4, .6, .8)),)}


def butterfly():
    img = K.clear(32, 32)
    from PIL import ImageDraw
    d, s = ImageDraw.Draw(img), K.S
    d.ellipse((0, 1 * s, 30 * s, 18 * s), fill=(30, 26, 40, 255)), d.ellipse((3 * s, 3 * s, 27 * s, 16 * s), fill=(60, 140, 236, 255)), d.ellipse((2 * s, 14 * s, 22 * s, 31 * s), fill=(30, 26, 40, 255)), d.ellipse((4 * s, 16 * s, 19 * s, 29 * s), fill=(90, 170, 240, 255))
    return K.done(img)


def lily():
    img = K.clear(128, 128)
    from PIL import ImageDraw
    d, s = ImageDraw.Draw(img), K.S
    for x, y, r, a in ((40, 42, 36, 20), (96, 34, 26, 200), (88, 92, 32, 120), (30, 100, 23, 290)):
        d.pieslice(((x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s), a, a + 330, fill=(70, 128, 58, 255), outline=(46, 88, 40, 255), width=2 * s)
        for i in range(11):
            t = math.radians(a + 15 + i * 30)
            d.line((x * s, y * s, (x + math.cos(t) * r * .85) * s, (y + math.sin(t) * r * .85) * s), fill=(104, 160, 80, 255), width=s)
    for i in range(8):
        K.leaf(d, 92 * s, 88 * s, i * TAU / 8, 15 * s, 8 * s, (240, 200, 214), False)
    d.ellipse((89 * s, 85 * s, 95 * s, 91 * s), fill=(246, 214, 90, 255))
    return K.done(img)


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return names[0]


def sway(deg, ph=0.0, two=.35):
    a = math.radians(deg)
    return lambda t: (0, 0, 0, a * math.sin(TAU * t + ph), a * .8 * math.sin(TAU * t + ph + 1.3) + a * two * math.sin(2 * TAU * t + ph), 0)


# ------------------------------------------------------------------ plants
def clump(m, skin, c, r, rnd, n=3, tilt=.35, squash=.82):
    """Ball of leaves: n crossed cards, all lit as if they were one round thing."""
    c = np.array(c, float)
    a0 = rnd.uniform(0, math.pi)
    for i in range(n):
        a = a0 + math.pi * i / n
        rt = np.array((math.cos(a), math.sin(a), rnd.uniform(-tilt, tilt)))
        up = unit(np.array((rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt), 1)) - 0)
        up = unit(up - rt * (up @ unit(rt)))
        f = np.cross(unit(rt), up)
        for s in (1, -1):
            R, U = unit(rt) * r * s, up * r * squash
            ns = [unit(f * s * .5 + (dx * R + dy * U) / r * .8 + np.array((0, 0, .55))) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            m.quad(skin, c - R - U, c + R - U, c + R + U, c - R + U, (0, 0, 1, 1) if rnd.random() < .5 else (1, 0, 0, 1), ns)


def leafcard(m, skin, base, ang, ln, wd, rise, fall, seg=3, uv=(0, 0, 1, 1), both=True):
    """Bending leaf or frond from `base`: rises, then droops."""
    d, side = np.array((math.cos(ang), math.sin(ang), 0)), np.array((-math.sin(ang), math.cos(ang), 0))
    rows = []
    for i in range(seg + 1):
        t = i / seg
        p = np.array(base, float) + d * ln * (t - .12 * t * t) + np.array((0, 0, rise * t - fall * t * t))
        rows.append([p + side * wd / 2, p - side * wd / 2])
    for i in range(seg):
        a, b, c, e = rows[i][1], rows[i][0], rows[i + 1][0], rows[i + 1][1]
        n = unit(np.cross(b - a, e - a))
        n = n if n[2] > 0 else -n
        v0, v1 = 1 - i / seg, 1 - (i + 1) / seg
        lit = unit(n + (0, 0, .5))
        q = [(a, lit, 1, v0), (b, lit, 0, v0), (e, lit, 1, v1), (c, lit, 0, v1)]
        m.strip(skin, q)
        if both:
            m.strip(skin, [q[1], q[0], q[3], q[2]])


def jungletree(seed=1, h=330, r=30, crown=190, n=14, leaves=3, far=False, last=False):
    """Rain forest giant: buttress roots, bent trunk, branches, a crown of leaf balls and hanging creepers."""
    m, rnd = Mesh(), random.Random(seed)
    use(m, "bark", "leaves", "leaves2", "vine")
    lean = [(rnd.uniform(-14, 14), rnd.uniform(-14, 14)) for _ in range(2)]

    def at(t):
        return np.array((lean[0][0] * math.sin(t * 2.4) * t, lean[0][1] * math.sin(t * 2.9 + .4) * t, h * t))
    ts = (0, 1.0) if last else (0, .09, .32, 1.0) if far else (0, .035, .09, .18, .32, .5, .7, .88, 1.0) if n > 12 else (0, .035, .10, .22, .42, .7, 1.0)
    nroot = rnd.choice((5, 6))
    ph = rnd.uniform(0, 6)
    rows = []
    for t in ts:
        c, base = at(t), r * (1 - .34 * t)
        flare = max(0, 1 - t / .24) ** 2.2
        rows.append([(c[0] + math.cos(a) * q, c[1] + math.sin(a) * q, c[2] - (6 if t == 0 else 0)) for a in np.arange(n) * TAU / n for q in [base * (1 + .05 * math.sin(3 * a + t * 9)) * (1 + flare * (.45 + 1.25 * max(0, math.cos((a * nroot + ph))) ** 1.5))]])
    down = [(x, y, z - 150) for x, y, z in rows[0]]              # on a slope the lower side of the trunk must still end in the ground
    if far or last:
        rows[0] = down
    else:
        rows.insert(0, down)
    m.grid("bark", rows, np.linspace(0, 3, n + 1), [2 * (1 - t) * 1.0 for t in ts] if far or last else [2.6, *(2 * (1 - t) for t in ts)])
    m.frames, m.fps = 40, 7
    top = at(1.0)
    tips = []
    nb = 6
    for i in range(nb):
        a = i * TAU / nb + rnd.uniform(-.3, .3)
        t0 = rnd.uniform(.74, .97)
        p0, ln = at(t0), crown * rnd.uniform(.55, .82)
        p1 = p0 + np.array((math.cos(a) * ln * .5, math.sin(a) * ln * .5, 26 + 20 * rnd.random()))
        p2 = p0 + np.array((math.cos(a + .2) * ln, math.sin(a + .2) * ln, 44 + 34 * rnd.random()))
        if not far:
            m.tube("bark", [p0, p1, p2], (r * .36, r * .24, r * .1), 5 if n > 12 else 4, 1, 160)
        tips += [(p1 + p2) / 2, p2]
    k = [m.joint(f"crown{j}", 0, (0, 0, h * .8), sway(1.1, j * 2.1)) for j in range(3)]
    for i, p in enumerate(tips):
        if last and i % 4 != 3:
            continue
        m.bone = k[i % 3]
        clump(m, ("leaves", "leaves2")[i % 3 == 1], p + np.array((0, 0, 14)), crown * rnd.uniform(.40, .52) * (1.5 if last else 1.12 if far else 1), random.Random(seed * 100 + i), leaves if not far else i % 2 * 2)
    for i in range(3 if last else 6):
        a, q = i * TAU / (3 if last else 6) + .5, crown * rnd.uniform(.1, .5)
        m.bone = k[i % 3]
        clump(m, ("leaves", "leaves2")[i % 2], top + np.array((math.cos(a) * q, math.sin(a) * q, 78 + rnd.uniform(-10, 34))), crown * rnd.uniform(.42, .54) * (1.35 if last else 1), random.Random(seed * 100 + 50 + i), leaves)
    for i in range(0 if far else 4 if n > 12 else 3):
        a, q = rnd.uniform(0, TAU), crown * rnd.uniform(.4, .75)
        c, ln = np.array((math.cos(a) * q, math.sin(a) * q, h + 6)), rnd.uniform(70, 125)
        j = m.joint(f"vine{i}", 0, c, sway(2.4, i * 1.7, .5))
        m.bone = j
        b = rnd.uniform(0, 3)
        for z in (0, math.pi / 2):
            m.card("vine", c - (0, 0, ln * .8), (math.cos(b + z) * 34, math.sin(b + z) * 34, 0), (0, 0, ln), n=(math.cos(a) * .4, math.sin(a) * .4, .8))
    m.bone = 0
    return m


def palmtree(seed=1, h=215, lite=False, far=False, seg=2, root=5):
    m, rnd = Mesh(), random.Random(seed)
    use(m, "bark2", "frond", "frondd", "clay")
    a0, bend = rnd.uniform(0, TAU), rnd.uniform(22, 46)
    path = [(math.cos(a0) * bend * t ** 1.9, math.sin(a0) * bend * t ** 1.9, h * t - (root if t == 0 else 0)) for t in np.linspace(0, 1, 8)]
    m.tube("bark2", path[::3] + path[-1:] if far else path[::2] + path[-1:] if lite else path, [15, 10, 9, 8.4][:len(path[::3]) + 1] if far else [15, 10, 9, 8.4, 9] if lite else [15, 11.5, 10, 9.4, 9, 8.6, 8.4, 10], 3 if far else 6 if lite else 9, 2, 90)
    top = np.array(path[-1])
    m.frames, m.fps = 40, 8
    k = [m.joint(f"fr{i}", 0, top, sway(2.2, i * 1.6)) for i in range(4)]
    for i in range(0 if lite else 5):
        a = i * TAU / 5
        m.ball("clay", *(top + (math.cos(a) * 9, math.sin(a) * 9, -8)), 7, sides=5, rings=3)
    for i in range(8 if far else 11 if lite else 15):
        m.bone = k[i % 4]
        hi = i % 3
        leafcard(m, "frond", top + (0, 0, 2), i * 2.399 + rnd.uniform(-.2, .2), rnd.uniform(108, 132), 48, (46, 78, 104)[hi], (112, 104, 84)[hi], seg if far else 3 if lite else 4)
    m.bone = 0
    for i in range(0 if far else 3 if lite else 4):
        leafcard(m, "frondd", top - (0, 0, 4), i * TAU / 4 + .5, 62, 32, -28, 58, 2 if lite else 3)
    return m


def bananaplant(seed=1, h=120, seg=4, n=9, root=3):
    m, rnd = Mesh(), random.Random(seed)
    use(m, "vine2", "banana", "grass", "bark2")
    m.frames, m.fps = 40, 8
    k = [m.joint(f"l{i}", 0, (0, 0, h * .3), sway(2, i * 2.2)) for i in range(3)]
    m.tube("bark2", [(0, 0, -root), (2, 0, h * .3), (0, 3, h * .55)], (9, 7, 4), 7 if seg > 3 else 4)
    for i in range(n):
        m.bone = k[i % 3]
        leafcard(m, "banana", (0, 0, h * rnd.uniform(.3, .55)), i * 2.4 + rnd.uniform(-.2, .2), rnd.uniform(70, 96), 36, rnd.uniform(60, 92), rnd.uniform(56, 92), seg)
    m.bone = 0
    return m


def fernbed(seed=1, r=52, h=36, flowers=False):
    """Low ferns and grass."""
    m, rnd = Mesh(), random.Random(seed)
    use(m, "fern", "grass")
    for j, (x, y) in enumerate(((0, 0), (r * .8, r * .3), (-r * .4, r * .75))):
        q = 1 if j == 0 else .7
        for i in range(8 if j == 0 else 6):
            leafcard(m, "fern", (x, y, 0), i * TAU / (8 if j == 0 else 6) + rnd.uniform(-.25, .25) + j, r * q * rnd.uniform(.85, 1.15), 22 * q, h * 1.7 * q, h * 1.45 * q, 3)
    for _ in range(3):
        a, q = rnd.uniform(0, TAU), r * rnd.uniform(.5, 1.1)
        clumpgrass(m, "grass", (math.cos(a) * q, math.sin(a) * q), 22, rnd)
    return m


def clumpgrass(m, skin, at, s, rnd):
    b = rnd.uniform(0, 3)
    for z in (0, math.pi / 2):
        m.card(skin, (at[0], at[1], s - 2), (math.cos(b + z) * s, math.sin(b + z) * s, 0), (0, 0, s), n=(0, 0, 1))


def grasspatch(seed=1, r=60, skin="grass", s=20, n=7):
    m, rnd = Mesh(), random.Random(seed)
    use(m, skin)
    for i in range(n):
        a, q = i * 2.4, r * math.sqrt((i + .4) / n)
        clumpgrass(m, skin, (math.cos(a) * q, math.sin(a) * q), s * rnd.uniform(.8, 1.25), rnd)
    return m


def bush(seed=1, r=56, h=76, flowers=False):
    m, rnd = Mesh(), random.Random(seed)
    use(m, "leaves", "leaves2", "flower", "bark", "fern")
    m.frames, m.fps = 40, 7
    k = [m.joint(f"b{i}", 0, (0, 0, 0), sway(1.3, i * 2.5)) for i in range(2)]
    for i in range(3):
        a = i * 2.1
        m.tube("bark", [(0, 0, -2), (math.cos(a) * r * .5, math.sin(a) * r * .5, h * .7)], (4, 2), 4)
    for i in range(6):
        a, q = i * 2.4 + rnd.uniform(-.3, .3), r * (.55 if i else 0)
        m.bone = k[i % 2]
        clump(m, "flower" if flowers and i % 2 else ("leaves", "leaves2")[i % 2], (math.cos(a) * q, math.sin(a) * q, h * (.62 if i == 0 else rnd.uniform(.36, .5))), r * rnd.uniform(.72, .86), rnd, 3, .25)
    m.bone = 0
    for i in range(6):
        leafcard(m, "fern", (0, 0, 0), i * TAU / 6 + rnd.uniform(-.3, .3), r * 1.15, 24, 40, 38, 3)
    return m


def jungleedge(seed=1, ln=512, h=384, crown=True, low=True):
    """Skirt of plants for a wall that runs along x at y = 0 and looks towards +y. Slim at eye level, thick above."""
    m, rnd = Mesh(), random.Random(seed)
    use(m, "leaves", "leaves2", "vine", "vine2", "fern", "grass", "bark", "banana")
    m.frames, m.fps = 40, 6
    k = [m.joint(f"e{i}", 0, (ln * (i / 2 - .5), 0, h), sway(.7, i * 2.1)) for i in range(3)]
    n = max(1, round(ln / 128))

    def face(skin, x, y, z, r, up=.8, lean=.35, sq=.9):
        """Leaf card that hangs in front of the wall, leaning over the path."""
        t = rnd.uniform(-.3, .3)
        R, U = np.array((math.cos(t), math.sin(t) * .5, rnd.uniform(-.15, .15))) * r, np.array((0, lean, 1)) * r * sq
        c = np.array((x, y, z))
        f = np.array((0, 1, up))
        ns = [unit(f + (dx * R + dy * U) / r * .6) for dx, dy in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
        m.quad(skin, c + R - U, c - R - U, c - R + U, c + R + U, (0, 0, 1, 1) if rnd.random() < .5 else (1, 0, 0, 1), ns)
    for i in range(n):
        x0 = -ln / 2 + ln * i / n
        for j in range(2):
            m.bone = k[(i + j) % 3]
            face(("leaves", "leaves2")[(i + j) % 2], x0 + 64 * j + rnd.uniform(10, 60), 26 + rnd.uniform(0, 10), h * rnd.uniform(.46, .60), rnd.uniform(66, 86))
        face("leaves", x0 + rnd.uniform(20, 108), 30, h * rnd.uniform(.72, .82), rnd.uniform(86, 104), 1.0)
        if rnd.random() < .6:
            m.bone = k[i % 3]
            x, q = x0 + rnd.uniform(20, 108), rnd.uniform(70, 104)
            m.card(("vine", "vine2")[i % 2], (x, 16, h * .62), (-34, 0, 0), (0, 6, q), n=(0, .8, .6), both=False)
        if crown:
            for j in range(2):
                m.bone = k[(i + j) % 3]
                clump(m, ("leaves", "leaves2", "leaves")[(i + j + seed) % 3], (x0 + 64 * j + rnd.uniform(0, 64), rnd.uniform(-34, 4), h + rnd.uniform(-10, 56)), rnd.uniform(78, 112), rnd, 2)
            if rnd.random() < .5:
                m.bone = k[i % 3]
                clump(m, "leaves2", (x0 + rnd.uniform(0, 128), -60, h + rnd.uniform(80, 130)), rnd.uniform(90, 120), rnd, 2)
        m.bone = 0
        if low:
            for j in range(2):
                x = x0 + rnd.uniform(0, 128)
                for q in range(4):
                    leafcard(m, "fern", (x, 4, 0), math.pi * (.14 + .24 * q) + rnd.uniform(-.1, .1), rnd.uniform(34, 48), 20, rnd.uniform(44, 60), 46, 2, both=False)
            m.card("grass", (x0 + rnd.uniform(0, 128), 12, 20), (-24, 0, 0), (0, 5, 22), n=(0, .5, 1), both=False)
            if rnd.random() < .45:
                x = x0 + rnd.uniform(20, 108)
                for q in range(3):
                    leafcard(m, "banana", (x, 3, 14), math.pi * (.25 + .25 * q), 48, 30, 96, 66, 3)
    return m


def thicketcap(w, d, h, seed=1):
    """Leaves that hang over a block of jungle (w x d x h, middle at 0, 0)."""
    m, rnd = Mesh(), random.Random(seed)
    use(m, "leaves", "leaves2", "vine", "fern", "grass")
    for side, (ln, off, yaw) in enumerate(((w, d / 2, 0), (w, d / 2, 180), (d, w / 2, 90), (d, w / 2, 270))):
        n = max(1, round(ln / 100))
        with m.at(yaw=yaw):
            for i in range(n):
                x = -ln / 2 + ln * (i + .5) / n + rnd.uniform(-14, 14)
                for z, r in ((h * .52, 62), (h * .86, 72)):
                    R, U = np.array((-r, rnd.uniform(-8, 8), rnd.uniform(-8, 8))), np.array((0, r * .25, r * .85))
                    m.quad(("leaves", "leaves2")[(i + side) % 2], (x, off + 10, z) - R - U, (x, off + 10, z) + R - U, (x, off + 10, z) + R + U, (x, off + 10, z) - R + U, (0, 0, 1, 1), unit((0, 1, .8)))
                for q in range(3):
                    leafcard(m, "fern", (x + rnd.uniform(-20, 20), off, 0), math.pi * (.2 + .3 * q), 40, 20, 50, 44, 2, both=False)
    nx, ny = max(1, round(w / 110)), max(1, round(d / 110))
    for i in range(nx):
        for j in range(ny):
            clump(m, ("leaves", "leaves2")[(i + j) % 2], (-w / 2 + w * (i + .5) / nx, -d / 2 + d * (j + .5) / ny, h + rnd.uniform(4, 26)), rnd.uniform(74, 96), rnd, 3)
    return m


def sprig(m, skin, at, s, rnd):
    """Tuft of three pictures that each show one side: half the work of a cross, and full from everywhere."""
    b = rnd.uniform(0, 3)
    for i in range(3):
        a = b + i * TAU / 3
        r, f = np.array((-math.sin(a), math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        c = np.array((at[0], at[1], s - 2)) + f * s * .22
        m.quad(skin, c - r * s - (0, 0, s), c + r * s - (0, 0, s), c + r * s + (0, 0, s), c - r * s + (0, 0, s), n=(0, 0, 1))


def lilypads(seed=1):
    m, rnd = Mesh(), random.Random(seed)
    use(m, "lily", "reed")
    for i in range(3):
        a = i * 2.3
        with m.at(math.cos(a) * 58 * (i > 0), math.sin(a) * 58 * (i > 0), .8 + .3 * i, yaw=i * 97):
            m.quad("lily", (-44, -44, 0), (44, -44, 0), (44, 44, 0), (-44, 44, 0), both=False)
    return m


# ------------------------------------------------------------------ stone, logs
def softhull(points, c, seed=1, tex="rock", sides=14, rings=8, rough=.05, bottom=-8, power=9):
    """Weathered stone inside the convex hull of `points` (relative to the origin)."""
    from mapkit import hull_faces
    m, rnd = Mesh(), random.Random(seed)
    use(m, tex)
    c = np.array(c, float)
    pl = []
    for n, on in hull_faces(points):
        n = np.array(n, float) / np.linalg.norm(n)
        d = n @ np.array(on[0], float) - n @ c
        if n[2] > -.95:
            pl.append((n, max(d, 1)))
    N, D = np.array([p[0] for p in pl]), np.array([p[1] for p in pl])
    w = [(rnd.uniform(2, 5), rnd.uniform(0, 6), rnd.uniform(2, 5), rnd.uniform(0, 6)) for _ in range(4)]
    rows = []
    for t in np.linspace(.0, 1, rings + 1):
        el = math.pi * (.5 - t) * -1 if False else -math.pi / 2 * .62 + t * math.pi / 2 * 1.62
        row = []
        for a in np.arange(sides) * TAU / sides:
            v = np.array((math.cos(el) * math.cos(a), math.cos(el) * math.sin(a), math.sin(el)))
            q = (np.maximum(0, N @ v / D) ** power).sum() ** (-1 / power)
            q *= 1.03 + rough * sum(math.sin(round(i) * a + j) * math.cos(k * el + o) for i, j, k, o in w) / 2
            p = c + v * q
            row.append((p[0], p[1], max(p[2], bottom)))
        rows.append(row)
    m.grid(tex, rows, np.linspace(0, 4, sides + 1))
    return m


def logpile(ln=160, seed=1, spots=((-46, 0), (0, 0), (46, 0), (-23, 40), (23, 40), (0, 80)), r=24):
    """Logs along x."""
    m, rnd = Mesh(), random.Random(seed)
    use(m, "bark", "rings", "fern")
    for o, h in spots:
        e, q = rnd.uniform(-8, 8), r * rnd.uniform(.94, 1.03)
        m.tube("bark", [(-ln / 2 + e, o, r - 1 + h), (-ln / 6, o + rnd.uniform(-2, 2), r - 1 + h), (ln / 6, o + rnd.uniform(-2, 2), r - 1 + h), (ln / 2 + e, o, r - 1 + h)], (q, q, q * .97, q * .95), 8, 2, 110, "rings")
        if rnd.random() < .5:
            x = rnd.uniform(-.3, .3) * ln
            m.tube("bark", [(x, o, h + r * 1.6), (x + 5, o + 2, h + r * 2.4)], (5, 4), 5, 1, None, "rings")
    return m


def boards(seed=1):
    m, rnd = Mesh(), random.Random(seed)
    use(m, "plank1")
    for i in range(4):
        for j in range(3):
            with m.at(rnd.uniform(-7, 7), -20 + 20 * j + rnd.uniform(-1, 1), 11 * i, yaw=rnd.uniform(-4, 4)):
                m.board("plank1", -76, -9, 0, 76, 9, 8, scale=152)
    return m


# ------------------------------------------------------------------ man-made
def wheel(m, x, y, z, r, w):
    """Wheel with its axle along y."""
    use(m, "tyre", "steel", "dark")
    n = 14
    for s, q in ((1, y + w / 2), (-1, y - w / 2)):
        def circle(rad, off):
            return [(x + rad * math.cos(a), q + off * s, z + rad * math.sin(a)) for a in np.arange(n) * TAU / n][::-s]
        m.grid("tyre", [circle(r * .93, 0), circle(r * .62, 0)], flip=False)
        m.grid("dark", [circle(r * .62, 0), circle(r * .56, -w * .22)])
        m.fan("steel", circle(r * .56, -w * .22), (0, s, 0))
        m.fan("dark", circle(r * .16, 0), (0, s, 0))
    rows = [[(x + rad * math.cos(a), y + o, z + rad * math.sin(a)) for a in np.arange(n) * TAU / n] for rad, o in ((r * .93, w / 2), (r, w * .3), (r, -w * .3), (r * .93, -w / 2))]
    m.grid("tyre", rows, np.linspace(0, 4, n + 1))


def truck(col="green"):
    """Old army lorry, 300 long, nose towards +x, middle at 0, 0."""
    m = Mesh()
    rgb = {"green": (86, 98, 62), "blue": (56, 88, 130), "red": (150, 52, 42)}[col]
    m.skin("body", K.paint(rgb, 2, 128, 64, .22))
    use(m, "canvas", "dark", "glass", "wood", "steel", "lamp", "rubber")
    m.board("dark", -150, -20, 26, 146, 20, 38)                            # frame
    m.board("wood", -152, -47, 38, 56, 47, 46, scale=100)
    for s in (-1, 1):
        a, b = sorted((44 * s, 47 * s))
        m.board("wood", -152, a, 46, 56, b, 74, scale=100)
        for i in range(4):
            m.board("body", -150 + 66 * i, min(47 * s, 50 * s), 40, -144 + 66 * i, max(47 * s, 50 * s), 76)
    n, rows = 12, []
    for i, x in enumerate(np.linspace(-150, 54, 9)):                       # canvas over hoops
        sag = 0 if i % 2 == 0 else 2.6
        ring = [(x, 47, 72)] + [(x, 47 * math.cos(a) ** .55 if math.cos(a) > 0 else -47 * abs(math.cos(a)) ** .55, 100 + (38 - sag) * math.sin(a)) for a in np.linspace(.06, math.pi - .06, n)] + [(x, -47, 72)]
        rows.append(ring)
    m.grid("canvas", rows[::-1], np.linspace(0, 2, n + 2), np.linspace(0, 4, 9), closed=False, both=True)
    m.fan("canvas", rows[0][::-1], (-1, 0, 0)), m.fan("canvas", rows[-1], (1, 0, 0))
    prof = [(62, 36), (62, 108), (68, 114), (100, 112), (112, 80), (146, 72), (151, 64), (151, 36)]     # cab and bonnet from the side
    ins = [0, 0, 5, 5, 0, 2, 0, 0]
    L = [(x, 44 - i, z) for (x, z), i in zip(prof, ins)]
    R = [(x, -(44 - i), z) for (x, z), i in zip(prof, ins)]
    for i in range(1, len(prof)):
        m.quad("body", R[i], L[i], L[i - 1], R[i - 1]) if False else m.quad("body", L[i - 1], R[i - 1], R[i], L[i], n=None) if False else _skinquad(m, "body", L[i - 1], R[i - 1], R[i], L[i], (100, 0, 70))
    m.fan("body", [L[k] for k in (0, 1, 2, 3, 4)], (0, 1, 0)), m.fan("body", [L[k] for k in (0, 4, 5, 6, 7)], (0, 1, 0))
    m.fan("body", [R[k] for k in (4, 3, 2, 1, 0)], (0, -1, 0)), m.fan("body", [R[k] for k in (7, 6, 5, 4, 0)], (0, -1, 0))
    _skinquad(m, "glass", (102.6, 36, 108), (102.6, -36, 108), (113.2, -39, 82), (113.2, 39, 82), (0, 0, 70), push=.8)
    for s in (-1, 1):
        _skinquad(m, "glass", (70, 44.6 * s, 82), (107, 44.6 * s, 82), (99, 42.4 * s, 106), (70, 42.4 * s, 106), (88, 0, 90))
        m.tube("body", [(94 + 26 * math.cos(a), 0, 27 + 26 * math.sin(a)) for a in np.linspace(0, math.pi, 8)] if False else [(121 + 25 * math.cos(a), 40 * s, 24 + 25 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 8)], 7, 6)
        m.ball("lamp", 151, 32 * s, 54, 3, 7, 7, 8, 4)
        m.tube("dark", [(106, 45 * s, 92), (112, 55 * s, 94)], 1.2, 4), m.board("dark", 111, min(52 * s, 60 * s), 86, 113, max(52 * s, 60 * s), 102)
        for x in (-112, -66, 121):
            wheel(m, x, 38 * s, 21, 21, 15)
    for i in range(7):
        m.board("dark", 151, -21 + i * 6, 44, 152.6, -18 + i * 6, 64)
    m.tube("steel", [(156, -46, 34), (157, 0, 34), (156, 46, 34)], 4, 6, 1, None, "steel")
    return m


def _skinquad(m, skin, a, b, c, d, inside, push=0.0):
    """Quad that always faces away from `inside`."""
    a, b, c, d = (np.array(p, float) for p in (a, b, c, d))
    f = np.cross(b - a, d - a)
    if f @ ((a + b + c + d) / 4 - np.array(inside, float)) < 0:
        a, b, c, d = b, a, d, c
        f = -f
    o = unit(f) * push
    m.quad(skin, a + o, b + o, c + o, d + o)


def tent(col="canvas", ln=160, w=140, h=110):
    m = Mesh()
    use(m, col, "plank1", "rope", "dark")
    n = 9
    rows = []
    for i, x in enumerate(np.linspace(-ln / 2, ln / 2, 7)):
        s = 1 - .055 * math.sin(math.pi * i / 6)
        rows.append([(x, w / 2 * (1 - t) * (1 if t in (0, 1) else 1 - .10 * math.sin(math.pi * t)), h * t * s) for t in np.linspace(0, 1, 5)] + [(x, -w / 2 * t * (1 if t in (0, 1) else 1 - .10 * math.sin(math.pi * t)), h * (1 - t) * s) for t in np.linspace(.25, 1, 4)])
    m.grid(col, rows[::-1], np.linspace(0, 2, n), np.linspace(0, 2, 7), closed=False, both=True)
    for s in (-1, 1):
        x = s * ln / 2
        for a, b in ((1, .1), (-1, .1)):                                    # flaps, one of them folded open
            fold = 24 if a > 0 else 4
            p = [(x + s * 1, a * w / 2, 0), (x + s * fold, a * w * .13, 0), (x + s * 1, 0, h - 2)]
            m.tri(col, *p, both=True)
        m.tri("dark", (x - s * 3, w * .4, 0), (x - s * 3, -w * .4, 0), (x - s * 3, 0, h * .84), both=True)
        m.tube("plank1", [(x + s * 3, 0, 0), (x + s * 3, 0, h + 12)], 2.4, 6)
        m.tube("rope", [(x + s * 3, 0, h + 8), (x + s * 52, 0, 0)], .8, 4)
        for y in (-1, 1):
            m.tube("rope", [(x * .6, y * w * .27, h * .46), (x * .7, y * (w / 2 + 26), 0)], .8, 4)
            m.tube("plank1", [(x * .7, y * (w / 2 + 25), -2), (x * .7, y * (w / 2 + 29), 9)], 1.6, 5)
    return m


def canoe(col=(70, 110, 150), ln=220, up=False):
    """Wooden river boat; `up` lays it keel up."""
    m = Mesh()
    m.skin("hull", K.wood(col, 5, 4, 128, 128, False))
    use(m, "oldwood", "plank1")
    n, rows, inner = 7, [], []
    for t in np.linspace(-1, 1, 9):
        w, rise = 38 * (1 - abs(t) ** 2.6) + .6, 15 * abs(t) ** 3
        x = t * ln / 2
        rows.append([(x, w * math.sin(a) * (1 if abs(a) > 1 else 1), 31 + rise - (30 + rise * .4) * math.cos(a) ** .8) for a in np.linspace(-math.pi / 2, math.pi / 2, n)])
        inner.append([(x * .97, y * .93, z + 2.4 if abs(y) < w * .98 else z) for _, y, z in rows[-1]])
    if up:
        with m.at(0, 0, 45, roll=180):
            _boat(m, rows, inner, ln)
    else:
        _boat(m, rows, inner, ln)
    return m


def _boat(m, rows, inner, ln):
    m.grid("hull", rows, np.linspace(0, 1, 7), np.linspace(0, 3, 9), closed=False, flip=False)
    m.grid("oldwood", inner, np.linspace(0, 1, 7), np.linspace(0, 3, 9), closed=False, flip=True)
    for s in (0, -1):
        m.tube("plank1", [r[s] for r in rows], 2, 4, 1, 60)
    for x in (-.45, 0, .42):
        w = 38 * (1 - abs(2 * x) ** 2.6) * .95
        m.board("plank1", x * ln - 6, -w, 22, x * ln + 6, w, 25, scale=80)


def drumset(spots, seed=0):
    """Oil drums with ribs and a rim."""
    m = Mesh()
    cols = ((168, 52, 42), (52, 88, 148), (74, 104, 66), (206, 164, 48))
    use(m, "dark", "steel")
    for i, (x, y, lying) in enumerate(spots):
        k = m.skin(f"drum{(i + seed) % 4}", K.paint(cols[(i + seed) % 4], i + 1, 128, 128, .28, (.33, .66)))
        prof = [(23.4, 0), (23.2, 20), (24.4, 21.5), (23.2, 23), (23.2, 43), (24.4, 44.5), (23.2, 46), (23.4, 66)]
        ctx = m.at(x, y, 24, pitch=90) if lying else m.at(x, y, 0, yaw=i * 50)
        with ctx:
            if lying:
                prof = [(r, z - 33) for r, z in prof]
            m.lathe(k, prof, 12, 2, np.linspace(1, 0, len(prof)))
            ztop = prof[-1][1]
            top = [(math.cos(a), math.sin(a)) for a in np.arange(12) * TAU / 12]
            m.grid(k, [[(22.6 * c, 22.6 * s, ztop) for c, s in top], [(21, 0, 0)] * 0 or [(21 * c, 21 * s, ztop - 2) for c, s in top]])
            m.fan(k, [(21 * c, 21 * s, ztop - 2) for c, s in top], (0, 0, 1))
            if lying:
                m.fan(k, [(22.6 * c, 22.6 * s, prof[0][1]) for c, s in top][::-1], (0, 0, -1))
            m.lathe("steel", [(3, ztop - 2), (3, ztop), (0, ztop)], 6) if True else None
    return m


def silo(r=62, h=170):
    m = Mesh()
    use(m, "rust", "steel", "dark")
    prof = [(r, -2)] + [p for i in range(1, 5) for p in ((r, h * i / 5 - 2), (r + 2, h * i / 5), (r, h * i / 5 + 2))] + [(r, h), (r + 4, h + 1), (r * .55, h + 26), (r * .2, h + 38), (0, h + 40)]
    m.lathe("rust", prof, 20, 4, [1 - z / (h * .5) for _, z in prof])
    for s in (-7, 7):
        m.tube("steel", [(r + 5, s, 0), (r + 5, s, h + 8), (r - 14, s, h + 16)], 1.3, 5)
    for z in range(12, h, 16):
        m.tube("steel", [(r + 5, -7, z), (r + 5, 7, z)], 1, 4)
    m.tube("dark", [(0, 0, h + 36), (0, 0, h + 52)], 7, 8, 1, None, "dark")
    return m


def lodgehut(w, d, h=150, rise=60, walls=True):
    """Reed hut: posts, woven walls and a shaggy roof. The ridge runs along the longer side (x)."""
    m, rnd = Mesh(), random.Random(3)
    use(m, "wood", "plank1", "bark2", "frondd")
    m.skin("straw", K.wood((186, 156, 92), 8, 3, 128, 128, False))
    use(m, "oldwood")
    if walls:
        m.board("oldwood", -w / 2, -d / 2, 0, w / 2, d / 2, h, "nsew", 128)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.tube("bark2", [(sx * w / 2, sy * d / 2, -2), (sx * w / 2, sy * d / 2, h)], 6, 7, 1, 90)
        m.tri("oldwood", (sx * w / 2, -sx * -d / 2, h), (sx * w / 2, -sx * d / 2, h), (sx * w / 2, 0, h + rise), both=True)
    e = 20
    for s in (-1, 1):
        for i in range(3):
            t0, t1 = i / 3, (i + 1.25) / 3
            y0, y1 = s * (d / 2 + e) * (1 - t0), s * (d / 2 + e) * max(0, 1 - t1)
            z0, z1 = h - 14 + (rise + 20) * t0 + 5, h - 14 + (rise + 20) * min(1, t1) + 1
            _skinquad(m, "straw", (-w / 2 - e, y0, z0), (w / 2 + e, y0, z0), (w / 2 + e, y1, z1), (-w / 2 - e, y1, z1), (0, 0, 0))
        n = max(3, int(w / 34))
        for i in range(n):
            leafcard(m, "frondd", (-w / 2 + w * (i + .5) / n, s * d * .3, h + rise * .45), s * math.pi / 2 + rnd.uniform(-.2, .2), d * .3 + 32, 40, -8, 34, 2)
        _skinquad(m, "oldwood", (-w / 2 - e, s * (d / 2 + e), h - 9), (w / 2 + e, s * (d / 2 + e), h - 9), (w / 2 + e, 0, h + rise + 4), (-w / 2 - e, 0, h + rise + 4), (0, 0, h + rise + 100))
    m.tube("bark2", [(-w / 2 - e - 6, 0, h + rise + 7), (w / 2 + e + 6, 0, h + rise + 7)], 5, 7, 1, 90)
    if walls:
        m.board("plank1", -22, d / 2, 0, 22, d / 2 + 3, 100, scale=100)
    return m


def tilted(m, pitch=0, roll=0, yaw=0):
    """The whole mesh turned."""
    from mdl import turn
    R = turn(yaw) @ turn(pitch, "y") @ turn(roll, "x")
    for v in m.strips.values():
        for st in v:
            for i, (p, n, *rest) in enumerate(st):
                st[i] = (tuple(R @ np.array(p, float)), tuple(R @ np.array(n, float)), *rest)
    return m


def fallen(ln=1040, r=54):
    """Dead giant across the river, along x, with torn roots at one end and moss on its back."""
    m, rnd = Mesh(), random.Random(12)
    use(m, "bark", "rings", "fern", "leaves", "vine")
    xs = np.linspace(-ln / 2, ln / 2, 12)
    m.tube("bark", [(x, 5 * math.sin(i * 1.7), 3 * math.sin(i * 2.3)) for i, x in enumerate(xs)], [r * (1.03 - .10 * i / 11) for i in range(12)], 14, 3, 200, "rings")
    for i in range(11):
        a, q = i * TAU / 11 + rnd.uniform(-.2, .2), rnd.uniform(80, 130)
        d = np.array((-.45, math.cos(a), math.sin(a)))
        b = np.array((-ln / 2 + 24, 0, 0)) + d * (r * .7)
        m.tube("bark", [b, b + d * q * .6 + (0, 0, 6), b + d * q + (-14, 0, -8)], (15, 8, 2.5), 6, 1, 90)
    for i in range(26):
        x, s = rnd.uniform(-.46, .46) * ln, rnd.choice((-1, 1))
        leafcard(m, "fern", (x, s * r * .8, r * .55), s * math.pi / 2 + rnd.uniform(-.7, .7), rnd.uniform(34, 50), 20, 22, 44, 3)
    for i in range(9):
        x, s = rnd.uniform(-.4, .4) * ln, rnd.choice((-1, 1))
        m.card("vine", (x, s * r * .97, -r * .7), (24, 0, 0), (0, 0, 60), n=(0, s, .5))
    return m


def bridgeside(ln=720, h=40, n=10, sag=9, dip=0):
    """One side of the hanging bridge along x: thick posts, sagging hand rope, droppers and a net."""
    m = Mesh()
    use(m, "bark2", "rope", "fern")
    xs = np.linspace(-ln / 2, ln / 2, n)
    hand, foot = [], []
    for i, x in enumerate(xs):
        m.tube("bark2", [(x, 0, -14), (x + 1, 0, h + (16 if i in (0, n - 1) else 5))], 4.4 if i in (0, n - 1) else 2.6, 6)
        hand.append((x, 0, h + 2)), foot.append((x, 0, 16))
        if i < n - 1:
            mid = (x + xs[i + 1]) / 2
            hand.append((mid, 0, h + 2 - sag)), foot.append((mid, 0, 13))
            m.tube("rope", [(mid, 0, h - 7), (mid, 0, -6)], .7, 4)
            for a, b in (((x, 0, h), (mid, 0, -4)), ((xs[i + 1], 0, h), (mid, 0, -4))):
                m.tube("rope", [a, b], .6, 4)
    m.tube("rope", hand, 2, 6, 1, 20), m.tube("rope", foot, 1.2, 5, 1, 20)
    if dip:                                                 # the whole side hangs through
        for v in m.strips.values():
            for st in v:
                for i, (p, *rest) in enumerate(st):
                    st[i] = ((p[0], p[1], p[2] - dip * max(0, 1 - (2 * p[0] / ln) ** 2)), *rest)
    return m


def fuselage(ln, r=84, gaps=(), nose=False, tail=False):
    """Hull of the crashed plane along x, open below: from the floor over the top. gaps: (x0, x1, side) torn holes."""
    m, rnd = Mesh(), random.Random(8)
    use(m, "plane", "planeb", "dark", "glass", "steel")
    zc = 46
    angs = np.linspace(-.58, math.pi + .58, 21)
    step = 34
    n = round(ln / step)
    xs = np.linspace(-ln / 2, ln / 2, n + 1)

    def ring(x, q=0.0, k=1.0, dz=0):
        return [(x, (r - q) * k * math.cos(a), zc + dz + (r - q) * k * math.sin(a)) for a in angs]

    def torn(x, a):
        s = 1 if math.cos(a) > 0 else -1
        return any(g[0] < x < g[1] and g[2] == s and math.sin(a) < .56 for g in gaps)
    for i in range(n):
        x0, x1 = xs[i], xs[i + 1]
        A, B, Ai, Bi = ring(x0), ring(x1), ring(x0, 4), ring(x1, 4)
        for j in range(len(angs) - 1):
            am, xm = (angs[j] + angs[j + 1]) / 2, (x0 + x1) / 2
            if torn(xm, am):
                continue
            band = abs(math.sin(am) - .30) < .10
            win = .36 < math.sin(am) < .60 and i % 2 == 0
            skin = "planeb" if band else "plane"
            u0, u1, v0, v1 = j / 20, (j + 1) / 20, (i % 8) / 8, (i % 8 + 1) / 8
            nn = [(0, math.cos(a), math.sin(a)) for a in (angs[j], angs[j + 1], angs[j + 1], angs[j])]
            m.strip(skin, [(B[j], nn[0], u0, v1), (A[j], nn[0], u0, v0), (B[j + 1], nn[1], u1, v1), (A[j + 1], nn[1], u1, v0)])
            m.strip("steel", [(Ai[j], [-c for c in nn[0]], 0, 0), (Bi[j], [-c for c in nn[0]], 0, 1), (Ai[j + 1], [-c for c in nn[1]], 1, 0), (Bi[j + 1], [-c for c in nn[1]], 1, 1)])
            if win:
                for q, s in ((1.0, 1), (-5.0, -1)):
                    p = [np.array((x, (r + q) * math.cos(a), zc + (r + q) * math.sin(a))) for x, a in ((xm - 8, angs[j] + .02), (xm + 8, angs[j] + .02), (xm + 8, angs[j + 1] - .02), (xm - 8, angs[j + 1] - .02))]
                    _skinquad(m, "glass", *p, (xm, 0, zc) if s > 0 else (xm, 3 * p[0][1], 3 * p[0][2]))
        if i % 2 == 0:                                                       # ribs inside
            for a0, a1 in zip(range(0, 20, 2), range(2, 21, 2)):
                if not torn(x0 + 1, (angs[a0] + angs[a1]) / 2):
                    m.tube("dark", [(x0 + 2, (r - 6) * math.cos(angs[a]), zc + (r - 6) * math.sin(angs[a])) for a in (a0, a1)], 2, 4)
    for x in (xs[0], xs[-1]):                                                # thick torn rims
        A, B = ring(x), ring(x, 4)
        s = 1 if x > 0 else -1
        for j in range(20):
            if not torn(x - s, (angs[j] + angs[j + 1]) / 2):
                _skinquad(m, "steel", A[j], A[j + 1], B[j + 1], B[j], (0, 0, zc))
                if j % 2:
                    c = math.cos(angs[j]), math.sin(angs[j])
                    m.tri("plane", A[j - 1], A[j], (x + s * rnd.uniform(10, 26), c[0] * r * .97, zc + c[1] * r * .97), both=True)
    return m


def planenose(r=84):
    """Cockpit, half in the mud, looking towards +x."""
    m = Mesh()
    use(m, "plane", "planeb", "glass", "dark", "steel")
    rows, vs = [], np.linspace(0, 1, 8)
    for t in vs:
        q = r * math.sqrt(max(0.0, 1 - t ** 2.2)) + .5
        rows.append([(t * 132, q * math.cos(a), 46 - 26 * t + q * math.sin(a) * (1 - .12 * t)) for a in np.arange(18) * TAU / 18])
    m.grid("plane", [list(r_) for r_ in rows], np.linspace(0, 1, 19), np.linspace(0, .6, 8))
    for i in range(4):
        a0, a1 = math.pi / 2 - .62 + i * .31 + .02, math.pi / 2 - .62 + (i + 1) * .31 - .02

        def p(t, a):
            q = r * math.sqrt(1 - t ** 2.2) + 1.6
            return (t * 132 + 1, q * math.cos(a), 46 - 26 * t + q * math.sin(a) * (1 - .12 * t))
        _skinquad(m, "glass", p(.58, a0), p(.58, a1), p(.80, a1), p(.80, a0), (30, 0, 30))
    return m


def planewing(ln=330, root=120, tip=54, engine=True):
    """Wing along +y with an engine and a bent propeller."""
    m = Mesh()
    use(m, "plane", "planeb", "dark", "steel")
    rows = []
    for t in np.linspace(0, 1, 6):
        c = root + (tip - root) * t
        th = c * .13
        rows.append([(c * (.5 - x) + 12 * t, ln * t, 10 * t + th * s * (4 * (x * (1 - x)) ** .7 + .02)) for x, s in ((0, 0), (.12, 1), (.35, 1), (.7, .7), (1, 0), (.7, -.4), (.35, -.6), (.12, -.7))])
    m.grid("plane", [r_[::1] for r_ in rows], np.linspace(0, 2, 9), np.linspace(0, 2, 6), flip=True)
    m.fan("planeb", rows[-1][::-1], (0, 1, 0)), m.fan("dark", rows[0], (0, -1, 0))
    if engine:
        y = ln * .42
        rows2 = [[(x, y + q * math.cos(a), 2 + q * math.sin(a)) for a in np.arange(12) * TAU / 12] for x, q in ((-46, 5), (-20, 19), (34, 24), (72, 25), (84, 19))]
        m.grid("planeb", rows2, np.linspace(0, 2, 13)), m.fan("dark", rows2[-1], (1, 0, 0))
        m.tube("steel", [(82, y, 2), (98, y, 2)], (8, 2), 8, 1, None, "steel")
        for i in range(3):
            a = i * TAU / 3 + .4
            d = np.array((0, math.cos(a), math.sin(a)))
            s = np.array((0, -math.sin(a), math.cos(a)))
            c0, c1, c2 = np.array((90, y, 2)) + d * 6, np.array((91, y, 2)) + d * 34, np.array((91 - (22 if i == 1 else 4), y, 2)) + d * 58
            for p, q in ((c0, c1), (c1, c2)):
                m.quad("steel", p - s * 5, p + s * 5, q + s * 5, q - s * 5, both=True)
    return m


def planetail(h=210):
    """Tail fin standing in the river bank, along x."""
    m = Mesh()
    use(m, "plane", "planeb", "dark")

    def slab(skin, pts, t):
        a = [(x, t, z) for x, z in pts]
        b = [(x, -t, z) for x, z in pts]
        m.fan(skin, a[::-1], (0, 1, 0)), m.fan(skin, b, (0, -1, 0))
        for i in range(len(pts)):
            _skinquad(m, skin, a[i - 1], a[i], b[i], b[i - 1], (np.mean([p[0] for p in pts]), 0, np.mean([p[1] for p in pts])))
    slab("planeb", [(-160, -20), (150, -20), (110, 40), (62, h), (-14, h), (-60, 60)], 7)
    slab("plane", [(-60, 60), (110, 40), (62, h), (-14, h)], 7.6)
    slab("planeb", [(28, h * .62), (87, h * .62), (74, h * .82), (10, h * .82)], 8.2)
    for s in (-1, 1):
        with m.at(20, 7 * s, 58, roll=8 * s):
            _skinquad(m, "plane", (-40, 0, 5), (60, 0, 5), (44, 112 * s, 3), (0, 112 * s, 3), (0, 0, -50)), _skinquad(m, "plane", (-40, 0, -5), (60, 0, -5), (44, 112 * s, -1), (0, 112 * s, -1), (0, 0, 50))
            _skinquad(m, "planeb", (-40, 0, -5), (-40, 0, 5), (0, 112 * s, 3), (0, 112 * s, -1), (60, 0, 0)), _skinquad(m, "planeb", (60, 0, -5), (60, 0, 5), (44, 112 * s, 3), (44, 112 * s, -1), (-60, 0, 0))
    m.tube("plane", [(-190, 0, -30), (-60, 0, 4), (150, 0, 10)], (52, 40, 20), 12, 2, 128, "dark")
    return m


# ------------------------------------------------------------------ animals: loops of a few seconds
def body(m, skin, spine, sides=9, squash=1.0, wrap=1):
    """Animal body: spine = [(x, y, z, width, height, bone)], skin seam below."""
    P = np.array([s[:3] for s in spine], float)
    rows = []
    for i, s in enumerate(spine):
        rows.append(([(s[0], s[1] + s[3] * math.sin(a) * -1, s[2] - s[4] * math.cos(a)) for a in np.arange(sides) * TAU / sides], s[5]))
    vs = np.linspace(0, 1, sides + 1)
    pts = np.array([r[0] for r in rows])
    old = m.bone
    before = {k: len(v) for k, v in m.strips.items()}
    us = [1 - abs(2 * v - 1) for v in vs]
    k = len(pts) // 2                                                          # a spine may run either way: the skin must face outwards
    out = np.cross(pts[k][1] - pts[k][0], pts[k][0] - pts[k - 1][0]) @ ((pts[k][0] + pts[k][1]) / 2 - pts[k].mean(0))
    m.grid(skin, pts, None, None, flip=bool(out < 0))
    new = m.strips[skin][before.get(skin, 0):]
    look = {tuple(np.round(m.off + m.mat @ np.array(p), 3)): b for r in rows for p in r[0] for b in (r[1],)}
    for st in new:
        for i, (p, n, u, v, b) in enumerate(st):
            q = u if u <= 1 else 2 - u
            st[i] = (p, n, v, abs(2 * q - 1), look[tuple(np.round(p, 3))])
    m.bone = old


def caiman(ln=170):
    m = Mesh()
    use(m, "caiman", "eye", "cushion")
    m.frames, m.fps = 60, 12
    a = lambda k, ph, z=0: lambda t: (0, 0, 0, 0, 0, math.radians(k) * math.sin(TAU * t + ph))
    s = ln / 170
    t1 = m.joint("tail1", 0, (-30 * s, 0, 8), a(9, 0))
    t2 = m.joint("tail2", t1, (-56 * s, 0, 7), a(13, -1))
    t3 = m.joint("tail3", t2, (-82 * s, 0, 6), a(16, -2))
    hd = m.joint("head", 0, (34 * s, 0, 9), lambda t: (0, 0, 0, 0, 0, math.radians(5) * math.sin(TAU * t)))
    jw = m.joint("jaw", hd, (42 * s, 0, 9), lambda t: (0, 0, 0, 0, math.radians(-17) * max(0, math.sin(TAU * t - .6)) ** 3, 0))
    body(m, "caiman", [(-108 * s, 0, 6, .5, 1.5, t3), (-82 * s, 0, 7, 3, 5, t3), (-56 * s, 0, 8, 6, 7, t2), (-32 * s, 0, 9, 11, 9, t1), (-14 * s, 0, 10, 16, 11, 0), (10 * s, 0, 10, 16, 11, 0), (28 * s, 0, 10, 10, 9, 0), (36 * s, 0, 9, 9, 7, hd)], 10)
    body(m, "caiman", [(32 * s, 0, 8, 8, 4, hd), (46 * s, 0, 7, 9, 3, hd), (64 * s, 0, 6, 6, 2, hd), (77 * s, 0, 6, 4, 1.6, hd), (79 * s, 0, 6, .4, .4, hd)], 8)
    body(m, "caiman", [(32 * s, 0, 12, 8, 5, jw), (44 * s, 0, 12, 9.4, 5, jw), (52 * s, 0, 11, 7, 3.2, jw), (66 * s, 0, 10, 5.6, 2.6, jw), (78 * s, 0, 10, 4.4, 2.6, jw), (80 * s, 0, 10, .4, .4, jw)], 8)
    m.bone = jw
    for y in (-1, 1):
        m.ball("caiman", 45 * s, 5.5 * y, 16.5, 3, sides=6, rings=4), m.ball("eye", 46.5 * s, 7 * y, 17, 1.7, sides=5, rings=3)
        for i in range(6):
            m.tri("cushion", (52 * s + i * 5, 6 * y - i * .5 * y, 9), (55 * s + i * 5, 6 * y - i * .5 * y, 9), (53.5 * s + i * 5, 6 * y - i * .5 * y, 5.6), both=True)
    m.bone = 0
    for x in range(-28, 28, 8):
        for y in (-5, 0, 5):
            m.tri("caiman", (x - 3, y, 19.4), (x + 3, y, 19.4), (x - 1, y, 24), both=True)
    m.bone = t1
    for i in range(3):
        m.tri("caiman", (-38 - i * 7, 0, 16), (-32 - i * 7, 0, 16), (-37 - i * 7, 0, 23 - i), both=True)
    m.bone = 0
    for x, y in ((22, 1), (22, -1), (-20, 1), (-20, -1)):
        m.tube("caiman", [(x, 12 * y, 9), (x - 4, 24 * y, 8), (x + 4, 28 * y, 1.5), (x + 11, 30 * y, 1)], (5, 4, 3, 1.5), 6)
    return m


def capybara():
    m = Mesh()
    use(m, "capy", "eye", "fur")
    m.frames, m.fps = 60, 12
    nk = m.joint("neck", 0, (17, 0, 25), lambda t: (0, 0, 0, 0, math.radians(20) * max(0, math.sin(TAU * t)) + math.radians(2) * math.sin(6 * TAU * t), math.radians(9) * math.sin(TAU * t + 2)))
    body(m, "capy", [(-27, 0, 22, 1, 2, 0), (-25, 0, 22, 9, 10, 0), (-12, 0, 23, 12.5, 13, 0), (4, 0, 23, 12, 12.5, 0), (16, 0, 25, 9, 10, 0), (22, 0, 28, 7, 8, nk)], 10)
    body(m, "capy", [(16, 0, 28, 6.5, 8, nk), (24, 0, 32, 7, 8, nk), (33, 0, 31, 6, 7, nk), (42, 0, 29.5, 5.4, 6, nk), (44, 0, 29, 1, 1, nk)], 9)
    m.bone = nk
    for y in (-1, 1):
        m.ball("fur", 21, 5.6 * y, 39.5, 1.6, 1.2, 2.4, 5, 3), m.ball("eye", 29.5, 6 * y, 35, 1.3, sides=5, rings=3)
    m.ball("eye", 43.4, 0, 31.6, 1.6, 3, 1.4, 6, 3)
    m.bone = 0
    for x, y in ((14, 1), (14, -1), (-17, 1), (-17, -1)):
        m.tube("fur", [(x, 7 * y, 18), (x - 1, 8 * y, 8), (x + 1, 8 * y, 0)], (5, 3.2, 2.6), 6)
    return m


def macaw(m, x, y, z, yaw, skin="macaw", ph=0.0, base=0):
    """Parrot on a perch."""
    use(m, skin, "beak", "eye", "cushion", "red", "macawb")
    main = "red" if skin == "macaw" else "macawb"
    with m.at(x, y, z, yaw=yaw):
        hd = m.joint(f"h{ph:.1f}", base, (1.5, 0, 15), lambda t: (0, 0, 0, math.radians(24) * (math.sin(2 * TAU * t + ph) > .6), math.radians(8) * math.sin(4 * TAU * t + ph), math.radians(50) * math.copysign(min(1, abs(3 * math.sin(TAU * t + ph))), math.sin(TAU * t + ph))))
        rows = [[(cx + rx * math.cos(a), ry * math.sin(a), cz) for a in np.arange(8) * TAU / 8] for cx, cz, rx, ry in ((-2, -1, 1, 1), (-1, 2, 3.6, 3.4), (0, 8, 4.6, 4.2), (1, 13, 3.4, 3.2), (1.5, 16, 2.6, 2.6))]
        m.grid(main, rows)
        for s in (-1, 1):
            m.tri(skin, (2, 3.4 * s, 12.5), (-3, 4.9 * s, 9), (-6.5, 2 * s, -7), ((0, 0), (0, 1), (1, .5)), both=True)
            m.tube("beak", [(0, 1.5 * s, 0), (0, 1.5 * s, -3)], .8, 4)
        for k in (-1, 0, 1):
            m.quad(skin, (-2, k - 1, 1), (-2, k + 1, 1), (-9, k + 1, -20), (-9, k - 1, -20), (0, 0, 1, 1), both=True)
        old, m.bone = m.bone, hd
        m.ball(main, 1.9, 0, 18, 3.2, 3, 3.3, 8, 5)
        m.ball("cushion", 3.6, 0, 17.6, 1.9, 2.4, 2, 6, 4)
        for s in (-1, 1):
            m.ball("eye", 3.4, 2.3 * s, 19, .7, sides=4, rings=3)
        m.tube("beak", [(4.4, 0, 18.9), (7, 0, 18), (7.4, 0, 15.6)], (1.8, 1.4, .3), 5)
        m.bone = old


def perch():
    """Dead branch with two macaws; stands on the floor, 110 high."""
    m = Mesh()
    use(m, "bark2")
    m.frames, m.fps = 90, 12
    m.tube("bark2", [(0, 0, -4), (3, 2, 40), (0, 0, 84), (6, 3, 112)], (7, 5, 4, 2), 7, 1, 60)
    m.tube("bark2", [(1, 1, 80), (22, 10, 96), (40, 12, 98)], (3.4, 2.4, 1.2), 6), m.tube("bark2", [(1, 1, 62), (-20, -8, 74), (-34, -8, 78)], (3, 2.2, 1), 6)
    macaw(m, 28, 10.5, 101, 60, "macaw", .3), macaw(m, -24, -8, 79, 200, "macawb", 2.2)
    return m


def flock(radius=230, n=5, height=0):
    """Macaws flying in a circle; origin in the middle of the circle."""
    m = Mesh()
    use(m, "macaw", "macawb", "red", "beak")
    m.frames, m.fps = 121, 14
    m.reach = (radius + 60, radius + 60, 90)
    beats = 24
    for i in range(n):
        a0, r, dz = -i * .24, radius + 26 * math.sin(i * 2.2), 22 * math.cos(i * 1.7)
        skin, main = (("macaw", "red"), ("macawb", "macawb"))[i % 3 == 1]

        def fly(t, a0=a0, r=r, dz=dz, i=i):
            a = TAU * t + a0
            return (r * math.cos(a), r * math.sin(a), dz + 14 * math.sin(2 * TAU * t + i), math.radians(-16), 0, TAU * t)
        b = m.joint(f"bird{i}", 0, (0, 0, 0), fly)
        # The heading adds up to a full turn; the start angle is built into the mesh.
        w = []
        for s in (-1, 1):
            w.append(m.joint(f"wing{i}{s}", b, (0, 0, 0), lambda t, s=s, i=i: (0, 0, 0, s * math.radians(34) * math.sin(beats * TAU * t + i), 0, 0)))
        with m.at(yaw=math.degrees(a0) + 90):
            m.bone = b
            body(m, main, [(-9, 0, 0, .6, .8, b), (-4, 0, 0, 2.6, 2.6, b), (3, 0, 0, 3.2, 3, b), (9, 0, .6, 2.4, 2.4, b), (12, 0, .6, .6, .6, b)], 7)
            m.tube("beak", [(11, 0, .6), (14.6, 0, -.6)], (1.3, .3), 4)
            m.quad(skin, (-7, -1.6, 0), (-7, 1.6, 0), (-27, 2.4, 0), (-27, -2.4, 0), (0, 0, 1, 1), (0, 0, 1), True)
            for k, s in ((0, -1), (1, 1)):
                m.bone = w[k]
                m.quad(skin, (6, 2 * s, .6), (-5, 2 * s, .6), (-8, 23 * s, 1), (2, 23 * s, 1), (0, 0, 1, 1), (0, 0, 1), True) if False else [m.strip(skin, q) for q in _wing(s)]
    m.bone = 0
    return m


def _wing(s):
    p = [((6, 1.5 * s, .6), 0, 0), ((-5, 1.5 * s, .6), 0, 1), ((5, 13 * s, 1), .5, 0), ((-7, 13 * s, 1), .5, 1), ((-1, 27 * s, 1), 1, .2), ((-9, 25 * s, 1), 1, 1)]
    a = [(q, (0, 0, 1), u, v) for q, u, v in p]
    b = [a[i ^ 1] for i in range(6)]
    return a, b


def monkey():
    """Hangs from a creeper by one arm and swings; origin at the top, body 100 below."""
    m = Mesh()
    use(m, "fur", "cushion", "eye", "bark2", "vine")
    m.frames, m.fps = 60, 14
    k = m.joint("swing", 0, (0, 0, 0), lambda t: (0, 0, 0, math.radians(5) * math.sin(TAU * t), math.radians(13) * math.sin(TAU * t + .4), 0))
    b = m.joint("body", k, (0, 0, -84), lambda t: (0, 0, 0, 0, math.radians(16) * math.sin(TAU * t - .7), math.radians(24) * math.sin(TAU * t + 1)))
    leg = m.joint("legs", b, (0, 0, -106), lambda t: (0, 0, 0, 0, math.radians(22) * math.sin(TAU * t - 1.3), 0))
    tl = m.joint("tail", b, (-4, 0, -104), lambda t: (0, 0, 0, 0, math.radians(26) * math.sin(TAU * t - 2), 0))
    m.bone = k
    m.tube("bark2", [(1, 1, 0), (0, 0, -70), (2, 0, -140)], 1.8, 5, 1, 60)
    m.bone = 0
    m.tube("bark2", [(6, 4, 270), (3, 0, 120), (1, 1, 0)], 1.8, 5, 1, 60)
    m.bone = b
    rows = [[(rx * math.cos(a), ry * math.sin(a), z) for a in np.arange(9) * TAU / 9] for z, rx, ry in ((-110, .5, .5), (-108, 4.6, 5), (-100, 5.6, 6.4), (-90, 5, 6.4), (-84, 2.6, 3), (-83, .5, .5))]
    m.grid("fur", rows)
    m.ball("fur", 1.4, 0, -78.5, 5.2, 5, 5.4, 9, 6), m.ball("cushion", 4.4, 0, -79.4, 2.6, 3.4, 3.4, 7, 4), m.ball("fur", 6.4, 0, -81.4, 1.8, 2.2, 1.6, 6, 4)
    for s in (-1, 1):
        m.ball("eye", 6.4, 1.6 * s, -77.6, .8, sides=5, rings=3), m.ball("cushion", 0, 5.4 * s, -77.6, 1, 1.4, 1.9, 5, 3)
    m.tube("fur", [(0, 5.4, -88), (1, 9, -76), (0, 2, -62)], (2.2, 1.8, 1.5), 6), m.tube("fur", [(0, -5.4, -88), (3, -11, -95), (8, -10, -87)], (2.2, 1.8, 1.4), 6)
    m.ball("fur", 0, 1.4, -61, 2, sides=6, rings=4), m.ball("fur", 8.6, -10, -86, 2, sides=6, rings=4)
    m.bone = leg
    for s in (-1, 1):
        m.tube("fur", [(0, 3 * s, -106), (6, 5 * s, -114), (2, 5 * s, -124), (6, 5 * s, -125)], (2.6, 2.1, 1.5, 1.2), 6)
    m.bone = tl
    m.tube("fur", [(-4, 0, -105), (-12, 0, -114), (-15, 0, -126), (-10, 0, -134), (-6, 0, -130)], (1.6, 1.3, 1.1, .9, .6), 5)
    m.bone = 0
    return m


def butterflies(n=5):
    m, rnd = Mesh(), random.Random(4)
    use(m, "bfly")
    m.frames, m.fps = 121, 12
    m.reach = (90, 90, 60)
    for i in range(n):
        a, b, c, r = rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(28, 66)

        def fly(t, a=a, b=b, c=c, r=r, i=i):
            x = lambda t: (r * math.sin(TAU * t + a) + 16 * math.sin(3 * TAU * t + b), r * math.cos(TAU * t + a) + 16 * math.cos(2 * TAU * t + c))
            (x0, y0), (x1, y1) = x(t), x(t + .01)
            return (x0, y0, 22 * math.sin(2 * TAU * t + c) + 5 * math.sin(11 * TAU * t), 0, 0, 0)
        k = m.joint(f"b{i}", 0, (0, 0, 0), fly)
        for s in (-1, 1):
            m.bone = m.joint(f"w{i}{s}", k, (0, 0, 0), lambda t, s=s, i=i: (0, 0, 0, s * (math.radians(35) + math.radians(44) * math.sin((30 + i) * TAU * t)), 0, 0))
            with m.at(yaw=a * 57):
                p = [((3.6, 0, 0), 1, 0), ((-3.6, 0, 0), 1, 1), ((3.6, 7.4 * s, 0), 0, 0), ((-3.6, 7.4 * s, 0), 0, 1)]
                q = [(x, (0, 0, 1), u, v) for x, u, v in p]
                m.strip("bfly", q), m.strip("bfly", [q[j ^ 1] for j in range(4)])
    m.bone = 0
    return m


# ------------------------------------------------------------------ furniture: x along the wall from 0 to L, y away from it from 0 to D
def cl(name):
    return {"cloth": (176, 104, 52), "blue": (66, 92, 140), "green": (84, 116, 74), "orange": (198, 118, 52), "white": (226, 214, 188)}[name]


def bed(L, D, col="cloth"):
    m = Mesh()
    use(m, "plank1", "cushion", "white")
    m.skin("cover", K.cloth(cl(col), 4, pattern="stripes"))
    for a in (3, L - 7):
        for b in (3, D - 7):
            m.board("plank1", a, b, 0, a + 4, b + 4, 12)
    m.board("plank1", 2, 2, 7, L - 2, D - 2, 13, scale=max(L, D))
    m.pillow("cushion", 3, 4, 12, L - 3, D - 3, 23, 4)
    m.pillow("cover", 1.5, D * .36, 11, L - 1.5, D - 1.5, 25, 4, puff=1)
    n = 2 if L > 70 else 1
    for i in range(n):
        w = (L - 10) / n
        m.pillow("white", 6 + w * i, 7, 23, 4 + w * (i + 1), 25, 30, 3.2, puff=2)
    for a in (2, L - 6):
        m.lathe("plank1", [(2.6, 0), (2.6, 44)], 8) if False else m.tube("plank1", [(a + 2, 2, 0), (a + 2, 2, 46)], 2.4, 7), m.ball("plank1", a + 2, 2, 48, 3.2, sides=7, rings=4)
    m.pillow("plank1", 4, .4, 20, L - 4, 3, 43, 1.2, bottom=True)
    return m


def sofa(L, D, col="cloth"):
    m = Mesh()
    m.skin("cover", K.cloth(cl(col), 6)), use(m, "plank1", "cushion")
    for a in (4, L - 7):
        for b in (4, D - 7):
            m.board("plank1", a, b, 0, a + 3, b + 3, 4)
    m.pillow("cover", 1, 1, 3, L - 1, D - 2, 12, 2.5, bottom=True)
    n = max(1, round((L - 18) / 40))
    w = (L - 18) / n
    for i in range(n):
        m.pillow("cover", 9 + w * i + .4, 10, 11, 9 + w * (i + 1) - .4, D, 19, 3.4, puff=1.6)
        with m.at(9 + w * (i + .5), 11, 17, roll=9 if True else 0):
            m.pillow("cover", -w / 2 + .5, -7, 0, w / 2 - .5, 2, 24, 4)
    m.pillow("cover", 2, 0, 4, L - 2, 6, 38, 3)
    for a in (0, L - 9):
        m.pillow("cover", a, 1, 4, a + 9, D - 1, 28, 4)
    with m.at(18, 17, 20, yaw=24, roll=16):
        m.pillow("cushion", -8, -3, 0, 8, 3, 14, 3, bottom=True)
    return m


def chair(L, D, z=18):
    m = Mesh()
    use(m, "plank1", "leather")
    x0, x1, y0, y1 = 8, L - 8, 5, D - 6
    for a in (x0 + 1.5, x1 - 1.5):
        m.tube("plank1", [(a, y0 + 1, 0), (a, y0 + 1, z), (a, y0 - 1.5, 42)], (1.3, 1.5, 1.2), 6), m.tube("plank1", [(a, y1 - 1.5, 0), (a, y1 - 1.5, z - 2)], (1.2, 1.6), 6)
    m.pillow("leather", x0, y0, z - 3, x1, y1, z, 1.4, bottom=True, puff=.8)
    for q in (27, 33, 39):
        with m.at(0, y0 - .1 - (q - 18) * .1, q):
            m.pillow("plank1", x0 + 1, -.8, -2, x1 - 1, .8, 2, .7, bottom=True)
    return m


def table(L, D, h=36, col="white"):
    m = Mesh()
    use(m, "plank1", "wood", "clay", "white", "leaves2")
    m.pillow("wood", 0, 0, h - 3.4, L, D, h, 1.4, bottom=True)
    m.board("plank1", 5, 5, h - 8, L - 5, D - 5, h - 3.4, "nsew")
    for a in (6, L - 6):
        for b in (6, D - 6):
            m.lathe("plank1", [(1.6, 0), (2.4, 3), (1.7, 8), (2.7, h * .55), (2, h * .62), (2.8, h - 4)], 7) if False else m.tube("plank1", [(a, b, 0), (a, b, 8), (a, b, h * .6), (a, b, h - 4)], (1.5, 2, 2.8, 2.6), 7)
    with m.at(L / 2, D / 2, h):
        m.lathe("clay", [(2, 0), (5.4, .6), (7.4, 4), (7, 4.4), (5, 1.4), (0, 1)], 12)
        for i, (x, y) in enumerate(((-2.6, 0), (2.4, 1.8), (1, -2.8))):
            m.ball("leaves2" if False else "clay", x, y, 4.4, 2.6, sides=7, rings=5)
    for s in (-1, 1):
        with m.at(L / 2 + s * L * .28, D / 2 + s * 4, h):
            m.lathe("white", [(3, 0), (5.6, .9), (5.2, 1), (0, .5)], 12)
    return m


def toilet(L, D):
    m = Mesh()
    use(m, "white", "plank1", "steel")
    c = L / 2
    m.pillow("white", c - 11, 0, 17, c + 11, 9, 38, 2.5, bottom=True), m.pillow("white", c - 12, -.4, 38, c + 12, 10, 41, 1.2, bottom=True)
    m.ball("steel", c - 7, 9.6, 33, 1.6, sides=6, rings=4)
    y = 21
    oval = lambda rx, ry, z, dy=0: [(c + rx * math.cos(a), y + dy + ry * math.sin(a), z) for a in np.arange(14) * TAU / 14]
    m.grid("white", [oval(6, 9, 0, -2), oval(5.4, 8, 6, -2), oval(8, 11, 13), oval(9.6, 13, 17)], np.linspace(0, 2, 15))
    m.grid("plank1", [oval(9.8, 13.2, 17), oval(10, 13.4, 18.6), oval(6.4, 9.6, 18.8), oval(6, 9, 17)], np.linspace(0, 2, 15))
    m.grid("white", [oval(6.2, 9.2, 17.5), oval(4, 6, 11), oval(.3, .3, 10)], np.linspace(0, 2, 15))
    with m.at(c, 9, 19, roll=-8):
        m.grid("plank1", [[(9.6 * math.cos(a), 1.4 * s, 12 + 12.6 * math.sin(a)) for a in np.arange(14) * TAU / 14][::1] for s in (1, -1)]), m.fan("plank1", [(9.6 * math.cos(a), 1.4, 12 + 12.6 * math.sin(a)) for a in np.arange(14) * TAU / 14][::-1], (0, 1, 0))
    return m


def tub(L, D):
    m = Mesh()
    use(m, "white", "steel", "glass")
    a, b = L / 2, D / 2
    n = 20

    def ring(ix, z, p=3.2):
        return [(a + (a - ix) * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), b + (b - ix) * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t)), z) for t in np.arange(n) * TAU / n]
    m.grid("white", [ring(5, 4), ring(3, 10), ring(1, 23), ring(0, 25), ring(1, 26), ring(4, 26), ring(5.5, 24), ring(9, 9), ring(12, 7)], np.linspace(0, 4, n + 1))
    m.fan("glass", ring(7, 16), UP)
    for x, y in ((9, 9), (L - 9, 9), (9, D - 9), (L - 9, D - 9)):
        m.ball("steel", x, y, 3, 3.6, sides=7, rings=4)
    m.tube("steel", [(a, 2, 22), (a, 2, 36), (a, 5, 40), (a, 10, 38)], 1.5, 6)
    for s in (-1, 1):
        m.ball("steel", a + 6 * s, 3, 32, 2, sides=6, rings=4), m.tube("steel", [(a, 2, 32), (a + 6 * s, 3, 32)], .9, 5)
    return m


def basin(L, D):
    m = Mesh()
    use(m, "white", "steel", "glass", "plank1")
    c, y = L / 2, 13
    m.tube("white", [(c, 7, 0), (c, 7, 6), (c, 7, 26)], (7, 4.6, 5), 10)
    ov = lambda rx, ry, z: [(c + rx * math.cos(a), max(.4, y + ry * math.sin(a)), z) for a in np.arange(16) * TAU / 16]
    m.grid("white", [ov(5, 5, 25), ov(13, 10, 30), ov(15, 13, 35), ov(14, 12, 36), ov(11, 8.6, 34.5), ov(5, 4, 29), ov(.3, .3, 28.6)], np.linspace(0, 2, 17))
    m.tube("steel", [(c, 2, 35), (c, 2, 41), (c, 6, 43), (c, 9, 40)], 1.1, 6)
    m.board("plank1", c - 14, 0, 49, c + 14, 1.6, 83), m.board("glass", c - 12, 1.6, 51, c + 12, 2, 81, "n")
    return m


def tv(w=46, d=28, h=36):
    """Old tube television, middle of the back at 0, 0."""
    m = Mesh()
    use(m, "dark", "glass", "steel", "plank1")
    m.pillow("plank1", -w / 2, d * .42, 0, w / 2, d, h, 2.4, bottom=True)
    m.grid("dark", [[(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)] for x, y, z0, z1 in ((w * .28, 0, h * .22, h * .74), (w * .46, d * .44, 1, h - 1.5))][::-1])
    m.fan("dark", [(w * .28, 0, h * .22), (-w * .28, 0, h * .22), (-w * .28, 0, h * .74), (w * .28, 0, h * .74)], (0, -1, 0))
    n = 5
    x0, x1, z0, z1 = -w / 2 + 3.6, w / 2 - 12, 4.4, h - 4
    rows = [[(x1 + (x0 - x1) * i / n, d + .7 + 2.6 * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2), z0 + (z1 - z0) * j / n) for i in range(n + 1)] for j in range(n + 1)]
    m.board("dark", x0 - 1.4, d - .5, z0 - 1.4, x1 + 1.4, d + .5, z1 + 1.4)
    m.grid("glass", rows, closed=False)
    for z in (h * .74, h * .5):
        m.tube("steel", [(w / 2 - 6, d, z), (w / 2 - 6, d + 2.4, z)], 2.4, 8, 1, None, "steel")
    for i in range(4):
        m.board("dark", w / 2 - 9.4, d, 6 + i * 2.2, w / 2 - 2.6, d + .6, 7 + i * 2.2)
    for s in (-1, 1):
        m.tube("steel", [(s * 2, d * .6, h), (s * 15, d * .5, h + 24)], .6, 4)
    return m


def radio(w=34, d=12, h=18):
    m = Mesh()
    use(m, "plank1", "cushion", "steel", "dark", "lamp")
    m.pillow("plank1", -w / 2, 0, 0, w / 2, d, h, 4, bottom=True)
    m.grid("cushion", [[(-w * .24 + 6.4 * k * math.cos(a), d + .5, h / 2 + 6.4 * k * math.sin(a)) for a in np.arange(12) * TAU / 12][::-1] for k in (1, .05)])
    for i in range(5):
        m.board("dark", -w * .24 - 5.6, d + .5, h / 2 - 5 + i * 2.3, -w * .24 + 5.6, d + 1, h / 2 - 4.2 + i * 2.3)
    m.board("lamp", 1.6, d - .3, h * .56, w / 2 - 3, d + .6, h * .82), m.board("dark", 8, d + .3, h * .56, 8.7, d + 1, h * .82)
    for x in (4, 12):
        m.tube("steel", [(x, d - .4, h * .28), (x, d + 1.8, h * .28)], 2, 8, 1, None, "steel")
    m.tube("steel", [(w * .4, 3, h - 1), (w * .4 + 10, 2, h + 24)], .5, 4)
    return m


def monitor():
    m = Mesh()
    use(m, "white", "dark", "glass")
    m.skin("beige", K.paint((204, 196, 174), 1, 32, 32, 0, (), 3))
    m.pillow("beige", -13, 7, 3.4, 13, 14, 23, 1.8, bottom=True)
    m.grid("beige", [[(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)] for x, y, z0, z1 in ((8, 0, 7, 19), (12.4, 7.4, 4, 22.4))][::-1]), m.fan("beige", [(8, 0, 7), (-8, 0, 7), (-8, 0, 19), (8, 0, 19)], (0, -1, 0))
    n = 4
    m.grid("glass", [[(10 - 20 * i / n, 14.2 + 1.4 * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2), 6 + 14.6 * j / n) for i in range(n + 1)] for j in range(n + 1)], closed=False)
    m.lathe("beige", [(8, 0), (8, 1.2), (3, 2), (3, 4)], 10) if False else None
    with m.at(0, 8, 0):
        m.lathe("beige", [(8, 0), (8, 1.2), (3, 2), (3, 4)], 10)
    m.pillow("beige", -14, 18, 0, 14, 27, 2, .8)
    for i in range(3):
        m.board("dark", -12.6, 19.4 + i * 2.4, 2, 12.6, 21 + i * 2.4, 2.5, "tnsew")
    return m


def desk(L, D):
    m = Mesh()
    use(m, "wood", "plank1", "steel", "cushion")
    m.pillow("wood", 0, 0, 31.6, L, D, 35, 1.2, bottom=True)
    m.board("plank1", 1, 2, 0, 17, D - 2, 31.6, "nsew", 40)
    for i in range(3):
        m.pillow("wood", 2, D - 2.4, 2 + i * 9.6, 16, D - .8, 10.6 + i * 9.6, .6, bottom=True), m.ball("steel", 9, D, 6.4 + i * 9.6, 1.1, sides=6, rings=3)
    m.board("plank1", L - 4, 2, 0, L - 1, D - 2, 31.6, "nsew", 40), m.board("plank1", 17, 3, 12, L - 4, 5, 31.6, "ns", 60)
    m.board("cushion", 20, D * .42, 35, 32, D * .42 + 15, 35.5, "tnsew")
    return m


def plant(seed=1, h=74):
    m, rnd = Mesh(), random.Random(seed)
    use(m, "clay", "dark", "banana", "bark2")
    m.lathe("clay", [(8, 0), (10.6, 14), (12.6, 15), (12.6, 19), (11, 19), (10.4, 15.5)], 12, 2), m.fan("dark", [(10.6 * math.cos(a), 10.6 * math.sin(a), 16) for a in np.arange(12) * TAU / 12], UP)
    m.frames, m.fps = 40, 6
    k = m.joint("leaves", 0, (0, 0, 16), sway(1))
    m.tube("bark2", [(0, 0, 14), (1, 1, 40)], (2, 1.2), 5)
    m.bone = k
    for i in range(10):
        leafcard(m, "banana", (0, 0, 20 + 2.6 * i), i * 2.4 + rnd.uniform(-.2, .2), rnd.uniform(24, 32), 13, h * .5, h * .42, 3)
    m.bone = 0
    return m


def floorlamp():
    m = Mesh()
    use(m, "dark", "steel", "lamp")
    m.skin("shade", K.cloth((232, 206, 150), 3, 64, 64))
    m.lathe("dark", [(9.4, 0), (9.4, 1.6), (3, 3.2), (1.3, 5), (1.1, 58)], 12)
    m.lathe("shade", [(15, 56), (9, 76)], 14, 2), m.grid("lamp", [[(q * math.cos(a), q * math.sin(a), z) for a in np.arange(14) * TAU / 14] for q, z in ((14.6, 56.2), (8.8, 75.8))], flip=True)
    m.ball("lamp", 0, 0, 63, 3.6, sides=8, rings=5)
    return m


def bin_():
    m = Mesh()
    use(m, "steel", "dark")
    m.skin("tin", K.paint((92, 116, 126), 2, 64, 64, .15, (.2, .8)))
    m.lathe("tin", [(9, 0), (9.6, 1), (11, 27), (11.8, 28), (11.8, 30)], 14, 2), m.lathe("steel", [(12, 30), (12, 31), (8, 34.5), (0, 36)], 14, 1)
    m.tube("dark", [(-4, 0, 35), (-3, 0, 38), (3, 0, 38), (4, 0, 35)], .9, 5)
    return m


def kitchenware(L, D):
    """Sink, tap, pots and a board on a worktop 38 high; x from 0 to L."""
    m = Mesh()
    use(m, "steel", "dark", "plank1", "clay", "white", "rust")
    c = L / 2
    if L > 90:
        ring = lambda q, z, r: [(c + sx * (16 - q) + r * math.cos(a), 18 + sy * (12 - q) + r * math.sin(a), z) for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)) for a in [math.radians(a0 + t) for t in (0, 45, 90)]]
        m.grid("steel", [ring(3, 38.2, 3), ring(4, 39.4, 3), ring(5, 39.2, 3)]), m.fan("dark", ring(5, 38.6, 3), UP)
        m.tube("steel", [(c, 5, 38), (c, 5, 50), (c, 9, 53), (c, 15, 51)], 1.1, 6)
    with m.at(L * .16, D * .55, 38):
        m.lathe("steel", [(7, 0), (7.4, 1), (7.4, 10), (7.8, 10.6), (7, 11), (0, 12.4)], 12, 2), m.ball("dark", 0, 0, 13, 1.4, sides=6, rings=4)
        for s in (-1, 1):
            m.tube("dark", [(0, 7 * s, 8), (0, 10 * s, 8.6), (0, 7 * s, 9.6)], .6, 4)
    with m.at(L * .85, D * .5, 38):
        m.board("plank1", -9, -6, 0, 9, 6, 1.4), m.ball("clay", -2, 1, 3.4, 2.4, sides=7, rings=5), m.ball("clay", 3, -1, 3.2, 2.2, sides=7, rings=5)
        m.board("steel", -5, -5, 1.5, 6, -3.8, 1.9)
    return m


def shelfgoods(L, D, hs=(5, 37, 69), seed=1):
    """Jars, tins, boxes and sacks for open shelves."""
    m, rnd = Mesh(), random.Random(seed)
    use(m, "clay", "steel", "plank1", "canvas2", "white", "rust")
    m.skin("tina", K.paint((178, 52, 42), 1, 64, 64, .1, (.2, .8))), m.skin("tinb", K.paint((64, 108, 152), 2, 64, 64, .1, (.2, .8))), m.skin("tinc", K.paint((206, 166, 62), 3, 64, 64, .1, (.2, .8)))
    for h in hs:
        x = 7
        while x < L - 9:
            t = rnd.randrange(6)
            y = D * .42
            if t == 0:
                m_at = m.at(x + 3, y, h)
                with m_at:
                    m.lathe("clay", [(3.4, 0), (6.4, 5), (6, 10), (3, 14), (3.8, 17), (2.6, 17)], 10, 1)
                x += 16
            elif t in (1, 2):
                k = rnd.choice(("tina", "tinb", "tinc"))
                for j in range(rnd.randint(1, 2)):
                    with m.at(x + 2, y, h + 9.4 * j):
                        m.lathe(k, [(4.6, 0), (4.6, 9), (4.2, 9.2), (0, 9)], 10, 1)
                x += 12
            elif t == 3:
                with m.at(x + 6, y, h, yaw=rnd.uniform(-9, 9)):
                    m.board("plank1", -8, -7, 0, 8, 7, rnd.randint(9, 15), "nsewt")
                x += 21
            elif t == 4:
                with m.at(x + 5, y, h):
                    m.lathe("canvas2", [(7, 0), (8.6, 4), (7.6, 11), (2.6, 15), (4, 18), (0, 17)], 9, 1)
                x += 20
            else:
                x += 8
    return m


def strawbale(L, D, two=True, seed=1):
    m, rnd = Mesh(), random.Random(seed)
    m.skin("hay", _hay()), use(m, "rope")

    def bale(x0, y0, z0, x1, y1, z1):
        m.pillow("hay", x0, y0, z0, x1, y1, z1, 5, puff=1.4)
        for t in (.3, .7):
            x = x0 + (x1 - x0) * t
            m.tube("rope", [(x, y0 - .4, z0), (x, y0 - .4, z1 - 3), (x, y0 + 4, z1 + 1.4), (x, y1 - 4, z1 + 1.4), (x, y1 + .4, z1 - 3), (x, y1 + .4, z0)], .8, 4)
    bale(2, 2, 0, L - 2, D - 2, 36)
    if two:
        bale(10, 6, 37, L / 2 + 14, D - 6, 68)
    return m


@lru_cache(None)
def _hay():
    from gear import straw
    return straw().resize((128, 128))


# ------------------------------------------------------------------ the heaviest things as they look from very far away
def far_truck():
    m = truck()
    q = Mesh()
    for k in ("body", "canvas", "dark", "glass"):
        q.skin(k, m.skins[k])
    q.board("canvas", -152, -47, 46, 56, 47, 130), q.board("body", 60, -44, 36, 112, 44, 112), q.board("body", 112, -42, 36, 151, 42, 74)
    q.quad("glass", (113, 40, 80), (113, -40, 80), (104, -36, 108), (104, 36, 108), n=(1, 0, .4), both=True)
    for x in (-90, 121):
        q.board("dark", x - 30, -45, 2, x + 30, 45, 40, "nsew")
    return q


def far_fuselage(ln, r=84):
    m, a = Mesh(), np.linspace(-.58, math.pi + .58, 9)
    use(m, "plane", "planeb")
    rows = [[(x, r * math.cos(t), 46 + r * math.sin(t)) for t in a] for x in (-ln / 2, 0, ln / 2)]
    m.grid("plane", rows, np.linspace(0, 1, 9), np.linspace(0, 2, 3), closed=False, flip=True, both=True)
    for s in (-1, 1):
        y = s * (r * math.cos(.3) + 2)
        m.quad("planeb", (-ln / 2 * s, y, 62), (ln / 2 * s, y, 62), (ln / 2 * s, y, 80), (-ln / 2 * s, y, 80), n=(0, s, .3), both=True)
    return m


def far_bridgeside(ln, dip):
    m = Mesh()
    use(m, "bark2", "rope")
    z = lambda x: -dip * max(0, 1 - (2 * x / ln) ** 2)  # noqa: E731
    xs = np.linspace(-ln / 2, ln / 2, 9)
    m.tube("rope", [(x, 0, 40 + z(x)) for x in xs], 2.4, 3, 1, 20)
    for x in xs:
        m.tube("bark2", [(x, 0, z(x) - 10), (x, 0, z(x) + 42)], 3, 3)
    return m


def far_logpile(ln=160):
    m = Mesh()
    use(m, "bark", "rings")
    for o, h in ((-46, 0), (46, 0), (-23, 40), (23, 40), (0, 80)):
        m.tube("bark", [(-ln / 2, o, 23 + h), (ln / 2, o, 23 + h)], 24, 5, 2, 110, "rings")
    return m
