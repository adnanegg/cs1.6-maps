"""de_amazon, second edition: a river that winds through real hills, a drowned stilt village, a plane that fell out of the sky, and a jungle on top of it all."""
import math
import random
import sys
import numpy as np
from wild import *
from mapkit import noisy
import wildlife as W

LEVEL = -96
w = Wild("de_amazon", "The Amazon", """
Terrorists: the drowned village in the northwest (A) or the plane wreck in the southeast (B). Four researchers sit in your river lodge.
Counter-Terrorists: stop the bomb, or walk the researchers back to the ranger post.
Three ways over the river: the hanging bridge, the fallen giant, and two fords. If you fall in, muddy tracks lead out of the water on both banks.
The caimans bite: do not stand in front of one.
Warning: if the time runs out, the bombsites are safe and the Counter-Terrorists win.
""", LEVEL, sky="selva", sun=(255, 238, 200, 165), amb=(158, 188, 180, 120), angle=50, pitch=-52, lamp=(255, 220, 160), longest=4600, budget=4500,
         pal={"leaf": (44, 104, 40), "stone": (110, 116, 96), "cloth": (190, 110, 40)})
m = w.m


def seamless(f):
    """Mirror a picture so that it repeats without a seam."""
    a = np.array(f.resize((128, 128)))
    a = np.concatenate([a, a[:, ::-1]], 1)
    return K.Image.fromarray(np.concatenate([a, a[::-1]], 0))


BASE = ((92, 68, 34), (66, 56, 30), (60, 78, 32), (104, 82, 44))
def stream():
    """Brown river with the sky in it."""
    n, t = 256, np.arange(256) / 256 * math.tau
    x, y = np.meshgrid(t, t)
    r = random.Random(4)
    q = sum(math.sqrt(1 / k) * np.sin(r.randint(-k, k) * x + r.choice((1, 2)) * r.randint(1, 1 + k) * y + r.uniform(0, 6)) for k in (1, 2, 3, 4, 5, 7, 9, 12, 16) for _ in range(3))
    q = q / np.abs(q).max()
    c = np.array((66, 62, 34.)) + np.clip(q, 0, 1)[..., None] * np.array((38, 48, 40.)) + (np.clip(1 - np.abs(q - .12) * 9, 0, 1) ** 2)[..., None] * np.array((46, 56, 52.))
    return K.Image.fromarray(c.clip(0, 255).astype(np.uint8))


w.add("forest", K.ground((76, 64, 40), BASE, 2600, 2, 512, 512, tufts=34), .7)
w.add("trail", K.ground((92, 74, 48), BASE[:2] + ((112, 88, 54),), 1300, 5, 512, 512, tufts=10, stones=30), .7)
w.add("mud", K.ground((68, 56, 38), ((84, 68, 42), (56, 48, 32)), 110, 7, tufts=0, stones=26), .7)
w.add("cliff", K.ground((44, 48, 26), ((50, 78, 30), (40, 62, 26), (70, 96, 38), (58, 50, 30)), 900, 9, tufts=60), .8)
w.add("cave", seamless(K.rockface(8, (92, 88, 78), .2)), 1)
w.add("cavefloor", K.ground((70, 66, 56), ((60, 56, 48),), 40, 11, tufts=0, stones=50), 1)
w.add("planks", K.wood((126, 98, 66), 4, 5, 128, 128), .8)
w.add("lodgewall", K.wood((118, 78, 46), 5, 9, 128, 128, False), 1)
w.add("thatch", K.wood((150, 124, 72), 16, 3, 128, 128, False), 1)
w.add("trunk", K.bark(), 1)
w.add("!river", stream(), 1.5)

