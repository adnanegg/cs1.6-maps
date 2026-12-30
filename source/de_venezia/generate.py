"""de_venezia: the back canals of Venice. Whoever takes a bridge is seen, whoever swims is not. Plan in cells of 128 units."""
import math
import sys
from town import Town
from wild import *
import assets as A
import photo as F_
from kit import Kit
from streets import Dress

F_.install()
w = Town("de_venezia", "Venezia", """
Terrorists: blow up the gondola yard (A) or the furnace of the glass workshop (B).
Counter-Terrorists: you start on the campo between the two.
The bridges are fast and open. The canals are quiet: every one has steps out of the water somewhere.
In the gondola yard a new boat waits on the slip. Pull the winch and it becomes one more bridge.
""", (2816, 2496), top=780, bottom=-300, wall="rosso", floor="paving", roof="tiles", sky="venezia", sun=(255, 226, 186, 130), amb=(204, 204, 206, 420), angle=215, pitch=-40, lamp=(255, 208, 150), longest=3800, budget=1500)
m, kit = w.m, Kit(w)
add = kit.surface

# ------------------------------------------------------------ plaster that has seen many winters; at the foot the bricks look through
STUCCO = {"rosso": ("plastered_wall_03", (172, 88, 62)), "ocra": ("plastered_wall_04", (206, 152, 88)), "rosa": ("plastered_wall_05", (204, 142, 118)), "giallo": ("plastered_wall_03", (216, 180, 116)),
          "crema": ("plastered_wall_04", (218, 188, 138)), "salvia": ("plastered_wall_05", (158, 162, 136))}
brick = F_.dyed("brick_wall_006", (160, 100, 76), 256, 256, keep=.35, contrast=1.15)
for i, (k, (p, rgb)) in enumerate(STUCCO.items()):
    t = F_.dyed(p, rgb, 256, 256, keep=.3, contrast=1.35)
    w.add(k, t, 1.25), w.add(k + "F", F_.blend(t, brick, 3 + i % 2, .5, .12), 1)
w.add("mattone", brick, .9)
add("paving", "stone_embedded_tiles", 256, .9, 1.0, (1, .98, .95))
w.add("istria", F_.dyed("concrete_wall_006", (198, 190, 170), 128, 128, keep=.1, contrast=1.2), .8), add("stone", "concrete_slab_wall", 128, .6, .95, (1.02, 1, .95)), add("tiles", "clay_roof_tiles", 256, 1, 1.05), add("planks", "brown_planks_03", 256, .7, .72, (1.06, 1, .9)), add("beams", "old_planks_02", 256, .9, .62)
add("bed", "damp_sand", 256, 1.4, .72, (.9, 1, .92)), add("terrazzo", "old_mosaic_floor", 256, .7, 1.0), add("cotto", "terracotta_floor_tiles", 256, .8, .85, (1, 1.02, 1.05), .5), add("parquet", "rectangular_parquet", 256, .7, .8, (1.02, .96, .92))
add("white", "white_plaster_rough_01", 256, 1.2, .86, (1, .98, .92)), add("cream", "plastered_wall_02", 256, 1.2, .95, (1, .95, .82)), add("soot", "rough_plaster_brick_02", 256, 1, .62, (1, .95, .9)), add("barn", "weathered_plank_siding", 256, 1, .8)
w.add("paperR", F_.dyed("floral_jacquard", (150, 84, 70), 128, 128, keep=.05, contrast=.6), .5), w.add("paperG", F_.dyed("floral_jacquard", (112, 128, 104), 128, 128, keep=.05, contrast=.6), .5)

SEA, WET, UP = -150, -24, 144
q = lambda x0, y0, x1, y1: [(x0 * 128, y0 * 128), (x1 * 128, y0 * 128), (x1 * 128, y1 * 128), (x0 * 128, y1 * 128)]  # noqa: E731


