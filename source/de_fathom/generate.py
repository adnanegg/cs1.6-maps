"""de_fathom: a research station on the bottom of the sea, grown on to a sunken freighter. Glass tunnels cross a canyon: break a pane and the dry way is a dive,
and the hole a door to the open water. Plan in cells of 128 units."""
import math
import sys
from PIL import Image
from shapely.geometry import Point, Polygon
from town import Town
from wild import *
import photo as F_
import deep
from streets import Dress

F_.install()
S_, SKY, UP, DECK, BELOW = -272, 460, 144, 252, -10                               # sea bed, end of the sea, galleries, deck of the wreck, level of the pools
w = Town("de_fathom", "Fathom", """
Terrorists: blow up the moon pool (A) or the hold of the wreck (B).
Counter-Terrorists: you start in the control room.
Three glass tunnels cross the canyon. Every pane breaks: the tunnel fills up in
seconds, and through the hole you can swim out into the sea. There are pools to
come up in at A, at B and in the dock, and one bell of air on the way.
""", (24 * 128, 17 * 128), top=700, bottom=-420, wall="cliff", floor="seabed", roof="hull", sky="fathom", sun=(196, 210, 214, 120), amb=(150, 178, 188, 140), angle=300, pitch=-72, lamp=(255, 232, 196), longest=3900, budget=1650)
m = w.m
w.flow = True
w.steps_drawn = True
cream, rust = (208, 206, 190), (150, 120, 92)
w.add("cliff", F_.blend(F_.dyed("coastal_cliff_01", (78, 112, 116), 512, 512, keep=.2, contrast=1.1), F_.dyed("mossy_rock", (62, 104, 100), 512, 512, keep=.2, contrast=1.1), 7, .35, .35), 2.4)
w.add("seabed", F_.dyed("damp_sand", (110, 148, 142), 512, 512, keep=.2, contrast=1.1), 2)
w.add("hull", deep.wreckside(), 1.2)
w.add("station", deep.plates((150, 96, 44), (196, 156, 72), line=60, rust=.25), 1.2)
w.add("dock", deep.plates((58, 84, 104), cream, band=(196, 110, 40)), 1), w.add("teal", deep.plates((64, 108, 108), cream, band=(196, 160, 60)), 1)
w.add("moss", deep.plates((84, 112, 74), cream), 1), w.add("poolwall", deep.plates((44, 74, 92), (168, 186, 188), band=(206, 120, 44)), 1)
w.add("galley", deep.plates((150, 92, 62), (214, 204, 180)), 1), w.add("command", deep.plates((70, 78, 88), (184, 188, 184), band=(190, 60, 44)), 1)
w.add("hold", deep.plates((96, 66, 50), rust, rust=.5, line=70), 1.1)
w.add("plate", F_.dyed("metal_plate", (112, 122, 122), 256, 256, contrast=.7), .5), w.add("rustplate", F_.dyed("metal_plate", (112, 84, 62), 256, 256, contrast=.9), .5)
w.add("lino", F_.dyed("concrete_floor_worn_001", (128, 134, 118), 256, 256, contrast=.8), 1)
w.add("ceil", F_.dyed("blue_metal_plate", (156, 160, 152), 128, 128, contrast=.6), 2), w.add("rustceil", F_.dyed("rusty_painted_metal", (112, 86, 68), 256, 256, contrast=.9), 1.5)
w.add("steel", F_.dyed("rusty_painted_metal", (140, 146, 146), 64, 64, contrast=.5), 1), w.add("yellow", F_.dyed("rusty_painted_metal", (226, 156, 40), 64, 64, contrast=.6), 1)
w.add("frame", F_.dyed("blue_metal_plate", (96, 104, 106), 64, 64, contrast=.6), 1), w.add("glow", Image.new("RGB", (16, 16), (255, 246, 224)), 1)
w.add("pane", F_.dyed("blue_metal_plate", (150, 206, 206), 64, 64, contrast=.3), 1), w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1)
import tide  # noqa: E402
w.add("scrollsea", tide.water((30, 88, 98)), 2)
U = lambda p: [(x * 128, y * 128) for x, y in p]  # noqa: E731
ngon = lambda x, y, r, n=8, o=.5: [(x + r * math.cos((i + o) * math.tau / n), y + r * math.sin((i + o) * math.tau / n)) for i in range(n)]  # noqa: E731
W_ = lambda p: Polygon([w.P(*q) for q in U(p)])  # noqa: E731
rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]  # noqa: E731


def room(name, pts, z=0, h=140, wall="teal", floor="lino", ceil="ceil", **kv):
    w.inside(name, U(rect(*pts) if isinstance(pts[0], (int, float)) else pts), z, h, wall, floor, ceil, **kv)


def hall(name, *pts, wide=130, h=116, wall="teal", floor="plate", ceil="ceil", rise=0, rank=.9):
    Q = [pts[0]]                                                               # a slope in short pieces: each keeps its roof low
    for a, b in zip(pts, pts[1:]):
        k = max(1, math.ceil(abs(b[2] - a[2]) / 40)) if not rise else 1
        Q += [tuple(a[j] + (b[j] - a[j]) * i / k for j in (0, 1)) + (round((a[2] + (b[2] - a[2]) * i / k) / 8) * 8,) for i in range(1, k + 1)]
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in Q], 0, wall=wall, floor=floor, ceil=ceil, h=h, rise=rise, rank=rank)


