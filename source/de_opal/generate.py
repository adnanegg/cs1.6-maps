"""de_opal: an opal mining town in the desert. The people live inside the hill, the miners work below it, and the hill itself is full of holes."""
import math
import random
import sys
import numpy as np
import shapely
from shapely.geometry import Point, Polygon
from town import Town
from wild import *
import assets as A
import opal as O
import photo as F_
from streets import Dress

F_.install()
HI, MINE = 176, -224
w = Town("de_opal", "Opal", """
Terrorists: blow up the opal house (A) or the ballroom of the mine (B).
Counter-Terrorists: you hold the road house in the north-east.
Three storeys: the mine, the homes inside the hill, and the field on top with its open shafts.
The generator on the hill feeds the lamps of the mine. Stop it, and it is dark down there until it starts again.
""", (24 * 128, 23 * 128), top=700, bottom=-320, wall="rock", floor="red", roof="rock", sky="opal", sun=(255, 236, 204, 100), amb=(196, 204, 218, 420), angle=305, pitch=-52, lamp=(255, 214, 160), longest=3750, budget=1650)
m = w.m
w.add("rock", F_.blend(F_.dyed("cliff_side", (186, 126, 86), 512, 512, keep=.2, contrast=.9), F_.dyed("rock_face_03", (196, 142, 102), 512, 512, keep=.2, contrast=1.1), 3, .45, .3), 1.2)
w.add("cut", O.cut((196, 142, 100)), .75), w.add("cutpink", O.cut((206, 160, 134), 3), .75), w.add("cutdark", O.cut((176, 122, 86), 5), .75), w.add("cutceil", F_.dyed("sandstone_cracks", (204, 164, 126), 256, 256, keep=.3, contrast=.7), 1)
w.add("red", F_.blend(F_.dyed("red_laterite_soil_stones", (164, 98, 62), 512, 512, keep=.2, contrast=.9), F_.dyed("dry_ground_01", (176, 118, 78), 512, 512, keep=.1, contrast=.6), 4, .35, .4), 1)
w.add("white", F_.blend(F_.dyed("sandy_gravel_02", (190, 146, 106), 512, 512, keep=.2, contrast=1.3), F_.dyed("red_laterite_soil_stones", (166, 100, 64), 512, 512, keep=.1, contrast=.8), 7, .4, .35), 1)
w.add("heap", F_.dyed("sandy_gravel_02", (188, 164, 132), 256, 256, keep=.2, contrast=1.8), 1)
w.add("dust", F_.dyed("sandy_gravel_02", (170, 126, 92), 256, 256, keep=.3, contrast=1.2), 1), w.add("road", F_.dyed("dry_ground_01", (168, 122, 88), 512, 512, keep=.15, contrast=.7), 1)
w.add("tiles", F_.dyed("patterned_terracotta_tiling", (168, 112, 82), 256, 256, keep=.3), 1), w.add("lino", F_.dyed("plastered_wall_04", (150, 142, 122), 256, 256, keep=.1), 1)
w.add("tin", F_.surface("corrugated_iron_03", 256, 256, 1.0, (1.06, 1, .94), .6), .75), w.add("tinrust", F_.surface("rusty_corrugated_iron", 256, 256, .95), .75), w.add("timber", F_.surface("weathered_brown_planks", 128, 256, .8, turn=1), .7), w.add("steel", F_.dyed("rusty_painted_metal", (104, 92, 80), 128, 128, keep=.25, contrast=.9), .8)
w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1), w.add("plywood", F_.surface("brown_planks_03", 256, 256, 1.05), 1)
R_ = random.Random(7)
U = lambda pts: [(x * 128, y * 128) for x, y in pts]  # noqa: E731


def rough(pts, amp=22, step=190):
    out = []
    pts = U(pts)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.dist((x0, y0), (x1, y1))
        n = max(1, round(L / step))
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for i in range(n):
            t = (i + (R_.uniform(-.25, .25) if i else 0)) / n
            d = R_.uniform(-amp, amp) if i else 0
            out.append((x0 + (x1 - x0) * t + nx * d, y0 + (y1 - y0) * t + ny * d))
    return out


def out(name, pts, z, top=0, amp=22, floor=None, **kv):
    w.place(name, rough(pts, amp), z, top or (z + R_.choice((190, 215, 240)) if z else 400), floor=floor or ("white" if z else "red"), **kv)