def out(name, x0, y0, x1, y1, z=0, top=600, **kv):
    w.place(name, q(x0, y0, x1, y1), z, top, **kv)


def shape(name, pts, z=0, top=600, **kv):
    w.place(name, [(x * 128, y * 128) for x, y in pts], z, top, **kv)


def calle(name, *pts, wide=150):
    w.lane(name, [(x * 128, y * 128, 0, wide) for x, y in pts], 600)


def canal(name, *pts):
    w._add(name, [(x * 128, y * 128) for x, y in (pts if len(pts) > 2 else [(pts[0][0], pts[0][1]), (pts[1][0], pts[0][1]), (pts[1][0], pts[1][1]), (pts[0][0], pts[1][1])])], SEA, 600, None, "bed", "sky", 3, 86)


def room(name, x0, y0, x1, y1, z=0, wall="cream", floor="terrazzo", h=120, ceil="beams", **kv):
    w.inside(name, q(x0, y0, x1, y1), z, h if z < UP or h != 120 else 108, wall, floor, ceil, **kv)


def hole(x0, y0, x1, y1, z=0, h=104, tex="istria"):
    w.inside("gap", q(x0, y0, x1, y1), z, h, tex, tex, tex)


def win(side, at, a, b, z, wide=.45):
    """Real window: side x is a wall that runs along x, at = its middle, a..b = through the wall."""
    hole(*((at - wide / 2, a, at + wide / 2, b) if side == "x" else (a, at - wide / 2, b, at + wide / 2)), z + 42, 66)


def stairs(name, pts, wide=88, wall="cream", floor="cotto", h=108, sky=0, **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], sky, wall=wall, floor=floor, ceil="sky" if sky else "beams", h=None if sky else h, **kv)


def riva(x0, y0, x1, y1, way):
    """Stone steps in the canal, along the quay; they climb towards way (0, 90, 180, 270)."""
    c = {0: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 180: [(x1, y1), (x0, y1), (x0, y0), (x1, y0)], 90: [(x1, y0), (x1, y1), (x0, y1), (x0, y0)], 270: [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]}[way]
    w.steps([(x * 128, y * 128) for x, y in c], SEA, 0, "stone", 8)