def door(x0, y0, x1, y1, z=0, wide=100, h=108):
    w.lane("door", [(x0 * 128, y0 * 128, z, wide), (x1 * 128, y1 * 128, z, wide)], 0, wall="frame", floor="plate", ceil="frame", h=h, rank=.8)


# ------------------------------------------------------------ the canyon
BASIN = [(11.8, 5.6), (17.6, 4.9), (21, 7.6), (21.3, 15), (18.6, 19.6), (17, 23.4), (10.6, 23.4), (10.4, 16)]
TRENCH = [(20.6, 6.6), (27, 8.4), (46.6, 8.4), (47, 12.4), (39, 13.1), (31, 12.6), (26, 12.2), (21, 11.6)]
w.place("basin", U(BASIN), S_, SKY, floor="seabed"), w.place("trench", U(TRENCH), S_, SKY, floor="seabed", rank=2.1)
# ------------------------------------------------------------ the side of the terrorists
room("dock", (1.4, 1.4, 9.4, 8.4), 0, 236, "dock", "plate")
w.inside("dock pool", U(rect(5.9, 4.5, 8.7, 7.1)), S_, 236 - S_, "poolwall", "seabed", "ceil", rank=3)
hall("canyon stub dock", (9.2, 7.2, 0), (11.8, 7.95, 0), wide=124, h=112, wall="frame")
hall("dock cave", (7.3, 5.8, S_), (10, 6.6, S_), (12.6, 8, S_), wide=290, h=196, wall="cliff", floor="seabed", ceil="cliff")
room("lockers", (2, 10, 7.2, 12.9), 0, 136, "dock"), door(4, 8.2, 4, 10.2, wide=120)
hall("ballast way", (6.2, 12.7, 0), (6.2, 13.6, 0), (3.6, 15.2, -64), (4.6, 16.4, 0), (4.6, 17.6, 0), wide=150, h=124, wall="hold", rise=8)
room("algae farm", (2.2, 17.4, 9, 24.4), 0, 196, "moss")
for y0 in (18.4, 21.2):                                                          # two deep windows on the canyon
    room("farm window", (8.9, y0, 10.9, y0 + 1.7), 34, 118, "frame", "frame", "frame", rank=.7)
