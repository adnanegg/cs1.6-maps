"""de_updraft: a mountain village on rock pillars above the clouds. A chasm cuts it in two; four bridges cross it, and so does the wind. Plan in cells of 128 units."""
import math
import sys
import shapely
from shapely.geometry import Point
from town import Town
from wild import *
import photo as F_
import skyland as S
from streets import Dress

F_.install()
HI, LOW, ROOF, DECK = 160, -144, 288, 640
w = Town("de_updraft", "Updraft", """
Terrorists: blow up the balloon dock (A) or the wind mill (B).
Counter-Terrorists: you start in the upper court between the two.
A chasm cuts the village in two. Bridges cross it, and so does the wind:
jump into a rising column and it carries you to the roofs. Everybody sees you up there.
""", (20 * 128, 17 * 128), top=700, bottom=-760, wall="lime", floor="pave", roof="slate", sky="updraft", sun=(255, 232, 196, 170), amb=(176, 200, 232, 190), angle=235, pitch=-46, lamp=(255, 208, 150), longest=3900, budget=1650)
m = w.m
w.flow = True
w.add("rock", F_.blend(F_.dyed("cliff_side", (150, 142, 130), 512, 512, keep=.3, contrast=1), F_.dyed("rock_face_03", (166, 156, 140), 512, 512, keep=.3, contrast=1.1), 3, .45, .3), 2)
w.add("masonry", F_.dyed("rustic_stone_wall", (158, 148, 132), 512, 512, keep=.35, contrast=1.1), 1.1)
w.add("fieldstone", F_.dyed("rock_wall_08", (150, 142, 128), 512, 512, keep=.35, contrast=1), 1)
w.add("lime", F_.dyed("white_rough_plaster", (208, 200, 184), 512, 512, keep=.2, contrast=.55), 1.4)
w.add("ochre", F_.dyed("plastered_wall_03", (204, 162, 104), 512, 512, keep=.15, contrast=1.2), 1.4)
w.add("blue", F_.dyed("plastered_wall_03", (122, 152, 166), 512, 512, keep=.12, contrast=1.2), 1.4)
w.add("pave", F_.dyed("patterned_cobblestone", (150, 142, 128), 512, 512, keep=.3, contrast=.8), 1.2)
w.add("grit", F_.blend(F_.dyed("sandy_gravel_02", (156, 146, 124), 512, 512, keep=.2, contrast=.9), F_.dyed("forest_ground_04", (112, 116, 76), 512, 512, keep=.35, contrast=.9), 4, .55, .3), 1.5)
w.add("slate", F_.dyed("roof_planks", (104, 108, 114), 256, 256, contrast=.45), .8), w.add("planks", F_.dyed("weathered_planks", (158, 130, 98), 256, 256, keep=.2), .7)
w.add("timber", F_.dyed("weathered_brown_planks", (118, 88, 62), 128, 256, keep=.2, turn=1), .7), w.add("flags", F_.dyed("stone_embedded_tiles", (152, 144, 130), 256, 256, keep=.3), .8)
w.add("cave", F_.dyed("rock_face_03", (142, 132, 118), 512, 512, keep=.3, contrast=1.1), 1.3), w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1)
U = lambda p: [(x * 128, y * 128) for x, y in p]  # noqa: E731


def place(name, pts, z=0, top=None, **kv):
    return w.place(name, U(pts), z, top or z + 290, **kv)


def lane(name, *pts, wide=250, top=290, **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], top, **kv)


def tunnel(name, *pts, wide=128, h=116, **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], 0, wall="cave", floor="grit", ceil="cave", h=h, rise=0, rank=.9, **kv)