# ------------------------------------------------------------ canals: none of them is straight for long
canal("rio west", (0, 16), (6, 17), (13.5, 17), (13.5, 19.5), (5.5, 19.5), (0, 18.5)), canal("rio yard", (11, 19.5), (13.5, 27.5))
canal("rio long", (13.5, 25), (19.5, 25), (28, 25), (28, 27.5), (19.5, 27.5), (13.5, 27.5)), canal("rio mid", (25.5, 14.5), (28, 25))
canal("rio east", (28, 14.5), (36, 14.5), (44, 12.5), (44, 15), (36, 17), (28, 17)), canal("rio south", (25.5, 14.5), (25.5, 7), (23.5, 0), (25.75, 0), (27.75, 7), (27.75, 14.5))
canal("rio north", (19.5, 27.5), (21.5, 30.25)), canal("rio north b", (19.5, 31.75), (21.5, 31.75), (21.5, 34), (23.5, 41), (21.5, 41), (19.5, 34))
w.inside("under the house", q(19.5, 30.25, 21.5, 31.75), SEA, UP - 14 - SEA, None, "bed", "beams", rank=3), w.roofway("bridge roof", q(19.5, 30.25, 21.5, 31.75), 272, 600)          # a house stands across the canal
# ------------------------------------------------------------ the south-west island: terrorists
shape("boat campo", ((2, 3.5), (7.5, 2.75), (8.25, 7.5), (2.5, 8.25))), calle("calle a", (7.6, 5.2), (10.5, 5.4), (12, 6.6), (14.5, 6))
calle("calle b", (11.6, 6.2), (11.4, 9.5), (10.4, 13.5)), shape("campo piccolo", ((4, 13), (12.25, 12.75), (12.25, 15.5), (4.4, 15.5))), shape("fondamenta west", ((1, 14.75), (6, 15.5), (14.2, 15.5), (14.2, 17), (6, 17), (1, 16.2)))
shape("campiello", ((14, 4), (17.5, 3.25), (18.75, 7.25), (14.5, 8))), calle("calle c", (18, 5.6), (20.5, 6.1), (22, 7.2), (24.6, 7.5)), shape("fondamenta south", ((22.25, 2), (23.9, 1.4), (25.5, 7), (25.5, 12.5), (24, 12.5), (24, 7.2)))
out("calle d", 15.5, 7.5, 16.75, 12), room("sotoportego", 15.5, 12, 16.75, 14, wall="mattone", floor="paving")
shape("campo del pozzo", ((14, 14), (21.25, 14), (20.5, 19.5), (14, 19.5))), calle("calle e", (16.4, 19), (16.7, 21.5), (17, 24)), out("fondamenta long", 13.5, 23.5, 24, 25), out("fondamenta mid", 24, 17, 25.5, 25), calle("calle f", (20.5, 16.2), (22.6, 16.4), (24.5, 17.7))
# ------------------------------------------------------------ the north-west island: A
shape("fondamenta north", ((1, 18.8), (5.5, 19.5), (11, 19.5), (11, 21), (5.3, 21), (1, 20.3))), calle("calle g", (6, 20.5), (6.4, 22), (6.4, 23.5))
shape("gondola yard", ((4, 23), (11, 23), (11, 29), (10, 30), (4, 30))), w.lane("slip", [(7 * 128, 24.4 * 128, 0, 124), (11 * 128, 24.4 * 128, -42, 124)], 600, floor="planks", rank=4, rise=0)
calle("calle h", (7.2, 29.5), (7.1, 32), (8, 34)), shape("campo alto", ((5, 33.75), (10.75, 33), (11.5, 36.75), (5.5, 37.25))), calle("calle i", (10.8, 35.2), (13, 35.7), (16, 35.6), (20, 35.6)), out("fondamenta yard", 11, 27.5, 19.5, 29)
# ------------------------------------------------------------ the north-east island: counter-terrorists
shape("campiello north", ((21.1, 32.5), (25, 32.5), (26, 36.5), (21.8, 37))), calle("calle j", (25, 34), (27.5, 34.3), (29.5, 33.2), (32, 32.6)), shape("ct campo", ((31.25, 29.5), (36.75, 30), (37.25, 34.75), (31.5, 35.25)))
calle("calle k", (34.6, 30.2), (34.9, 28), (34.2, 26)), shape("market campo", ((32, 21.75), (39.5, 21.25), (40.25, 26), (32, 26.75))), calle("calle l", (36.4, 21.8), (36.7, 20), (37.6, 18))
shape("fondamenta east", ((28, 17), (36, 17), (43, 15.25), (43, 16.8), (36.2, 18.5), (28, 18.5))), out("fondamenta corner", 28, 18.5, 29.5, 31.25), out("fondamenta turn", 21.5, 27.5, 28, 29), calle("calle m", (29.2, 24.7), (30.7, 27.4), (32.6, 24.8), wide=136), calle("calle p", (29.2, 30.6), (31.8, 31))
# ------------------------------------------------------------ the south-east island: B
shape("fondamenta glass", ((28, 13), (35.8, 13), (43, 11.2), (43, 12.75), (36, 14.5), (28, 14.5))), shape("fondamenta fire", ((26.3, 2.2), (28, 2.2), (29.25, 6.2), (29.25, 13), (27.75, 13), (27.75, 7)))
out("calle n", 33.25, 10.25, 34.5, 13.2), out("coal yard", 39.25, 3, 42.5, 8.5), calle("calle o", (41.5, 8.2), (41.2, 10), (42, 11.8))

