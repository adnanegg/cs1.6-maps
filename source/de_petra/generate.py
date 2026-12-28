"""de_petra: a town cut into rose rock. One crack through the mountain leads in; the water had its own way, and so have you."""
import math
import random
import sys
import shapely
from shapely.geometry import Polygon
from town import Town
from wild import *
import assets as A
import petra as P_
import photo as F_
from kit import Kit
from ships import ladder
from streets import Dress

F_.install()
w = Town("de_petra", "Petra", """
Terrorists: you came through the visitors' gate. Blow up the Treasury (A) or the Theatre (B).
Counter-Terrorists: you hold the camp of the diggers in the north-east.
The Siq is the short way in, and everybody knows it. The old water tunnel runs below it, and stairs lead over it.
""", (2900, 2700), top=900, bottom=-330, wall="cliff", floor="sand", roof="cliff", sky="petra", sun=(255, 232, 196, 120), amb=(188, 200, 222, 360), angle=235, pitch=-50, lamp=(255, 204, 140), longest=3300, budget=1650)
w.flow = True
m, kit = w.m, Kit(w)
w.add("cliff", P_.banded(512, 1, 1.0), 1.6)
w.add("inner", P_.banded(512, 5, 2.0, "sandstone_cracks", .1, .7, .1, .92), .9)                              # the famous ceilings: bands like watered silk
w.add("cut", P_.dressed(2, .45, 1.06), 1)
w.add("drain", P_.dressed(6, .1, .72), 1)
w.add("sand", F_.blend(F_.dyed("sandy_gravel_02", (198, 146, 108), 512, 512, keep=.15, contrast=.9), F_.dyed("dry_ground_01", (186, 128, 94), 512, 512, keep=.1, contrast=.6), 4, .4, .4), 1)
w.add("paved", F_.dyed("medieval_wall_01", (190, 142, 108), 256, 256, keep=.15, contrast=.7), 1)
w.add("steps", P_.dressed(8, .55, 1.0), 1)
w.add("riser", P_.riser(), .5)
w.add("rung", F_.surface("weathered_brown_planks", 64, 64, .9), 1)
R_ = random.Random(31)


def rough(pts, amp=24, step=210):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.dist((x0, y0), (x1, y1))
        n = max(1, round(L / step))
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for i in range(n):
            t = (i + (R_.uniform(-.25, .25) if i else 0)) / n
            d = R_.uniform(-amp, amp) if i else 0
            out.append((x0 + (x1 - x0) * t + nx * d, y0 + (y1 - y0) * t + ny * d))
    return out


def out(name, pts, z, top=560, amp=24, floor=None, wall=None, **kv):
    w.place(name, rough(pts, amp), z, top, floor=floor or "sand", wall=wall, **kv)


def way(name, *pts, wide=240, top=560, floor="sand", rise=0, **kv):
    if rise:
        kv["steps"] = ("steps", "riser")
    w.lane(name, [(x, y, z, wide) for x, y, z in pts], top, floor=floor, rise=rise, **kv)


def drive(name, *pts, wide=130, h=136, wall="inner", floor="sand", **kv):
    w.lane(name, [(x, y, z, wide) for x, y, z in pts], 0, wall=wall, floor=floor, ceil="inner", h=h, rise=0, **kv)


def room(name, x0, y0, x1, y1, z=0, h=140, wall="inner", floor="sand", **kv):
    w.inside(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, h, wall, floor, "inner", **kv)


HI, LOW = 256, -144
# ------------------------------------------------------------ south-west: the gate, and the crack in the mountain
out("gate", [(420, 380), (1400, 320), (1600, 720), (1480, 1160), (1000, 1300), (440, 1120)], 64, 430, rank=3)
way("siq mouth", (1420, 760, 64), (1615, 712, 64), (1860, 652, 0), (1940, 636, 0), wide=250, top=700, rank=2)
SIQ = [(1780, 672), (1880, 645), (2080, 700), (2270, 900), (2240, 1200), (2420, 1440), (2680, 1500), (2900, 1330), (3110, 1330), (3380, 1530)]      # no two walls run side by side: here it opens, there two people barely pass
_w = (106, 112, 96, 132, 88, 128, 92, 124, 90, 118)
_l, _r = [], []
for i, (x, y) in enumerate(SIQ):
    (x0, y0), (x1, y1) = SIQ[max(0, i - 1)], SIQ[min(len(SIQ) - 1, i + 1)]
    L = math.dist((x0, y0), (x1, y1))
    n = (-(y1 - y0) / L, (x1 - x0) / L)
    _l.append((x + n[0] * _w[i], y + n[1] * _w[i])), _r.append((x - n[0] * _w[i], y - n[1] * _w[i]))