hall("farm way", (7.8, 24, 0), (8.4, 25.8, 0), (11.4, 28.2, 0), (15.4, 29, 0), wide=150, h=124)
# ------------------------------------------------------------ A: the moon pool
room("moon pool", [(15, 26.6), (16, 25.6), (25, 25.6), (26, 26.6), (26, 33.4), (25, 34.4), (16, 34.4), (15, 33.4)], 0, 296, "poolwall", "plate")
w.inside("pool", U([(18, 29.2), (18.6, 28.6), (22.4, 28.6), (23, 29.2), (23, 31.6), (22.4, 32.2), (18.6, 32.2), (18, 31.6)]), S_, 296 - S_, "poolwall", "seabed", "ceil", rank=3)
hall("sea cave", (15.2, 22, S_), (17.6, 25.6, S_), (20.4, 30.2, S_), wide=330, h=196, wall="cliff", floor="seabed", ceil="cliff")
room("pump room", (18.9, 21.4, 23.4, 24.6), 0, 140, "galley", "plate"), door(20.6, 24.4, 20.6, 25.8, wide=112)
hall("pump way", (22.6, 21.7, 0), (24.4, 19.9, 0), wide=124, h=112)
# ------------------------------------------------------------ the atrium under its dome
w.place("atrium", U(ngon(27, 17.5, 4.3)), 0, SKY, "teal", "plate", rank=1.5)
hall("cable way", (26, 21, UP), (24.8, 23.4, UP), (24.6, 26, UP), wide=126, h=112, wall="galley")
hall("canyon stub west", (20.6, 14.9, 0), (24, 16.5, 0), wide=124, h=112, wall="frame"), hall("canyon stub south", (30, 12.2, 0), (28.7, 14, 0), wide=124, h=112, wall="frame")
# ------------------------------------------------------------ living quarters and the way of the counter-terrorists
room("canteen", (32.6, 14.8, 38.8, 19.2), 0, 144, "galley"), door(30.8, 17.4, 32.8, 17.4, wide=116), door(38.6, 16.4, 42.5, 16.4, wide=116)
room("canteen window", (33.6, 12.7, 37.8, 15), 30, 110, "frame", "frame", "frame", rank=.7)
room("bunks", (32.6, 20.2, 38, 23), 0, 136, "teal"), door(35.4, 19, 35.4, 20.4), hall("bunk way", (33, 21.6, 0), (30.6, 20.8, 0), (28.8, 19.6, 0), wide=120, h=112), door(36.6, 22.8, 36.6, 25)
room("control", [(38, 24.4), (39, 23.4), (45.4, 23.4), (46.4, 24.4), (46.4, 31), (45.4, 32), (39, 32), (38, 31)], 0, 236, "command", "plate")
hall("main way", (38.2, 28.4, 0), (35.4, 28.9, 0), (33.6, 28.9, 0), wide=150, h=124), room("rov shop", (28.4, 26.6, 33.8, 31.4), 0, 150, "galley", "plate"), door(28.6, 29.4, 25.8, 29.4, wide=128, h=116)
hall("bunk hall", (36.6, 24.4, 0), (36.6, 28.6, 0), wide=120, h=112)
hall("south way", (43.6, 23.8, 0), (44.6, 21, 0), (42.8, 18.4, 0), (42.8, 15.6, 0), (45, 13.6, 0), (45, 12.4, 0), wide=134, h=116, wall="command")
# ------------------------------------------------------------ the freighter: deck, hold (B), engine room, forepeak
w.roofway("wreck deck", U([(27.6, 1), (47, 1), (47, 8.5), (27, 8.5)]), DECK, SKY, "rustplate", "cliff")
WR = dict(wall="hold", floor="rustplate", ceil="rustceil")
room("hold", (33, 1.4, 41.4, 7.6), 0, 208, **WR), room("engine room", (42.8, 1.6, 47, 7.4), 0, 176, **WR), door(41.2, 3.2, 43, 3.2, wide=110)
room("forepeak", [(28, 3.4), (29.4, 1.8), (32, 1.6), (32, 7), (29.4, 6.8)], 0, 150, **WR), door(31.8, 2.7, 33.2, 2.7, wide=104), door(31.8, 6.1, 33.2, 6.1, wide=104)
hall("hull door west", (36.4, 8.6, 0), (36.4, 7.4, 0), wide=124, h=112, wall="frame"), hall("hull door east", (45, 8.6, 0), (45, 7.2, 0), wide=124, h=112, wall="frame")
w.inside("hold pool", U(rect(38.6, 5.2, 40.8, 7)), S_, 208 - S_, "hull", "seabed", "rustceil", rank=3)
hall("under the keel", (39.7, 6, S_), (39.7, 8.8, S_), wide=230, h=150, wall="hull", floor="seabed", ceil="hull")
hall("pipe way", (9.2, 2.8, 0), (13.4, 2.6, 0), (15.8, 2.4, 0), wide=140, h=120, wall="dock"), room("battery room", (15.6, .8, 20.2, 3.9), 0, 140, "dock", "plate")
hall("bow way", (20, 1.8, 0), (22.4, 1.8, 0), (24.4, 3.2, -72), (26.4, 3.6, 0), (28.6, 4.2, 0), wide=140, h=124, wall="hold", floor="rustplate", rise=8)
# ------------------------------------------------------------ who owns which wall of the canyon
for x, y in ((9, 10), (16, 2), (22, 21), (14, 26), (23, 4), (24, 13.4), (31, 14), (35, 15.6), (40.5, 15), (50, 11), (23, 9), (24.4, 6)):
    w.quarter(x * 128, y * 128, "cliff")
for x in range(28, 48, 3):
    w.quarter(x * 128, 6.6 * 128, "hull")
w.quarter(27 * 128, 17.5 * 128, "teal")
# ------------------------------------------------------------ teams, sites, places
T0, C0 = w.P(3.4 * 128, 5.8 * 128), w.P(42.4 * 128, 27.2 * 128)
for n, (x, y), t, yaw in (("T", T0, 1, 60), ("CT", C0, 2, 200)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 0, yaw, (x - 300, y - 250, 0, x + 300, y + 250, 160))
    w.meta["starts"][n] = (x, y, 0)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, (dx, dy) in (("A", "MOON POOL", (20.5, 30), (7.6, 6.2)), ("B", "HOLD", (37.9, 3.4), (4.6, 3.8))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, 0, (a, b) if k == "B" else (C(w.P(17 * 128, 0)[0]), b), [-4, 9], floor=False)
for n, x, y, z in (("dock", 3.4, 6.8, 0), ("lockers", 4.6, 11.4, 0), ("algae farm", 5.6, 20, 0), ("farm way", 9.6, 26.8, 0), ("moon pool west", 16.6, 30.4, 0), ("moon pool east", 24.4, 30.4, 0), ("moon pool gallery", 22, 26.2, UP), ("pump room", 20, 22.6, 0),
                   ("atrium", 27, 15.6, 0), ("atrium ring", 27, 21, UP), ("west tunnel", 15.6, 11.4, -136), ("south tunnel", 33.2, 10.4, -128), ("east tunnel", 45, 10.6, -80), ("canteen", 35.6, 17.6, 0), ("bunks", 35.4, 21.6, 0),
                   ("rov shop", 31, 28.4, 0), ("south way", 42.8, 17, 0), ("battery room", 18, 2.4, 0), ("forepeak", 30.4, 4.4, 0), ("hold", 36, 4.2, 0), ("engine room", 45, 4.4, 0), ("canyon", 15.6, 17, S_), ("trench", 28, 10.4, S_)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