# ------------------------------------------------------------ B: the glass workshop
room("glass hall", 31, 3, 39, 10, h=268, wall="soot", floor="cotto")
hole(33.5, 10, 34.25, 10.25, 0, 108), room("glass passage", 29.375, 5, 30.875, 6.25, wall="mattone", floor="cotto", h=108), hole(28.8, 5.25, 29.375, 6), hole(30.875, 5.25, 31, 6), hole(39, 6.5, 39.25, 7.25, 0, 108)
hole(39, 4, 39.25, 4.625, UP, 100), stairs("coal steps", [(41.5, 3.4, 0), (39.75, 3.4, UP)], 88, None, "stone", sky=600)
B_ = dict(wall="mattone", floor="bed", ceil="beams")
w.inside("boat house", q(29.5, 10.5, 32.75, 12.75), SEA, 266, "mattone", "bed", "beams", rank=1), w.inside("boat tunnel", q(27.75, 10.75, 29.5, 12.25), SEA, 134, "mattone", "bed", "mattone", rank=1)
room("boat ledge", 32, 10.25, 32.875, 12.875, wall="mattone", floor="stone", h=116, rank=3), hole(32.125, 10, 32.75, 10.25, 0, 104)
w.inside("sky light", q(33.5, 4.5, 36.5, 6), 268, 400, "beams", "beams", "sky", rank=1)

# ------------------------------------------------------------ A: boat shed with a sail loft
room("boat shed", 1, 23.125, 3.875, 29.875, wall="barn", floor="planks", h=128), hole(3.875, 24, 4, 27, 0, 116, "beams"), hole(3.875, 28.5, 4, 29.125)
stairs("shed stairs", [(1.45, 25.25, 0), (1.45, 27.75, UP)], 80, "barn", "planks"), room("sail loft", 1, 27.75, 3.875, 32.5, UP, "barn", "planks"), hole(3.875, 28.3, 4, 29.1, UP + 36, 70, "beams")
room("loft way", 3.875, 31, 6.5, 32, UP, "barn", "planks"), hole(6.5, 31.2, 6.625, 31.8, UP, 96, "beams")

# ------------------------------------------------------------ the bookshop that stands in water, and the flat above it
room("bookshop", 18, 20, 23.375, 23, -16, "white", "terrazzo", 124), hole(17.25, 21, 18, 21.7, -8, 104), hole(20.5, 23, 21.2, 23.5, -8, 104), win("x", 19, 23, 23.5, 0), win("x", 22.4, 23, 23.5, 0)
stairs("shop stairs", [(20.4, 20.4, -16), (22.9, 20.4, UP)]), room("flat landing", 22.9, 20, 23.875, 23, UP, "paperG", "parquet"), room("flat", 18, 21, 22.75, 23.375, UP, "paperG", "parquet"), hole(22.75, 22, 22.9, 22.6, UP)
win("x", 19, 23.375, 23.5, UP), win("x", 21.4, 23.375, 23.5, UP), hole(23.875, 21.5, 24, 22.1, UP, 96)
room("house bridge", 15.75, 21.5, 18, 22.4, UP, "cream", "parquet")
room("painter", 13.75, 20, 15.75, 23.375, UP, "white", "parquet"), win("x", 14.7, 23.375, 23.5, UP), win("y", 21, 13.5, 13.75, UP)

# ------------------------------------------------------------ house between the calli in the south
room("kitchen", 12.5, 8.5, 15.25, 10.75, floor="cotto", wall="white"), hole(11.8, 9.2, 12.5, 9.8), hole(15.25, 9.2, 15.5, 9.8)
stairs("house stairs", [(12.95, 10.75, 0), (12.95, 13, UP)]), room("salone", 13.4, 11, 15.25, 13.875, UP, "paperR", "parquet"), room("house landing", 12.5, 13, 13.5, 13.875, UP, "cream", "parquet"), win("x", 14.6, 13.875, 14, UP)
room("over the arch", 15.25, 12.25, 17, 13.75, UP, "cream", "parquet"), room("library", 17, 9.5, 21, 13.75, UP, "paperR", "parquet"), win("x", 18.5, 13.75, 14, UP), win("x", 20, 13.75, 14, UP)
stairs("library stairs", [(21, 10, UP), (23.5, 10, 0)]), hole(23.5, 9.7, 24, 10.3, 0, 140)