out("siq", _r + _l[::-1], 0, 700, amp=20, rank=1)
# ------------------------------------------------------------ A: the court of the Treasury
out("court", [(3260, 1440), (3880, 1300), (4400, 1480), (4400, 2240), (4020, 2440), (3400, 2340), (3230, 1900)], 0, 760, amp=0, rank=3)
room("treasury", 4440, 1660, 4880, 2060, 0, 210), room("side chamber", 4480, 2100, 4760, 2320, 0, 130), drive("side door", (4620, 2040, 0), (4620, 2110, 0), wide=72, h=108)
w.inside("treasury door", [(4390, 1808), (4450, 1808), (4450, 1912), (4390, 1912)], 0, 190, "cut", "sand", "cut")
drive("priests way", (4860, 1860, 0), (5060, 1900, 0), (5140, 2080, 6), (5130, 2400, 24), (5020, 2860, 48), (4840, 3000, 48), wide=128, h=132)
way("north exit", (3700, 2380, 0), (3880, 2720, 0), (3640, 3120, 0), wide=250), way("east gully", (4200, 2300, 0), (4460, 2640, 0), (4780, 3060, 48), (4640, 3640, 64), (4800, 4080, 64), wide=230)
# ------------------------------------------------------------ the middle: the street of facades
out("street", [(2180, 2700), (2560, 2800), (3100, 2780), (3900, 2980), (3900, 3480), (3000, 3420), (2160, 3260)], 0, 600, rank=3, amp=0)
room("dig store", 4060, 3200, 4420, 3520, 0, 136), drive("store door", (3840, 3300, 0), (4080, 3300, 0), wide=80, h=112), drive("store back", (4400, 3400, 0), (4660, 3440, 60), wide=100, h=124)
# ------------------------------------------------------------ B: the Theatre. The rows of seats are steps
TH, ROWS, STAGE = (1720, 3760), 10, 300
arc = lambda r, a0, a1, n: [(TH[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), TH[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]  # noqa: E731
A0, A1, SEG, DEEP = 96, 222, 5, 40
RIM = STAGE + ROWS * DEEP
w.place("orchestra", [(2160, 3480), (2160, 4060), *arc(STAGE + 4, 90, 270, 8), (1720, 3462)], 0, 620, floor="paved", rank=3)
for i in range(SEG):
    b0, b1 = A0 + (A1 - A0) * i / SEG, A0 + (A1 - A0) * (i + 1) / SEG
    q = [*arc(STAGE, b0, b1, 1), *arc(RIM, b0, b1, 1)]
    quad = [q[1], q[3], q[2], q[0]]
    w.place(f"seats{i}", quad, 0, 620, floor="steps", rank=2), w.steps(quad, 0, ROWS * 16, ("steps", "riser"), 16)
w.place("rim", [*arc(RIM - 50, A0, A1, SEG), *arc(RIM + 150, A0 - 3, A1 + 4, SEG)[::-1]], 160, 620, floor="sand", rank=1)
way("theatre south", (2320, 3060, 0), (2060, 3330, 0), (2040, 3600, 0), wide=260, floor="paved")
# ------------------------------------------------------------ west: the dry valley, and the cave where people still live
way("wadi", (900, 1220, 64), (680, 1690, 40), (1080, 2160, 16), (1000, 2640, 0), (1300, 2960, 0), (1700, 3130, 0), (1880, 3480, 0), wide=250, top=520)
room("cave home", 1440, 2420, 1880, 2760, 0, 132), drive("home west", (1040, 2490, 0), (1460, 2490, 0), wide=84, h=112), drive("home east", (1860, 2640, 0), (2060, 2760, 0), (2240, 2820, 0), wide=96, h=116)
room("bed cave", 1520, 2140, 1840, 2380, 0, 122), drive("bed door", (1660, 2360, 0), (1660, 2440, 0), wide=72, h=108)
# ------------------------------------------------------------ north: the camp of the diggers
out("camp", [(4240, 4060), (5160, 3900), (5360, 4660), (4860, 5000), (4180, 4840)], 64, 440, rank=3)
way("north way", (4320, 4440, 64), (3720, 4650, 64), (3160, 4240, 32), (2560, 4120, 0), (2080, 3900, 0), wide=250), way("camp stairs", (4300, 4180, 64), (3980, 3920, 48), (3700, 3400, 0), wide=220)
way("rim path", (3160, 4240, 32), (2820, 4540, 80), (2240, 4640, 160), (1760, 4560, 160), (1600, 4530, 160), wide=170, top=600)
way("rim stairs", (1140, 3290, 160), (1130, 3180, 160), (1130, 2900, 0), (1130, 2800, 0), wide=150, top=600, floor="steps", rise=16, rank=3)
# ------------------------------------------------------------ over it: the high place
out("high place", [(2480, 1880), (2960, 1820), (3080, 2060), (3020, 2440), (2560, 2460)], HI, 700, amp=16, rank=2)
way("processional", (2740, 2860, 0), (2740, 2790, 0), (2760, 2380, HI), (2760, 2340, HI), wide=150, top=700, floor="steps", rise=16, rank=5)
way("eagle ledge", (3000, 2120, HI), (3200, 2060, HI), (3330, 2060, HI), wide=130, top=760, rank=4)
way("siq stairs", (2560, 1960, HI), (2380, 1900, HI), (2050, 1760, 110), (2080, 1420, 0), (2180, 1240, 0), wide=160, top=700, floor="steps", rise=16, rank=3)
# ------------------------------------------------------------ under it: the way of the water. The well falls into the cistern
FULL = -36
drive("water tunnel", (1440, 1080, 64), (1600, 1180, 30), (1860, 1500, LOW), (2100, 1960, LOW), (2520, 2120, LOW), wide=128, wall="drain", rank=4), drive("lower drain", (2660, 2260, LOW), (2540, 2420, LOW), (2380, 2580, -60), (2420, 2830, 0), wide=128, wall="drain", rank=4)
CIS = [(2470, 1960), (2820, 1930), (2850, 2300), (2500, 2320)]
w.inside("cistern", rough(CIS, 8, 160), LOW, 176, "drain", "sand", "inner", rank=5)
WELL = (2740, 2030)
w.place("well", [(WELL[0] + 66 * math.cos(a), WELL[1] + 66 * math.sin(a)) for a in np.arange(8) * math.pi / 4 + math.pi / 8], LOW, 700, wall="drain", rank=6)
# ------------------------------------------------------------ the cliffs step back twice on their way up, as weather leaves them
low_ = [a for a in w.areas2 if a.ceil == "sky" and a.name != "well"]
for d_, z_, top_ in ((52, 372, 620), (130, 500, 720)):
    g = shapely.union_all([a.poly.buffer(d_ * (.7 + .6 * R_.random()), join_style=2) for a in low_]).buffer(30, join_style=2).buffer(-30, join_style=2).simplify(26)
    for q in getattr(g, "geoms", [g]):
        xs = sorted({round(Polygon(h).representative_point().x) for h in q.interiors})
        x0, y0, x1, y1 = q.bounds
        for a, b in zip([x0 - 9, *xs], [*xs, x1 + 9]):                                      # an outline has no holes: cut through them
            part = q.intersection(shapely.box(a, y0 - 9, b, y1 + 9))
            part = shapely.union_all([Polygon([(round(x), round(y)) for x, y in k.exterior.coords]).buffer(0) for k in getattr(part, "geoms", [part]) if k.geom_type == "Polygon" and k.area > 4000])      # whole numbers can cross an outline
            for k in getattr(part, "geoms", [part]):
                if k.geom_type == "Polygon" and k.area > 4000 and not k.interiors:
                    w.place(f"shoulder{z_}", [(x + w.middle_at[0], y + w.middle_at[1]) for x, y in k.exterior.coords[:-1]], z_, top_, rank=0)
for x, y, t in ((1500, 1500, "cliff"), (4000, 4000, "cliff")):
    w.quarter(x, y, t)

T0, C0 = w.P(1120, 800), w.P(4800, 4500)
for n, (x, y), t, yaw in (("T", T0, 1, 10), ("CT", C0, 2, 215)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 64, yaw, (x - 300, y - 250, 64, x + 300, y + 250, 220))
    w.meta["starts"][n] = (x, y, 64)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "TREASURY", (4100, 1860), 0, (3.4, 3.6)), ("B", "THEATRE", (1800, 3770), 0, (3.2, 3.2))):
    a, b = (C(v) for v in w.P(*p))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("siq", 2210, 1100, 24), ("street", 3000, 3100, 0), ("wadi", 1080, 2160, 16), ("cave home", 1660, 2590, 0), ("high place", 2700, 2280, HI), ("cistern", 2600, 2200, LOW), ("theatre rim", 1050, 3760, 160), ("treasury", 4640, 1860, 0), ("priests way", 5130, 2400, 24),
                   ("east gully", 4460, 2640, 0), ("dig store", 4240, 3360, 0), ("north way", 3160, 4240, 32), ("camp stairs", 3980, 3920, 48)):
    w.meta["places"][n] = (*w.P(x, y), z)
w.carve_town()
if (w.out.parent / "dress.py").exists():
    exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