# ------------------------------------------------------------ the land: river first, then the paths that people and tapirs made
w.way((4100, 800, -230, 230), (3300, 520, -200, 210), (2750, 60, -138, 230), (2200, -330, -200, 200), (1500, -120, -230, 190), (700, 230, -240, 200), (0, 480, -230, 180), (-700, 60, -230, 175), (-1500, -260, -240, 185), (-2250, 20, -220, 200), (-2950, -330, -138, 230), (-3500, -560, -220, 200), (-4100, -640, -230, 230), bump=6, kind="river")
w.way((-1900, 1800, -128, 560), (-1700, 1900, -128, 520), bump=5, kind="river")              # lagoon
w.way((-2350, 1250, -140, 110), (-2600, 700, -150, 95), (-2500, 200, -190, 110), bump=4, kind="river")      # creek that drains it
# north bank
w.way((2900, 2900, 90, 400), (2300, 2750, 80, 150), (1750, 2560, 50, 170))                    # camp to the lodge
w.way((-600, 2560, 40, 170), (-950, 2780, 20, 130), (-1350, 2560, -30, 140), (-1600, 2260, -90, 150))        # lodge to the village
w.way((560, 1700, 40, 200), (260, 1380, 40, 130), (640, 1040, 48, 130), (700, 640, 52, 120), (700, 480, 52, 100))  # lodge to the bridge
w.way((2900, 2900, 90, 300), (3260, 2200, 60, 135), (2900, 1560, 10, 150), (3050, 1000, -30, 140), (2760, 420, -100, 170))   # camp to the east ford
w.way((2900, 1560, 10, 150), (2200, 1720, 50, 120), (1680, 1330, 70, 135), (1100, 1120, 50, 125), (640, 1040, 48, 130))       # the hill path
w.way((260, 1380, 40, 130), (-320, 1180, 30, 130), (-820, 1420, 0, 130), (-1250, 1500, -80, 150))            # bridge to the village
w.way((-1500, 1300, -84, 140), (-1230, 900, -10, 125), (-1500, 420, 6, 130), (-1500, 60, 2, 100))                  # village to the fallen giant
w.way((-320, 1180, 30, 120), (-760, 800, 30, 110), (-1230, 900, -10, 120))
w.way((-2700, 1500, -80, 140), (-3180, 1080, 0, 130), (-3050, 520, -30, 140), (-2960, 60, -110, 170))        # village to the west ford
# south bank
w.way((-2500, -2850, 60, 380), (-1750, -3060, 40, 150), (-1050, -2700, 20, 140), (-400, -2950, 40, 135), (300, -2560, 40, 140), (850, -2860, 30, 130), (1400, -2350, 20, 150), (1800, -1900, 10, 150))
w.way((-2500, -2850, 60, 300), (-2960, -2150, 50, 140), (-2560, -1600, 30, 130), (-3050, -1100, -10, 140), (-2960, -680, -100, 170))
w.way((-2500, -2850, 60, 300), (-1900, -2260, 40, 140), (-1980, -1700, 40, 125), (-1420, -1380, 24, 140), (-1500, -880, 8, 130), (-1500, -560, 2, 100))
w.way((-1420, -1380, 24, 130), (-820, -1560, 40, 125), (-300, -1160, 40, 140), (300, -1220, 40, 130), (700, -780, 52, 130), (700, -90, 52, 100))
w.way((300, -1220, 40, 130), (820, -1540, 60, 130), (1420, -1380, 30, 135), (1700, -1620, 10, 160))
w.way((-820, -1560, 40, 120), (-620, -2150, 60, 115), (-1050, -2700, 20, 130))
w.way((2350, -1500, 10, 160), (2960, -1420, 30, 130), (3080, -900, 0, 135), (2800, -340, -100, 170))
w.way((-3270, 2740, -150, 130), (-2760, 2520, -126, 140), (-2300, 2250, -122, 160))             # dead end with the waterfall
# ways out of the water between the fords: a tapir track on each side of every crossing
w.way((1080, 210, -140, 90), (1060, 560, -20, 95), (720, 930, 48, 110))                      # north, east of the bridge
w.way((300, 230, -140, 90), (360, -200, -30, 95), (660, -640, 50, 110))                      # south, west of the bridge
w.way((-420, 420, -140, 90), (-520, 640, -40, 90), (-760, 800, 28, 110))                     # north, in the middle
w.way((-420, 160, -140, 90), (-380, -300, -20, 95), (-360, -760, 40, 100), (-300, -1160, 40, 130))       # south, in the middle: straight to the crossroads
w.way((-1960, 60, -140, 90), (-1820, 320, -40, 90), (-1500, 440, 6, 110))                    # north, west of the log
w.way((-1960, -250, -140, 90), (-1800, -560, -40, 90), (-1500, -840, 6, 110))                # south, west of the log
w.way((1960, -330, -140, 90), (1880, -760, -30, 95), (1420, -1340, 30, 115))                 # south, below the wreck
# flat places
for x, y in ((1540, -90), (-60, 480), (-2230, 60)):                                            # islets: nobody looks down the whole river
    w.way((x - 30, y, -64, 34), (x + 30, y, -64, 34), bump=10, kind="pad")
PAD = {"T": (2900, 2900, 90), "CT": (-2500, -2850, 60), "B": (2050, -1650, 10), "A": (-1850, 1850, -66)}
w.way((2700, 2880, 90, 330), (3150, 2940, 90, 330), bump=40, kind="pad")
w.way((-2720, -2850, 60, 330), (-2300, -2850, 60, 330), bump=40, kind="pad")
w.way((1800, -1720, 10, 330), (2320, -1600, 10, 330), bump=40, kind="pad")
w.way((-1850, 1850, -66, 170), bump=30, kind="pad")
w.way((0, 2480, 40, 690), (960, 2480, 40, 690), bump=60, kind="pad")                          # the lodge clearing
w.cave((-1440, 3020, -86, 125), (-1440, 3280, -60, 125), (-960, 3280, -20, 125), (-640, 3440, 0, 125), (-240, 3440, 20, 125), (160, 3280, 40, 125), (160, 3180, 40, 125), h=180)      # smugglers' cave: from the village to the back of the lodge
w.way((-1700, 2500, -110, 130), (-1480, 2960, -90, 110), bump=4)
w.way((120, 3120, 40, 130), (200, 3260, 40, 90), bump=4)
w.lofty = [(600, -400, 800, 700), (-1600, -1040, -1400, 480)]
w.sculpt()

C = lambda v: (v + HALF) / 80  # noqa: E731


def H(x, y):
    return w.ground(x, y)[0]


def board(x0, y0, z0, x1, y1, z1, tex="planks", to=None, **sides):
    m.box(x0, y0, z0, x1, y1, z1, {"*": tex, **sides}, m.detail if to is None else to)


def post(x, y, top, r=6, foot=None):
    m.cyl("z", x, y, r, (H(x, y) if foot is None else foot) - 20, top, {"*": "trunk", "bottom": "NULL"}, 6, to=m.small)