# ------------------------------------------------------------ bakery on the corner of the east quay
room("bakery", 29.75, 19, 31.875, 23.75, wall="white", floor="cotto"), hole(29.5, 21, 29.75, 21.7), hole(31.875, 22.6, 32, 23.3), hole(30.4, 18.5, 31.1, 19)
stairs("bakery stairs", [(31.4, 19.55, 0), (31.4, 21.8, UP)], 80), room("baker's flat", 29.75, 19, 30.95, 23.75, UP, "paperG", "parquet"), room("baker's landing", 30.95, 21.8, 31.875, 23.75, UP, "paperG", "parquet")
win("x", 30.4, 18.5, 19, UP), win("y", 20.2, 29.5, 29.75, UP), win("y", 23, 31.875, 32, UP)

# ------------------------------------------------------------ two houses joined by a bridge over the water
room("net house", 14, 29.25, 19.25, 32, wall="mattone", floor="cotto"), hole(15, 29, 15.7, 29.25), hole(16.5, 32, 17.2, 32.25), room("back room", 14, 32.25, 19.25, 34.75, wall="cream"), hole(15, 34.75, 15.7, 35.3)
stairs("net stairs", [(14.35, 29.6, 0), (14.35, 32.1, UP)], 80), room("weaver", 14, 32.25, 19.25, 34.75, UP, "white", "parquet"), room("upper hall", 16.5, 29.25, 19.25, 32.1, UP, "cream", "parquet"), hole(17.5, 32.1, 18.2, 32.25, UP)
room("bridge room", 19.25, 30.5, 21.75, 31.5, UP, "cream", "parquet"), win("x", 20.5, 30.25, 30.5, UP), win("x", 20.5, 31.5, 31.75, UP)
room("captain's room", 21.75, 29.25, 25, 32.25, UP, "paperR", "parquet"), win("x", 23, 29, 29.25, UP), stairs("captain's stairs", [(25, 29.8, UP), (27.5, 29.8, 0)]), hole(27.5, 29.45, 28, 30.1, 0, 140)
win("x", 17.6, 29, 29.25, UP), win("x", 18, 34.75, 35.1, UP)

# ------------------------------------------------------------ steps out of the water
riva(6.2, 17, 8.7, 17.75, 180)
riva(6, 18.75, 8.5, 19.5, 0), riva(18, 25, 20.5, 25.75, 0), riva(22, 26.75, 24.5, 27.5, 180), riva(25.5, 19.75, 26.25, 22.25, 270), riva(27.25, 22.75, 28, 24.75, 90), riva(29.8, 16.25, 32.3, 17, 0), riva(30, 14.5, 32.5, 15.25, 180)
riva(30, 11.9, 32, 12.75, 0), riva(27, 8.75, 27.75, 10.5, 270), riva(25.5, 9.5, 26.25, 12, 270), riva(20.75, 32.5, 21.5, 34.5, 270)