def way(name, *pts, wide=330, top=345, floor="red", **kv):
    """Open way between rocks; it climbs without steps."""
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], top, floor=floor, rise=0, **kv)


def drive(name, *pts, wide=128, h=132, wall="cutdark", floor="dust", **kv):
    """Tunnel of the mine or passage of a home."""
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], 0, wall=wall, floor=floor, ceil="cutceil", h=h, rise=0, **kv)


def room(name, pts, z=0, h=126, wall="cut", floor="tiles", amp=0, **kv):
    if len(pts) == 2:
        (a, b), (c, d) = pts
        k = .28                                                               # the machine leaves no sharp corner
        pts = [(a + k, b), (c - k, b), (c, b + k), (c, d - k), (c - k, d), (a + k, d), (a, d - k), (a, b + k)]
    w.inside(name, rough(pts, amp, 170) if amp else U(pts), z, h, wall, floor, "cutceil", **kv)


# ------------------------------------------------------------ the ground between the hills
out("truck yard", [(4, 2), (13, 2.5), (14, 7.5), (10, 9.5), (3.5, 8.5)], 0)
way("west gully", (6, 8.5, 0), (4.6, 13, 0), (6.4, 18.5, 0), (4.6, 24, 0), (7, 29, 0))
out("opal court", [(5, 28), (10.2, 27.8), (10.6, 33), (5.5, 34)], 0)
way("north road", (37.5, 40, 0), (31, 42, 0), (24.5, 40.4, 0), (17, 41.8, 0), (11, 38.6, 0), (8, 33, 0), wide=310, floor="road")
out("road house", [(35.6, 36.4), (44.6, 35.8), (45.2, 43), (36.2, 43.4)], 0, floor="road")
way("east gully", (42.4, 36.5, 0), (44, 30.5, 0), (41.4, 24.5, 0), (43.6, 18, 0), (41, 10.5, 0))
out("south court", [(33.4, 3), (42.8, 2.8), (43.6, 10.6), (35, 9.6)], 0)
way("south road", (12.5, 5, 0), (19, 3.6, 0), (26, 5.8, 0), (34, 5.4, 0), wide=310, floor="road")
# ------------------------------------------------------------ the field on the hill: five clearings between rocks
out("noodling field", [(10.6, 12.2), (18.8, 9.8), (22, 13.8), (20, 19.4), (11.4, 18.8)], HI)
out("blower field", [(23.4, 10.4), (32, 9.8), (37, 12.8), (36.2, 19), (27, 20), (23.6, 16)], HI)
out("windlass field", [(16.6, 22.4), (26, 21.8), (29.6, 24.6), (28, 30), (18.4, 29.4)], HI)
out("tank hill", [(33, 22.4), (38.4, 22.8), (38.2, 32.4), (31.4, 34.4), (30.4, 29)], HI)
out("breather hill", [(12.2, 31.4), (20, 32), (22.6, 34.4), (21.6, 37), (13.2, 36.6)], HI)
for n, a, b in (("gap one", (21, 12.6), (24.4, 13)), ("gap two", (17.4, 18.6), (18.8, 23)), ("gap three", (28.6, 19), (26, 23)), ("gap four", (27.6, 27.4), (32, 28.6)), ("gap five", (20, 28.6), (18.2, 33)), ("gap six", (35, 18), (35.6, 23.4))):
    way(n, (*a, HI), (*b, HI), wide=250, floor="white", top=HI + 170)