# ------------------------------------------------------------ bridges
def hanging(x, y0, y1, z, dip=34, half=52, n=11):
    ln, mid = y1 - y0, (y0 + y1) / 2
    top = lambda y: z - dip * max(0, 1 - (2 * (y - mid) / ln) ** 2)  # noqa: E731
    ys = [round(y0 + ln * i / n) for i in range(n + 1)]
    for a, b in zip(ys, ys[1:]):
        m.plank("x", (a, round(top(a))), (b, round(top(b))), x - half, x + half, "planks", 6, to=m.detail)
        for s in (-1, 1):
            m.plank("x", (a, round(top(a)) + 38), (b, round(top(b)) + 38), x + s * half - 2, x + s * half + 2, "NULL", 38, to=m.small)
    for s in (-1, 1):
        w.model("bridge", lambda: SH.bridgeside(ln, 40, 12, 9, dip), x + s * half, mid, z, 90, (0, 0, 150))
    for y in (y0, y1):
        for s in (-1, 1):
            m.cyl("z", x + s * (half + 12), y, 11, H(x + s * 64, y) - 40, z + 92, {"*": "trunk", "bottom": "NULL"}, 7, 9, to=m.detail)
    w.ban(x, mid, 60)
    for y in range(int(y0) - 80, int(y1) + 81, 80):
        w.ban(x, y, 74)


LN = 680                                                                                       # length of the wreck
w.simple.update(truck=SH.far_truck(), fuselage=SH.far_fuselage(LN), bridge=SH.far_bridgeside(810, 34), logpile=SH.far_logpile())
hanging(700, -250, 560, 58)
LOG = (-1500, -900, 340, 4)                                                                   # the fallen giant
m.cyl("y", LOG[0], LOG[3], 50, LOG[1], LOG[2], "NULL", 8, 45, to=m.small)
w.model("fallen", lambda: SH.fallen(LOG[2] - LOG[1]), LOG[0], (LOG[1] + LOG[2]) / 2, LOG[3], 90, (0, 0, 130))
for y in range(-1000, 460, 80):
    w.ban(LOG[0], y, 80)


# ------------------------------------------------------------ A: the drowned village
def hut(x, y, z, a, b, doors, h=132, name=None):
    """Hut on stilts, open to walk in: a x b, floor at z."""
    x0, y0, x1, y1 = x - a // 2, y - b // 2, x + a // 2, y + b // 2
    board(x0 - 34, y0 - 34, z - 8, x1 + 34, y1 + 34, z)
    for u in (x0 - 24, x1 + 24):
        for v in (y0 - 24, y1 + 24):
            post(u, v, z - 8)
    for s, p, q in (("south", x0, x1), ("north", x0, x1), ("west", y0, y1), ("east", y0, y1)):
        at = {"south": y0, "north": y1 - 6, "west": x0, "east": x1 - 6}[s]

        def part(lo, hi, z0, z1):
            if s in ("south", "north"):
                board(lo, at, z0, hi, at + 6, z1, "lodgewall")
            else:
                board(at, lo, z0, at + 6, hi, z1, "lodgewall")
        if s in "west east":
            p, q = p + 6, q - 6
        mid, kind = (p + q) // 2, doors.get(s)
        if kind == "door":
            part(p, mid - 28, z, z + h), part(mid + 28, q, z, z + h), part(mid - 28, mid + 28, z + 96, z + h)
        elif kind == "window":
            part(p, mid - 24, z, z + h), part(mid + 24, q, z, z + h), part(mid - 24, mid + 24, z, z + 42), part(mid - 24, mid + 24, z + 88, z + h)
        else:
            part(p, q, z, z + h)
    long_x = a >= b
    A, B = (a, b) if long_x else (b, a)
    w.model(f"hut{A}x{B}", lambda: SH.lodgehut(A, B, h, 64, False), x, y, z, 0 if long_x else 90, (0, 0, h + 110))
    r = [(x0 - 22, y0 - 22), (x1 + 22, y0 - 22), (x0 - 22, y1 + 22), (x1 + 22, y1 + 22)]
    ridge = [(x0 - 22, y), (x1 + 22, y)] if long_x else [(x, y0 - 22), (x, y1 + 22)]
    m.hull([(*p, z + h - 6) for p in r] + [(*p, z + h + 62) for p in ridge], {"bottom": "thatch", "*": "NULL"}, m.detail)
    m.box(x0 - 22, y0 - 22, z + h + 24, x1 + 22, y1 + 22, 420, "CLIP", m.world)                      # thatch carries nobody
    w.ban(x, y, max(a, b) / 2 + 70)