# ------------------------------------------------------------ whose house is where
for x, y, t in ((5, 1.5, "giallo"), (1, 5, "rosa"), (9.5, 3.5, "rosso"), (12, 3.5, "ocra"), (5, 10.5, "ocra"), (9, 10.5, "crema"), (3, 14, "rosso"), (1.5, 11, "rosa"), (13.3, 14.3, "giallo"), (13.8, 11, "rosa"), (13.5, 8, "rosa"), (16.2, 2, "crema"), (19.5, 4.5, "rosso"), (22, 5, "giallo"),
                (19, 9, "ocra"), (19, 12, "ocra"), (22.5, 10, "salvia"), (22.5, 13.5, "rosa"), (24.8, 13.5, "rosso"), (22, 18.5, "crema"), (23, 18, "rosso"), (20.5, 21.5, "giallo"), (14.8, 21.5, "rosso"), (18.5, 21, "giallo"),
                (2, 22, "ocra"), (9, 22, "rosa"), (1, 27, "mattone"), (3, 31, "mattone"), (10, 31.5, "crema"), (5, 32, "mattone"), (3.5, 35, "giallo"), (8, 39, "rosso"), (12.5, 32, "rosso"), (13, 38, "ocra"), (16.5, 31, "rosa"), (16.5, 33.5, "rosa"), (17, 38, "crema"),
                (23.5, 31, "crema"), (26.5, 31, "crema"), (23, 39, "rosso"), (28, 36, "giallo"), (29, 32.4, "rosso"), (34, 37, "ocra"), (38.5, 32, "rosa"), (38, 28, "crema"), (32, 28, "ocra"), (30.8, 27, "rosa"), (41.5, 24, "rosso"), (39, 20, "giallo"), (34, 20, "rosso"), (30.8, 21, "ocra"),
                (44, 16, "crema"), (31, 9, "mattone"), (35, 11.5, "mattone"), (31, 11.5, "mattone"), (38, 11.5, "ocra"), (43.5, 11, "rosso"), (35, 2, "mattone"), (40, 1.5, "rosa"), (43.5, 6, "crema"), (26.6, .3, "ocra"), (30, 1.5, "ocra"), (30.2, 4, "mattone"), (30.2, 8, "mattone"), (40, 10.5, "ocra"),
                (20.5, 41, "rosso"), (.2, 18.2, "rosso")):
    w.quarter(x * 128, y * 128, (t, t + "F", 60) if t != "mattone" else t)
w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1)

# ------------------------------------------------------------ teams, sites
T0, C0 = w.P(4.3 * 128, 5.4 * 128), w.P(24.85 * 128, 28.25 * 128)
for n, (x, y), z, t, yaw, X_, Y_ in (("T", T0, 0, 1, 0, (-150, -50, 50, 150), (-120, -40, 40, 120)), ("CT", C0, 0, 2, 180, range(-332, 340, 95), (-38, 38))):      # the counter-terrorists stand in two rows on the quay
    w.spawns(t, [x + d for d in X_], [y + d for d in Y_], z, yaw, (x + min(X_) - 90, y + min(Y_) - 60, z, x + max(X_) + 90, y + max(Y_) + 60, z + 160))
    w.meta["starts"][n] = (x, y, z)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "GONDOLAS", (6.6, 26.6), 0, (2.6, 2.6)), ("B", "GLASS", (35, 6.5), 0, (3.4, 2.8))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("campo piccolo", 8, 14.2, 0), ("campiello", 16, 5, 0), ("campo del pozzo", 15.2, 17.5, 0), ("fondamenta long", 20, 24.3, 0), ("fondamenta south", 24.7, 8, 0), ("fondamenta north", 8, 20.2, 0), ("campo alto", 8, 35.6, 0), ("fondamenta yard", 13, 28.2, 0), ("campiello north", 24, 33.6, 0),
                   ("market campo", 34, 25.5, 0), ("fondamenta east", 34.8, 17.8, 0), ("fondamenta glass", 35, 13.8, 0), ("fondamenta corner", 28.8, 26.5, 0), ("coal yard", 41, 7.5, 0), ("bookshop", 20, 21.6, -16), ("flat", 20, 22.2, UP), ("painter", 14.8, 22, UP), ("library", 19, 12, UP), ("salone", 14.4, 12.3, UP),
                   ("bakery", 30.4, 22, 0), ("net house", 17.5, 30.6, 0), ("bridge room", 20.5, 31, UP), ("sail loft", 2.4, 30, UP), ("captain's room", 23, 31, UP)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.steps_drawn = True
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