def room(name, x0, y0, x1, y1, z=0, h=132, wall="lime", floor="planks", ceil="planks", **kv):
    w.inside(name, U([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), z, h, wall, floor, ceil, **kv)


def door(x0, y0, x1, y1, z=0, wide=72, h=108):
    w.lane("door", [(x0 * 128, y0 * 128, z, wide), (x1 * 128, y1 * 128, z, wide)], 0, wall="timber", floor="flags", ceil="timber", h=h, rank=.8)


# ------------------------------------------------------------ the chasm, and the two places where the village ends
MID = [(-2, 24.4), (2, 23.8), (8, 22), (14.6, 20.2), (19.4, 15.6), (22.2, 9.6), (24, 5.5), (26, -1)]
S.chasm(w, "chasm", list(shapely.LineString(U(MID)).buffer(228, cap_style=2, join_style=2).simplify(8).exterior.coords)[:-1], 430)
S.chasm(w, "west end", U([(-2, 17.6), (4.7, 17.6), (4.9, 21), (4.4, 25), (5, 28), (4.8, 35.5), (-2, 36.5)]), 430)
S.chasm(w, "south end", U([(24, -1.4), (40.6, -1.4), (40.6, 9), (34.9, 8.3), (34.9, 4), (26, 4)]))
S.horizon(w, "west sky", U([(-5, 13), (-1, 13), (-1, 39), (-5, 39)])), S.horizon(w, "south sky", U([(21, -5), (43.5, -5), (43.5, 12), (40.2, 12), (40.2, -1), (21, -1)]))
# ------------------------------------------------------------ the side of the terrorists
place("landing", [(2.6, 1), (8.6, .8), (10.8, 3.4), (10.8, 7.4), (8.6, 9.8), (3, 9.6)], floor="grit")
lane("west street", (5.4, 9, 0), (3.3, 13.4, 0), (6.7, 17.9, 0), wide=265), place("rope head", [(4.6, 17.2), (8.4, 16.8), (8.6, 20.6), (4.8, 21.4)], top=330, floor="grit")
place("market", [(10, 11), (16, 10.4), (17, 14.4), (13.6, 17.2), (9.4, 16)])
lane("tea lane", (9, 8.4, 0), (11.8, 11.6, 0), wide=230), lane("market west", (4.4, 14.6, 0), (10.4, 13.6, 0), wide=200)
lane("south lane", (9.6, 4.4, 0), (13, 3.2, 0), (16.6, 4.6, 0), wide=250), place("goat court", [(15.8, 3), (17.5, 3), (17.7, 5.9), (18.7, 5.8), (18.6, 3), (20.4, 3), (20.6, 9), (16, 9.6)], floor="grit"), lane("goat lane", (14.4, 11.6, 0), (17.4, 8.8, 0), wide=220)
place("weir", [(9.6, 15.4), (12.8, 15.4), (12.7, 19.9), (9.4, 20.6)], top=330, floor="grit"), place("wind ledge", [(15, 13.6), (17, 12.6), (19.2, 14.2), (16, 17.4)], top=330, floor="grit")
lane("bridge lane", (13.7, 16, 0), (14.1, 18.6, 0), wide=200), lane("quarry lip", (19.6, 4.4, 0), (22.4, 5, 0), wide=220)
room("tea house", 12.4, 5.8, 15, 9, wall="ochre"), door(10, 6.8, 12.6, 6.8), door(14.8, 7.6, 16.2, 7.6)
tunnel("way down", (18.7, 9.1, 0), (18.2, 10.6, -72), (19.9, 11.7, LOW))
# ------------------------------------------------------------ the other side
place("dock", [(4.2, 27.6), (12, 27), (13.2, 32), (11.8, 35.6), (4, 34.8)], top=430, floor="planks"), lane("gate lane", (7.4, 23.6, 0), (7.6, 28.4, 0), wide=230)
place("well court", [(18, 23.6), (24.4, 22.6), (25.6, 28.4), (18.8, 29.8)])
place("upper court", [(21.6, 31.6), (28.4, 30.6), (29.6, 36), (22.4, 36.6)], floor="grit")
lane("court steps", (22.6, 28, 0), (23.6, 32.4, 0), wide=230), lane("covered way", (15.36, 21.24, 0), (15.75, 22.6, 0), (15.9, 24.3, 0), (18.8, 25.2, 0), wide=200)
lane("north lane", (23, 34.8, 0), (17.4, 35.8, 0), (11.2, 33.8, 0), wide=240), lane("dock lane", (19.4, 28.8, 0), (16, 31.4, 0), (12.4, 31, 0), wide=210)
lane("mill lane", (24, 24.2, 0), (26.2, 20.8, 0), (28.6, 19.4, 0), (33.8, 19.2, 0), wide=230), lane("east lane", (28.4, 33.4, 0), (33.2, 31, 0), (35, 25.4, 0), (33.7, 18.4, 0), wide=250)
lane("cliff lane", (28.6, 19.8, 0), (28, 16, 0), (26.9, 12, 0), wide=210)
place("mill terrace", [(25.2, 5.6), (28.7, 5.6), (28.7, 12.8), (24, 12.8)], top=330, floor="grit"), place("mill balcony", [(28, 3), (36.6, 3), (36.8, 4.7), (34.9, 4.8), (34.8, 6.8), (28, 6.8)], top=520)
room("mill", 29.8, 8.8, 37, 16.4, h=236, wall="masonry", floor="flags", ceil="planks")
door(28.4, 11, 30, 11, wide=110, h=120), door(33.6, 16.2, 33.6, 18.6, wide=110, h=120), door(33, 6.6, 33, 9, wide=110, h=120)
room("weaver", 14.2, 25.8, 17.4, 29.2, wall="blue"), door(11.6, 28.4, 14.4, 28.4), door(17.2, 27.2, 19, 27.2)
room("granary", 27.2, 23.8, 31.4, 28.4, wall="ochre"), door(29.2, 20, 29.2, 24), door(28, 28.2, 28, 31.2), door(25, 26, 27.4, 26), door(31.2, 27, 34.8, 27)
tunnel("way up", (22.3, 12.75, LOW), (23.4, 13.3, LOW), (24.8, 15.6, -84), (25.8, 19.95, 0))
# ------------------------------------------------------------ roofs that the wind reaches
w.roofway("kite roof", U([(18.7, 18.6), (20.7, 16.6), (24.2, 18.2), (23.6, 21.4), (19.6, 21.4)]), HI, HI + 270), lane("kite steps", (22.6, 20.6, HI), (22.2, 23.6, 0), wide=130, top=HI + 200)
w.roofway("loft roof", U([(9.4, 23.2), (12.8, 22.4), (13.2, 25.6), (10, 26)]), HI, HI + 270), lane("loft steps", (11.4, 25, HI), (10.9, 28, 0), wide=130, top=420)
w.roofway("mill roof", U([(29.8, 8.2), (37.2, 8.2), (37.2, 13.4), (29.8, 13.4)]), ROOF, DECK)
w.inside("hopper", U([(34.6, 10.8), (36, 10.8), (36, 12.2), (34.6, 12.2)]), 0, DECK, "timber", "flags", "sky", rank=3)
for x, y, t in ((6, -1, "ochre"), (1, 5, "lime"), (9, 11, "lime"), (12.5, 9.6, "blue"), (3, 12, "lime"), (8, 14, "ochre"), (13, .5, "lime"), (18, 1, "ochre"), (18.1, 4.4, "ochre"), (18, 11, "lime"), (14, 5, "ochre"), (13.5, 23.5, "lime"), (15.8, 27, "blue"), (14.5, 33.4, "ochre"),
                (8, 37, "lime"), (18, 32.6, "lime"), (20.4, 31, "blue"), (17.5, 38, "lime"), (26, 38.5, "ochre"), (31, 35, "lime"), (30, 30.4, "blue"), (26.4, 28.8, "lime"), (29.4, 26, "ochre"), (32.4, 27, "blue"), (27.6, 22, "lime"), (31.6, 21.4, "blue"), (37, 24, "ochre"), (36.8, 31.5, "lime"),
                (31, 17.8, "masonry"), (33, 11, "masonry"), (26.4, 16.6, "masonry"), (21.5, 20, "lime"), (39, 18, "lime")):
    w.quarter(x * 128, y * 128, (t, "fieldstone", 46) if t != "masonry" else t)
# ------------------------------------------------------------ teams, sites, places
T0, C0 = w.P(4.6 * 128, 2.5 * 128), w.P(24.3 * 128, 32.8 * 128)
for n, (x, y), t, yaw in (("T", T0, 1, 60), ("CT", C0, 2, 230)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 0, yaw, (x - 300, y - 250, 0, x + 300, y + 250, 160))
    w.meta["starts"][n] = (x, y, 0)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, (dx, dy) in (("A", "BALLOON DOCK", (8.8, 32), (3.2, 2.8)), ("B", "WIND MILL", (33.4, 12.6), (3.6, 3.4))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, 0, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("west street", 3.9, 13, 0), ("market", 13, 13.4, 0), ("goat court", 18, 6, 0), ("wind ledge", 16.6, 14.8, 0), ("weir", 11, 18, 0), ("gate lane", 7.5, 25.6, 0), ("well court", 21.6, 26, 0), ("north lane", 17.4, 35.6, 0), ("dock lane", 16, 31.2, 0),
                   ("mill lane", 28, 19.8, 0), ("east lane", 34.4, 25, 0), ("mill terrace", 26.6, 9.6, 0), ("mill balcony", 32, 5, 0), ("weaver", 15.8, 27.4, 0), ("granary", 29.4, 26, 0), ("tea house", 13.6, 7.4, 0), ("kite roof", 21.2, 19.4, HI), ("loft roof", 11.3, 24, HI)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