def walkway(*pts, wide=36, thick=7):
    """Boards on stilts from point to point, along x or y."""
    for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
        if abs(x1 - x0) > abs(y1 - y0):
            a, b = sorted(((x0, z0), (x1, z1)))
            m.plank("y", a, b, y0 - wide, y0 + wide, {"*": "planks"}, thick, to=m.detail)
        else:
            a, b = sorted(((y0, z0), (y1, z1)))
            m.plank("x", a, b, x0 - wide, x0 + wide, {"*": "planks"}, thick, to=m.detail)
        n = max(1, int(math.dist((x0, y0), (x1, y1)) // 150))
        for i in range(n + 1):
            t = i / n
            x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
            w.ban(x, y, wide + 24)
            if H(x, y) < z - 20:
                for s in (-1, 1):
                    post(x + s * wide * .8 * (abs(y1 - y0) >= abs(x1 - x0)), y + s * wide * .8 * (abs(x1 - x0) > abs(y1 - y0)), z - thick, 5)


F = -44                                                                                        # floor of the village
hut(-2240, 2040, F, 230, 180, {"east": "door", "south": "window", "west": "window"})
hut(-1560, 2120, F, 200, 170, {"west": "door", "south": "door", "east": "window"})
hut(-2180, 1480, F, 180, 220, {"north": "door", "east": "window", "south": "door"})
hut(-1420, 1650, F, 200, 160, {"west": "door", "north": "window", "south": "window"})
walkway((-2091, 2040, F), (-1990, 2040, F), (-1910, 2040, -66))
walkway((-1694, 2120, F), (-1800, 2120, F), (-1800, 1980, -66))
walkway((-2180, 1624, F), (-2180, 1790, F))
walkway((-2216, 1826, F), (-1990, 1826, F), (-1930, 1826, -66))
walkway((-1554, 1650, F), (-1760, 1650, F))
walkway((-1796, 1614, F), (-1796, 1700, F), (-1796, 1760, -66))
walkway((-2180, 1336, F), (-2180, 1240, -118))
walkway((-1560, 2001, F), (-1560, 1900, -118))
m.box(-1722, 1900, -80, -1676, 1946, -20, {"*": "crate", "bottom": "NULL"})
w.crate(-1980, 1900, 64, 64, -66), w.crate(-1790, 1880, 48, 48, -66), w.crate(-1916, 1720, 56, 56, -66)

# ------------------------------------------------------------ B: the wreck
PZ, PA, PX, PY = 10, 14, 2050, -1700


def local(x, y):
    c, s = math.cos(math.radians(PA)), math.sin(math.radians(PA))
    return PX + x * c - y * s, PY + x * s + y * c


GAPS = ((60, 210, 1), (-230, -90, -1))
w.model("fuselage", lambda: SH.fuselage(LN, gaps=GAPS), PX, PY, PZ, PA, (0, 0, 190))
cuts = sorted({-LN // 2, LN // 2, *(g[0] for g in GAPS), *(g[1] for g in GAPS)})
angs = [-.58, 0, .52, 1.05, math.pi / 2]
for s in (1, -1):
    for a0, a1 in zip(angs, angs[1:]):
        for x0, x1 in zip(cuts, cuts[1:]):
            if a1 < .6 and any(g[2] == s and g[0] <= x0 and x1 <= g[1] for g in GAPS):
                continue
            p = [(x, s * r * math.cos(a), max(PZ, PZ + 46 + r * math.sin(a))) for x in (x0, x1) for a in (a0, a1) for r in (77, 87)]
            w.ghosthull(w.turned(PX, PY, PA, p))
nx, ny = local(440, -30)
w.model("planenose", SH.planenose, nx, ny, PZ - 16, PA - 24, (0, 0, 180))
w.ghosthull(w.turned(nx, ny, PA - 24, [(x, y, z) for x, r in ((0, 80), (70, 72), (122, 34)) for y in (-r, r) for z in (PZ - 20, PZ + 66)] + [(x, y, PZ + 108) for x in (0, 60) for y in (-36, 36)]))
wx, wy = local(-60, 90)                                                                       # one wing leans on the hull: the way up
w.model("wing", lambda: SH.tilted(SH.planewing(engine=False), roll=-21), *local(-150, 418), PZ + 4, PA + 180, (0, 120, 330))
q = w.turned(*local(-150, 418), PA + 180, [(x, y, PZ + z) for x, y, z in ((-58, 6, 0), (58, 6, 0), (-58, 6, 8), (58, 6, 8), (-26, 330, 120), (34, 330, 120), (-26, 330, 134), (34, 330, 134))])
w.ghosthull(q)
w.model("wing2", lambda: SH.planewing(), *local(130, -250), PZ + 14, PA + 205, (0, 110, 330))
e = local(130, -250)
w.ghosthull(w.turned(*e, PA + 205, [(x, y, z) for x in (-46, 82) for y in (112, 166) for z in (PZ - 4, PZ + 38)]))
w.ghosthull(w.turned(*e, PA + 205, [(x, y, z) for x, y in ((-60, 0), (60, 0), (-14, 330), (38, 330)) for z in (PZ - 4, PZ + 24)]))
w.model("tail", SH.planetail, 3240, -560, H(3240, -560) - 10, 118, (0, 90, 260))
w.ghosthull(w.turned(3240, -560, 118, [(x, y, z) for x, z in ((-150, H(3240, -560) - 40), (140, H(3240, -560) - 40), (62, H(3240, -560) + 190), (-14, H(3240, -560) + 190)) for y in (-9, 9)]))
w.ban(3240, -560, 150)
for x in range(-460, 640, 90):
    w.ban(*local(x, 0), 130)
w.ban(*local(-150, 260), 150), w.ban(*local(60, -330), 150), w.ban(*local(130, -480), 90)


# ------------------------------------------------------------ things that stand around
def thing(name, mesh, x, y, yaw, boxes, lift=(0, 0, 150), r=90, dz=0, sink=0):
    z = round(min(H(x + sink * a, y + sink * b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))) + dz
    w.model(name, mesh, x, y, z, yaw, lift)
    for b in boxes:
        w.ghosthull(w.turned(x, y, yaw, [(p[0], p[1], z + p[2]) for p in b]))
    w.ban(x, y, r)


def cube(x0, y0, z0, x1, y1, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


TRUCK = (cube(-150, -56, 0, 46, 56, 100), cube(-150, -46, 100, 46, 46, 138), cube(46, -52, 0, 130, 52, 92), cube(130, -46, 0, 190, 46, 62))
LOGS = ([(x, y, z) for x in (-80, 80) for y, z in ((-70, 0), (70, 0), (-70, 40), (70, 40), (-24, 122), (24, 122))],)
TENT = ([(x, y, z) for x in (-80, 80) for y, z in ((-70, 0), (70, 0), (0, 108))],)
CANOE = (cube(-90, -34, -4, 90, 34, 30),)
SILO = ([(62 * math.cos(a * .785), 62 * math.sin(a * .785), z) for a in range(8) for z in (0, 176)],)


def drums(x, y, k=0):
    spots = (((0, 0, 0), (52, 8, 0), (22, 50, 0)), ((0, 0, 0), (0, 56, 1)), ((0, 0, 0), (50, -6, 0)))[k]
    thing(f"drums{k}", lambda: SH.drumset(spots, k), x, y, k * 40, [cube(a - 21, b - 21, 0, a + 21, b + 21, 48 if l else 66) for a, b, l in spots], (20, 20, 130), 80)


def tent(x, y, yaw, k=0):
    thing(f"tent{k}", lambda: SH.tent(("canvas", "canvas2")[k]), x, y, yaw, TENT, (0, 0, 170), 110)


def canoe(x, y, yaw, k=0, z=None):
    d = 0 if z is None else z - round(H(x, y))
    thing(f"canoe{k}", lambda: SH.canoe(((70, 110, 150), (168, 70, 48), (190, 150, 70))[k]), x, y, yaw, CANOE, (0, 0, 120), 90, d)


def logs(x, y, yaw):
    thing("logpile", SH.logpile, x, y, yaw, LOGS, (0, 0, 180), 110)


def stone(x, y, s, seed, yaw=0):
    """Weathered boulder to hide behind."""
    r = random.Random(seed)
    pts = [(math.cos(a) * s * r.uniform(.8, 1.15), math.sin(a) * s * r.uniform(.8, 1.15), z) for z in (-30, s * .55) for a in np.arange(7) * math.tau / 7] + [(r.uniform(-.4, .4) * s, r.uniform(-.4, .4) * s, s * r.uniform(1.05, 1.25)) for _ in range(3)]
    pts = [tuple(round(v) for v in p) for p in pts]
    thing(f"stone{seed}", lambda: SH.softhull(pts, (0, 0, s * .35), seed, "mossy", 10, 5, bottom=-26), x, y, yaw, [pts], (0, 0, s * 1.3 + 70), s + 20, -4, s * .55)


# T: illegal logging camp
thing("truck", SH.truck, 2560, 3060, -24, TRUCK, (0, 0, 220), 190)
logs(3230, 2580, 30), logs(2520, 2640, -20), logs(2260, 2820, 80)
tent(3390, 2800, 100), tent(2630, 2800, 30, 1), drums(2770, 2570, 0), drums(3080, 2600, 2)
thing("silo", SH.silo, 2660, 3270, 200, SILO, (0, 0, 260), 90)
# CT: ranger post
hut(-2830, -3000, 74, 220, 170, {"east": "door", "north": "window", "south": "window"})
walkway((-2686, -3000, 74), (-2650, -3000, 60))
tent(-2820, -2660, 20, 1), canoe(-2160, -3080, 60, 0), canoe(-2100, -3020, 48, 1), drums(-2560, -3130, 0)
logs(-2130, -2590, 30)
# wreck and village
drums(1760, -1440, 2), w.crate(2300, -1500, 64, 64, 10), w.crate(2300, -1436, 64, 64, 10), w.crate(2300, -1500, 64, 64, 74), w.crate(1660, -1860, 64, 64, 10), w.crate(1730, -1850, 48, 48, 10), w.crate(2430, -1760, 64, 72, 10)
for x, y in ((2330, -1450), (1700, -1830), (2460, -1730)):
    w.ban(x, y, 90)
canoe(-1900, 1430, 25, 0, LEVEL - 8), canoe(-2420, 1760, 80, 2, LEVEL - 8), canoe(-2930, -520, 160, 1, None), canoe(2620, 330, 40, 2, None), canoe(-1240, 1960, 110, 1, LEVEL - 8)
# cover on the way
for i, (x, y, s) in enumerate(((-3000, -1500, 62), (-2540, -1700, 54), (-1950, -1980, 58), (-1050, -1420, 60), (-260, -1080, 66), (380, -1290, 54), (900, -1600, 60), (1450, -1300, 58), (3010, -1180, 62), (3120, -820, 56), (-1000, -2620, 60), (-330, -2880, 62), (360, -2600, 56), (880, -2780, 60), (1380, -2440, 54),
                               (3250, 2130, 60), (2850, 1500, 62), (3080, 940, 56), (2160, 1660, 58), (1640, 1390, 56), (1060, 1080, 60), (300, 1310, 62), (-380, 1230, 58), (-840, 1370, 60), (-1200, 940, 54), (-820, 780, 52), (-3150, 1130, 62), (-3010, 460, 56), (-960, 2840, 58), (-1330, 2500, 60), (2240, 2700, 54), (-2700, 60, 58), (2500, 0, 60), (-3180, -250, 64), (3080, 240, 58), (620, -700, 52), (760, 900, 54))):
    stone(x, y, (56, 62, 58, 54, 60, 57, 64, 59)[i % 8], i % 8, i * 47 % 360)                  # eight shapes, turned
logs(-1120, -2790, 100), logs(-620, 2480, 70), logs(1640, 2720, 10)

# ------------------------------------------------------------ the river lodge, furnished on both floors
LX, LY, LZ = C(-160), C(1920), 48
w.paper = "wood"
w.flat(LX, LY, """
########EE##############EE######
#..............................#
#.kkkk......XX.....SSS.........#
#...........XX.................#
#.......................l......#
####DD#####..........#####DD####
#.........#..........#.........#
W.pppp....#..........#.KKKO.F..W
#.........D..........D.........#
#.........D...tt.tt..D...tt....#
#.pppp....#...tt.tt..#...tt....#
#.........#..........#.........#
###########..........###########
E..............................E
E..............................E
E....>>>>>>>...................E
#....>>>>>>>................P..#
#..............................#
####DD####............####DD####
#........#............#........#
#.b...o..#............#.LLL.dd.#
W.b......D............D.....c..W
#.....s..D....HHH.....D........#
#........#....HHH.....#..$.....#
#........#............#........#
#........#............#........#
#........#............#........#
#############EEEEEE#############
""", """
################################
#BB....#BB....#..#BB....#BB....#
#BB....#BB....#..#BB....#BB....#
W...CC.#...CC.#..#...CC.#...CC.W
#......#......#..#......#......#
####DD###DD####..####DD###DD####
#..............................#
#..............................#
#..............................#
#...P.....................P....#
####DD####............####DD####
#........#............#........#
#.SSS....D............D..kkkk..#
W..rrr...D............D........W
#..rrr...#............#........#
#..TT....#..:::::::...#..pppp..#
###########.:::::::...##########
#..............................#
#..............................#
####DD####............####DD####
#........#............#........#
#.dd.dd..D............D.BB..BB.#
#.c..c...D............D.BB..BB.#
#........#............#........#
W.LLLL.R.#............#..CC.CC.W
#........#............#........#
#........#............#........#
####WW#######NNNNNN#######WW####
""", z=LZ, radio="Jungle weather: wet. Then wetter. Then frogs.", light=200)
X0, Y0, X1, Y1 = -160, 1920, 1120, 3040
EV = LZ + 128 + 114 + 10
for y0, y1, up in ((Y0 - 70, (Y0 + Y1) // 2, 1), ((Y0 + Y1) // 2, Y1 + 70, -1)):              # two thatched slopes over the whole house
    lo, hi = (EV - 10, EV + 210) if up > 0 else (EV + 210, EV - 10)
    m.prism("x", [(y0, lo), (y1, hi), (y1, hi + 14), (y0, lo + 14)], X0 - 60, X1 + 60, {"*": "thatch"}, m.detail)
for x in (X0, X1 - 8):
    m.prism("x", [(Y0, EV), (Y1, EV), ((Y0 + Y1) // 2, EV + 206)], x, x + 8, {"*": "lodgewall", "bottom": "NULL"}, m.detail)
for x in range(X0 - 40, X1 + 60, 170):
    for y in (Y0 - 54, Y1 + 54):
        m.cyl("z", x, y, 9, 20, EV - 2, {"*": "trunk", "bottom": "NULL"}, 6, to=m.detail)
for i, (x, y) in enumerate(((2.4, 11.5), (5.3, 10.5), (10.9, 11.5), (13.5, 10.7))):
    w.hostage(LX + x, LY + y, LZ + 128, 270)
for x in np.arange(X0 - 40, X1 + 80, 110):
    for y in np.arange(Y0 - 40, Y1 + 80, 110):
        w.ban(x, y, 95)

# ------------------------------------------------------------ rules
w.marks = {"A": ("watermelon", "LUNCH FLOATED AWAY", (90, 160, 80)), "B": ("cheese", "AIRLINE FOOD", (230, 190, 90))}
w.team("T", C(2800), C(2840), C(3240), C(3220), 90, yaw=215)
w.team("CT", C(-2580), C(-2990), C(-2220), C(-2690), 60, yaw=60)
w.site("A", "DROWNED VILLAGE", C(-2060), C(1660), C(-1640), C(2050), -66, (C(-1850), C(1850)), [-2, 9])
w.site("B", "PLANE WRECK", C(1700), C(-1960), C(2420), C(-1420), 10, tuple(C(v) for v in local(-20, 0)), [-2, 9])
w.rescue(C(-2760), C(-3040), C(-2240), C(-2640), 60)
for x, y in ((-2400, -2850), (3000, 3000)):
    w.ban(x, y, 330)
w.ban(-1850, 1850, 200), w.ban(2050, -1650, 190)
w.meta.update(rotate=34, contact=5, allowed=6000, near=False, water=LEVEL)
for n, (x, y) in {"bridge": (700, 160), "fallen giant": (-1500, -260), "west ford": (-2950, -330), "east ford": (2750, 60), "hill path": (1680, 1330), "cave": (-440, 3440), "waterfall": (-3250, 2700), "south path": (-400, -2950), "crossroads": (-300, -1160), "lodge yard": (560, 1760)}.items():
    w.place(n, C(x), C(y), {"bridge": 24, "fallen giant": 52, "cave": 10}.get(n, round(H(x, y))))
w.sign("south", C(480), C(Y0), 190, ["RIVER LODGE", "MOSQUITOES INCLUDED"], bg=(120, 88, 56), fg=(250, 244, 210), w=192, h=96)
for side, x, y, z in (("east", -2240 + 115, 1990, 50), ("north", -1420, 1730, 40)):
    w.board("A", side, C(x), C(y), z, 80)

# ------------------------------------------------------------ waterfall at the end of the west valley
w.add("scrollfall", W.curtain(), 1)
b, line = [], []
for x in range(-3330, -3721, -39):
    line.append((x, max(LEVEL - 20, max(H(x, 2740 + d) for d in (-70, 0, 70)) + 12)))
for (x0, z0), (x1, z1) in zip(line, line[1:]):
    z1 = max(z1, z0 + 6)
    m.plank("y", (x1, round(z1)), (x0, round(z0)), 2740 - 78, 2740 + 78, {"*": "scrollfall", "bottom": "NULL", "south": "NULL", "north": "NULL", "west": "NULL"}, 10, to=b)
m.ent("func_conveyor", b, speed=170, spawnflags=2, rendermode=2, renderamt=215, zhlt_lightflags=0)
for i, (x, y, s_) in enumerate(((-3350, 2620, 78), (-3350, 2866, 84), (-3440, 2606, 96), (-3440, 2880, 100), (-3262, 2872, 50), (-3290, 2610, 44))):
    stone(x, y, s_, 60 + i)
w.hum("falls", C(-3260), C(2740), LEVEL + 80, LARGE, 7), w.hum("falls", C(-3260), C(2700), LEVEL + 80, SMALL, 6)

# ------------------------------------------------------------ big trees where they matter, then everything else grows by itself
for i, (x, y) in enumerate(((-2320, 2330), (1540, -90), (-60, 480), (-2230, 60), (-1150, 1960), (-2560, 1900), (-1560, 1200), (420, 820), (1330, 560), (90, -520), (1000, -420), (-1220, -760), (-2020, 640), (-1250, 420), (1500, -1960), (2520, -1960), (1330, -1050), (2560, -1300), (-3240, -120), (-2620, -820), (2450, 420), (3120, 500), (3180, -120), (-2100, -3330), (-2990, -3260), (-1750, -2500), (2380, 3260), (3480, 2620), (1450, 1900), (-420, 1700), (-520, 3150), (1500, 3100), (-760, -820), (-150, -1500), (150, 1000), (-500, 900), (1400, 1620), (2450, 2350), (3480, 1900), (2550, 1250), (-1800, -1350), (-2350, -2250), (-3230, -1850), (-700, -3150), (0, -2350), (620, -3050), (1150, -2050), (3260, -1250))):
    w.giant(x, y, i + 100)
for x, y in ((-1420, 3080), (-1500, 2940), (120, 3200), (200, 3130)):
    w.ban(x, y, 130)
w.grow()

# ------------------------------------------------------------ animals
def beast(name, mesh, x, y, yaw, z=None, lift=(0, 0, 90)):
    w.model(name, mesh, x, y, round(H(x, y)) if z is None else z, yaw, lift)


def bites(x, y, yaw, z):
    """Whoever steps in front of the jaws is bitten, 8 health at a time."""
    i, a = len(jaws), math.radians(yaw)
    jaws.append((x, y))
    cx, cy = round(x + 74 * math.cos(a)), round(y + 74 * math.sin(a))
    box = (C(cx - 44), C(cy - 44), z - 40, C(cx + 44), C(cy + 44), z + 60)
    w.zone_later("trigger_multiple", *box, target=f"bite{i}", wait=2)
    w.zone_later("trigger_hurt", *box, targetname=f"jaw{i}", dmg=16, spawnflags=2 | 32)          # starts off, players only; the game deals half of dmg at a time
    w.noise_at(f"snap{i}", "bite", C(x), C(y), z + 20, MEDIUM)
    w.plan(f"bite{i}", **{f"snap{i}": 0, f"jaw{i}": [.1, .45]})


jaws = []
for x, y, a in ((-2960, -40, 60), (2560, -200, 150), (-2520, 1560, 10), (3380, 700, 200)):
    beast("caiman", SH.caiman, x, y, a, max(round(H(x, y)), LEVEL - 9)), bites(x, y, a, max(round(H(x, y)), LEVEL - 9))
for x, y, a in ((-1700, -420, 20), (300, 330, 200), (-2260, 200, 90), (1700, -120, 0), (-1450, 1950, 230)):
    beast("caiman", SH.caiman, x, y, a, LEVEL - 9), bites(x, y, a, LEVEL - 9)                                             # only back and eyes above the water
for x, y, a in ((2900, 330, 250), (2960, 390, 200), (2840, 400, 300), (-2800, -620, 90), (-2860, -680, 140), (-3040, 330, 280)):
    beast("capy", SH.capybara, x, y, a)
for x, y, a in ((-2060, 1660, 40), (560, 760, 160), (-2700, -2560, 300), (2440, -1420, 200), (2480, 3180, 20)):
    beast("perch", SH.perch, x, y, a, None, (0, 0, 150))
for x, y, z in ((700, 200, 430), (-1850, 1800, 460), (2100, -1500, 520), (-2900, -400, 400), (2800, 300, 440)):
    w.model("flock", lambda: SH.flock(260, 6), x, y, z)
for x, y, z in ((420, 1080, 300), (-1330, 900, 270), (-1560, -1000, 290), (1520, -1420, 300), (-2480, -1680, 300), (2960, 1420, 290), (-340, -1240, 320)):
    w.model("monkey", SH.monkey, x, y, z, (x * 7) % 360)
for x, y in ((-300, 1150), (700, -600), (-1500, 500), (2400, -1480), (1700, 1380), (-2100, -1750), (250, -2600), (-2800, 1300), (500, 1720), (2900, 1500)):
    w.model("butterfly", SH.butterflies, x, y, H(x, y) + 58, 0, (0, 0, 40))
w.trip("wake1", C(-760), C(1300), C(-560), C(1480), 0, "macaws", wait=25), w.trip("wake2", C(900), C(-1640), C(1080), C(-1420), 40, "macaws", wait=25)
w.trip("wake3", C(2020), C(1620), C(2300), C(1800), 30, "monkeys", wait=25), w.trip("wake4", C(-2700), C(-1720), C(-2440), C(-1500), 10, "monkeys", wait=25)
w.trip("croc1", C(-3100), C(-450), C(-2800), C(-220), -140, "splash", wait=18), w.trip("croc2", C(2620), C(-60), C(2880), C(180), -140, "splash", wait=18)

# ------------------------------------------------------------ sounds: carpets, then calls from all sides that take two and a half minutes to come round again
one = {f.__name__: (f(), False) for f in (W.piha, W.howler, W.macaws, W.toucan, W.antbird, W.pecker, W.thunder, W.splash, W.branch, W.monkeys, W.bite)}
w.sounds = {**one, "cicadas": (W.cicadas(), True), "frogs": (W.frogs(), True), "river": (W.river(), True), "falls": (W.falls(), True), "drips": (W.drips(), True)}
w.hum("cicadas", *w.snap(300, 1380), EVERYWHERE, 3)
for x, y in ((3200, 480), (2100, -320), (700, 200), (-700, 60), (-1640, -260), (-2950, -330)):
    w.hum("river", C(x), C(y), LEVEL + 60, MEDIUM, 5)
for x, y in ((-1900, 1500), (-2600, 700), (2850, 330), (-2750, -560)):
    w.hum("frogs", C(x), C(y), LEVEL + 90, MEDIUM, 6)
for x, y, z in ((-1440, 3240, 60), (-1000, 3290, 90), (-640, 3420, 110), (-250, 3440, 120), (120, 3300, 150)):     # storm lamps of the smugglers
    m.box(x - 4, y - 4, z, x + 4, y + 4, z + 10, {"*": "lamp"}, m.small), m.box(x - 1, y - 1, z + 10, x + 1, y + 1, z + 90, "dark", m.small)
    w.light(x, y, z - 8, 210, (255, 196, 120))
w.hum("drips", C(-440), C(3440), 90, SMALL, 6)
CALLS = {"p1": ("piha", -1200, 2100), "p2": ("piha", 1500, -900), "p3": ("piha", 1100, 1500), "p4": ("piha", -2200, -1300), "h1": ("howler", 2300, 1100), "h2": ("howler", -800, -2200), "m1": ("macaws", 200, 500), "m2": ("macaws", -2500, 1000), "t1": ("toucan", 1700, -2100), "t2": ("toucan", -700, 1800),
         "a1": ("antbird", 2600, 2100), "a2": ("antbird", -1300, -1700), "a3": ("antbird", 600, -1700), "w1": ("pecker", -300, 900), "w2": ("pecker", 3000, -1000), "th": ("thunder", 3400, -3000), "b1": ("branch", -1600, 700), "b2": ("branch", 1200, 700), "mk": ("monkeys", 700, -2300), "s1": ("splash", 1500, -120), "s2": ("splash", -2000, 1500)}
for n, (s, x, y) in CALLS.items():
    w.noise_at("call_" + n, s, *w.snap(x, y), EVERYWHERE if s == "thunder" else LARGE)
w.plan("wild_a", call_p1=2, call_a1=6, call_t2=13, call_p2=19, call_w1=24, call_b1=31, call_m1=38, call_a2=44, call_s1=49, call_p4=55, call_h1=63, wild_b=74)
w.plan("wild_b", call_t1=3, call_p3=9, call_a3=16, call_mk=23, call_w2=28, call_th=33, call_p1=47, call_b2=53, call_m2=60, call_s2=66, call_h2=72, wild_a=84)
for x, y, z in ((2900, 2930, 90), (-2500, -2850, 60)):
    w.zone_later("trigger_multiple", C(x - 420), C(y - 400), z, C(x + 420), C(y + 400), z + 70, target="wild_a", wait=200)

p, a = math.radians(-w.pitch), math.radians(w.angle + 180)
W.sky(w.out / "gfx" / "env", w.sky, (math.cos(p) * math.cos(a), math.cos(p) * math.sin(a), math.sin(p)))
w.finish()