way("ramp yard", (12.6, 6.6, 0), (14.4, 10.5, HI), (15, 11.6, HI), wide=230, floor="white", top=400), way("ramp south", (26.4, 5.6, 0), (27.3, 9.6, HI), (27.6, 10.8, HI), wide=230, floor="white", top=400)
way("ramp north", (39.4, 37.2, 0), (36.6, 33.7, HI), (35.6, 32, HI), wide=230, floor="white", top=400), way("ramp road", (24.5, 40.3, 0), (22.0, 37.6, HI), (20.6, 36, HI), wide=236, floor="white", top=400)
# ------------------------------------------------------------ before a door the rock is cut straight, as a front: the frame then stands flat in the wall
def front(name, x, y, deg, half, deep=1.7, wall="cut"):
    """Forecourt whose back wall goes through (x, y); deg: where the door looks."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    w.place(name, U([(x + c * u - s * v, y + s * u + c * v) for u, v in ((0, -half), (deep, -half - .25), (deep, half + .25), (0, half))]), 0, 300, floor="red", wall=wall)


front("west gully", 6.5, 13, 180, .9), front("west gully", 6.6, 24, 180, .9), front("opal court", 10.9, 31.2, 180, 1.1, 1.5, "cutpink")                 # no door from the truck yard: it would bring the attackers to A two and a half seconds earlier
front("north road", 16.4, 39.8, 90, 1.05, 1.5, "cutpink"), front("east gully", 40.7, 27, 0, 1.1, 1.6, "cutpink"), front("road house", 35.25, 36.33, 43, 1, 1.6), front("east gully", 41.5, 19.9, 334.5, 1.15, 1.7)
# ------------------------------------------------------------ homes in the hill
room("miners home", [(9.2, 11), (13.2, 14.8)]), drive("home door", (6.0, 13, 0), (9.4, 13, 0), wide=110, h=112, wall="cut", floor="tiles")
room("bunk home", [(9.6, 15.8), (14.2, 19.6)], wall="cutpink"), drive("inner door", (11.6, 14.6, 0), (11.6, 16, 0), wide=96, h=108, wall="cut", floor="tiles")
room("lapidary", [(9.2, 21.2), (13.8, 25.8)], floor="lino"), drive("workshop door", (6.0, 24, 0), (9.4, 24, 0), wide=110, h=112, wall="cut", floor="lino"), drive("long door", (11.8, 19.4, 0), (11.8, 21.4, 0), wide=96, h=108, wall="cut", floor="tiles")
# ------------------------------------------------------------ A: the opal house
room("showroom", [(12.4, 29.2), (21.2, 36)], h=128, wall="cutpink"), drive("front door", (10.4, 31.2, 0), (12.6, 31.2, 0), wide=150, h=116, wall="cutpink", floor="tiles"), drive("road door", (16.4, 35.8, 0), (16.4, 40.7, 0), wide=130, h=116, wall="cutpink", floor="tiles")
w.inside("light well", rough([(16, 31.6), (18.4, 31.6), (18.4, 33.4), (16, 33.4)], 8, 120), 0, 366, "cutpink", "tiles", "sky", rank=3)
room("cutting room", [(21.8, 30.4), (25.8, 34.2)], floor="lino"), drive("arch", (21, 32.4, 0), (22, 32.4, 0), wide=160, h=112, wall="cutpink", floor="tiles")
drive("lapidary way", (13.6, 24.6, 0), (15.6, 26.6, 0), (15.4, 29.6, 0), wide=110, h=116, wall="cut", floor="lino")
# ------------------------------------------------------------ the road house, inside the hill too
room("lobby", [(35.4, 25), (39.2, 29.4)], wall="cutpink"), drive("lobby door", (39, 27, 0), (41.2, 27, 0), wide=140, h=116, wall="cutpink", floor="tiles")
drive("corridor", (35.6, 28.4, 0), (33.6, 30, 0), (33.4, 34.6, 0), (36.6, 37.6, 0), wide=112, h=116, wall="cut", floor="tiles")
room("guest room", [(28.6, 30.6), (32.4, 33.8)], wall="cut"), drive("guest door", (32.2, 32.2, 0), (33.6, 32.2, 0), wide=92, h=106, wall="cut", floor="tiles"), drive("staff door", (25.6, 32.4, 0), (28.8, 32.4, 0), wide=100, h=110, wall="cut", floor="lino")
# ------------------------------------------------------------ B: the ballroom, where the opal was so rich that they took out the whole hill
room("ballroom", [(27.4, 11.2), (32, 10.6), (36.6, 11.4), (37.2, 16), (36.2, 19.4), (31, 19.8), (27.6, 18.6)], MINE, 172, "cutdark", "dust", amp=18)
w.inside("big hole", rough([(30.4, 13.6), (33.2, 13.2), (33.8, 15.6), (31, 16.2)], 14, 120), MINE, 366 - MINE, "cutdark", "dust", "sky", rank=3)
drive("adit", (38.4, 7.6, 0), (38.7, 10.9, 0), (39, 13, -108), (38.6, 15.6, MINE), (36.8, 15.8, MINE), wide=150)
drive("decline", (43.4, 19, 0), (41.3, 20, 0), (39.8, 19.8, -66), (38.4, 18.6, -140), (35.6, 17.8, MINE), wide=140)
# ------------------------------------------------------------ the drives of the mine
room("windlass chamber", [(22, 22.6), (26.4, 22.2), (27.2, 26.6), (22.6, 27.2)], MINE, 150, "cutdark", "dust", amp=12)
drive("main drive", (27.8, 14.6, MINE), (24.6, 15.8, MINE), (23.2, 19.4, MINE), (24.4, 23, MINE))
room("vault", [(14.8, 31.2), (18.8, 34.4)], MINE, 140, "cutdark", "dust"), drive("opal drive", (22.8, 25.6, MINE), (19.8, 27.4, MINE), (17.8, 29.4, MINE), (17.2, 31.6, MINE))
drive("cutters incline", (26.4, 25.8, MINE), (28.4, 28.2, -140), (27.4, 30.6, -50), (25.4, 31.6, 0), wide=120, h=116)
drive("home incline", (13.8, 17.8, 0), (17, 17.4, -80), (19.4, 19.8, -180), (22.8, 22.9, MINE), wide=120, h=116)
room("old workings", [(13.6, 11.6), (17.4, 11.2), (17.8, 14.8), (14, 15)], MINE, 136, "cutdark", "dust", amp=10), drive("old drive", (17.2, 13, MINE), (20.4, 11.6, MINE), (23.8, 12.8, MINE), (27.8, 12.2, MINE), wide=116)
drive("lobby incline", (35.8, 26, 0), (32.8, 25.2, -80), (30.4, 23.4, -180), (30.6, 21.4, MINE), (31, 19.4, MINE), wide=124, h=116), drive("cross drive", (30.4, 22, MINE), (26.4, 24, MINE), wide=112)
# ------------------------------------------------------------ shafts: rank 3, above the fields (2), or the hill closes them
SHAFTS = []


def shaft(name, x, y, z0, z1, yaw, half=.36):
    w.inside(name, U([(x + half * math.cos(a), y + half * math.sin(a)) for a in np.arange(8) * math.pi / 4 + math.pi / 8]), z0, z1 - z0 + (200 if z1 == HI else 0), "cutdark", "dust", "sky" if z1 == HI else "cutceil", rank=3)
    SHAFTS.append((name, x, y, z0, z1, yaw, half))


shaft("old shaft", 15.6, 13.2, MINE, HI, 90), shaft("windlass shaft", 24.4, 24.8, MINE, HI, 270, .5), shaft("breather", 12, 23.4, 0, 126, 0, .3) if False else None
shaft("vault shaft", 15.6, 33.6, MINE, 126, 180), shaft("guest breather", 31.2, 31.6, 0, HI, 180), shaft("bunk breather", 12.8, 17.4, 0, HI, 90, .42)

for x, y, t in ((8, 11, "rock"), (24, 23, "rock")):
    w.quarter(x * 128, y * 128, t)
w.meta["flicker"] = True                                                                              # the generator switches the lamps of the mine
T0, C0 = w.P(8.9 * 128, 5.0 * 128), w.P(37.5 * 128, 38.9 * 128)
for n, (x, y), t, yaw in (("T", T0, 1, 60), ("CT", C0, 2, 200)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 0, yaw, (x - 300, y - 250, 0, x + 300, y + 250, 160))
    w.meta["starts"][n] = (x, y, 0)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "OPAL HOUSE", (17.2, 32.4), 0, (3.2, 2.8)), ("B", "BALLROOM", (32.2, 16.6), MINE, (3.2, 2.8))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("west gully", 5.4, 16, 0), ("opal court", 7.6, 31, 0), ("north road", 21, 41, 0), ("east gully", 42.6, 22, 0), ("south court", 39.6, 5, 0), ("south road", 22, 4.6, 0), ("noodling field", 13.4, 14.4, HI), ("blower field", 27, 14, HI), ("windlass field", 21, 26.6, HI), ("tank hill", 35.4, 27, HI), ("breather hill", 14.4, 34.6, HI),
                   ("miners home", 11, 13, 0), ("bunk home", 11, 17.8, 0), ("lapidary", 11, 23.6, 0), ("cutting room", 23.6, 32.6, 0), ("lobby", 37.2, 27, 0), ("guest room", 30, 32.2, 0), ("corridor", 33.4, 33.4, 0), ("windlass chamber", 23.4, 23.6, MINE), ("vault", 17.4, 32.4, MINE), ("old workings", 14.6, 12.4, MINE), ("adit", 39, 11.4, -90), ("decline", 40.6, 20.4, -70), ("cross drive", 28.4, 23, MINE)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.blunt(square=26)                                                              # no razor edges where ways part
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
