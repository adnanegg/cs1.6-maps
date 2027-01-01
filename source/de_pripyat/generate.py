"""de_pripyat: a Soviet town that was left in one afternoon. Panel blocks on a grid of 128 units, so that painted windows and real ones always meet."""
import math
import sys
import numpy as np
from town import Town
from wild import *
import assets as A
import photo as F_
from kit import Kit
from streets import Dress

F_.install()
w = Town("de_pripyat", "Pripyat", """
Terrorists: blow up the drained swimming pool (A) or the bumper cars in the funfair (B).
Counter-Terrorists: you start at the fire station, between the two.
The overgrown garden behind the school is the shortest way from A to B. It still makes the dosimeters tick, and everybody hears that.
""", (2560, 2432), top=780, bottom=-300, wall="panelA", floor="asphalt", roof="tar", sky="pripyat", sun=(255, 236, 206, 120), amb=(184, 194, 208, 420), angle=52, pitch=-42, lamp=(226, 232, 226), longest=3200, budget=1500)
m, kit = w.m, Kit(w)
add = kit.surface
import soviet as V  # noqa: E402

# ------------------------------------------------------------ surfaces, all photographs; facades repeat every 256 units, one window per 128
w.add("panelA", V.panel("concrete_wall_006", (1.0, 1.0, 1.0), 1.12, seed=1, glass=False), 1)
w.add("panelB", V.panel("concrete_wall_004", (1.04, 1, .92), 1.15, seed=2, glass=False, tile=(98, 116, 122)), 1)
w.add("panelC", V.panel("painted_plaster_wall", (1.0, .96, .86), .86, seed=3, glass=False, tile=(134, 108, 90)), 1)
w.add("brickW", V.panel(("brick_wall_006", (172, 166, 152)), (1, 1, 1), 1, seed=4, glass=False), 1)
w.add("baseA", V.panel("concrete_wall_006", (.86, .86, .86), 1.0, seed=5, glass=False), 1)
w.add("baseC", V.panel("concrete_wall_004", (.80, .84, .86), 1.0, seed=6, glass=False), 1)
w.add("poolwall", V.panel(("brick_wall_006", (164, 162, 154)), (1, 1, 1), 1, tile=(88, 122, 130), seed=7, glass=False), 1)
w.add("shopwall", V.panel("concrete_wall_004", (1, 1, .96), 1.1, seed=8, tile=(128, 104, 80), glass=False), 1)
add("asphalt", "asphalt_02", 512, .8, 1.0, (1.06, 1, .94)), add("pavers", "concrete_pavers", 256, .5, 1.2, (1.04, 1, .95)), add("leaves", "forest_leaves_02", 512, .8, .92), add("tar", "asphalt_02", 256, 1.4, .8, (1.05, 1, .95))
add("boards", "old_planks_02", 256, .8, 1.05), add("concrete", "concrete_wall_006", 256, 1, 1.25), add("ceilw", "painted_plaster_wall", 256, 1.4, .86, (1, .99, .94)), add("parquet", "rectangular_parquet", 256, .7, .86, (1.02, .96, .95), .8), add("lino", "linoleum_brown", 128, 1, .82)
add("checker", "square_tiles", 256, .7, 1.05), add("tilewhite", "long_white_tiles", 256, .6, .92), add("plain", "painted_plaster_wall", 256, 1.2, .95, (1, .99, .9)), add("paper", "decrepit_wallpaper", 256, 1, 1.35, (1.06, 1, .84))
add("duct", "concrete_wall_006", 256, .8, .9, (.96, 1, .96)), add("ductfloor", "concrete_floor_worn_001", 256, .8, 1.25), add("steelfloor", "rusty_metal_02", 128, .8, .75, (.95, 1, 1.06), .4)
w.add("pooltile", F_.dyed("long_white_tiles", (134, 174, 176), 256, 256, keep=.25, contrast=1.3), .5)
w.add("poolfloor", F_.dyed("square_tiled_wall", (146, 178, 178), 256, 256, keep=0, contrast=.35), .6)
w.add("oilgreen", V.halfpaint((96, 124, 104)), .75), w.add("oilblue", V.halfpaint((94, 124, 138)), .75), w.add("oilpink", V.halfpaint((150, 112, 96)), .75), w.add("oilochre", V.halfpaint((156, 136, 92)), .75)
w.add("paperB", F_.dyed("floral_jacquard", (164, 148, 112), 128, 128, keep=.05, contrast=.55), .5), w.add("paperG", F_.dyed("floral_jacquard", (134, 138, 112), 128, 128, keep=.05, contrast=.55), .5)

GREEN, BLUE, PINK, OCHRE = ("plain", "oilgreen", 56), ("plain", "oilblue", 56), ("plain", "oilpink", 56), ("plain", "oilochre", 56)
q = lambda x0, y0, x1, y1: [(x0 * 128, y0 * 128), (x1 * 128, y0 * 128), (x1 * 128, y1 * 128), (x0 * 128, y1 * 128)]  # noqa: E731


def out(name, x0, y0, x1, y1, z=0, top=640, **kv):
    w.place(name, q(x0, y0, x1, y1), z, top, **kv)


def room(name, x0, y0, x1, y1, z=0, wall=GREEN, floor="lino", h=112, ceil="ceilw", **kv):
    w.inside(name, q(x0, y0, x1, y1), z, h, wall, floor, ceil, **kv)


def hole(x0, y0, x1, y1, z=0, h=100, tex="concrete"):
    """Doorway or gap in a wall."""
    w.inside("gap", q(x0, y0, x1, y1), z, h, tex, tex, tex)


def win(side, bay, a, b, z):
    """Real window in a bay of 128: side x means a wall that runs along x."""
    hole(*((bay + .25, a, bay + .75, b) if side == "x" else (a, bay + .25, b, bay + .75)), z + 44, 64)


def stairs(name, pts, wide=96, wall=GREEN, floor="concrete", h=108, sky=0, **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], sky, wall=wall, floor=floor, ceil="sky" if sky else "ceilw", h=None if sky else h, **kv)


# ------------------------------------------------------------ streets and courts
out("bus station", 26, 1, 34, 7)
out("street a", 20, 2, 26, 4), out("street b", 18, 2, 20, 6), out("street c", 16, 4.75, 18, 6)
out("playground", 10, 3.5, 16, 8.5, floor="leaves")
room("archway", 12, 8.5, 13.5, 10.5, wall="concrete", floor="asphalt", ceil="concrete", h=116)
out("alley west", 8, 5, 10, 7), out("alley west2", 7.5, 7, 9, 10.5)
out("pool plaza", 8, 10.5, 16, 12.5, floor="pavers"), out("plaza corner", 16, 10.5, 17, 12, floor="pavers")
out("west a", 4, 11, 8, 12.5), out("west b", 4, 12.5, 5.5, 17), out("west c", 5, 15.5, 6.5, 24), out("west d", 4, 24, 6.5, 26)
stairs("west steps", [(5, 26, 0), (5, 29, 128)], 256, None, "pavers", sky=640)
out("west e", 4, 29, 6, 31.5, 128), out("west f", 6, 30, 9, 33, 128)
out("north street", 9, 31.5, 15, 33.5, 128)
stairs("north steps", [(11, 28.5, 0), (11, 31.5, 128)], 256, None, "pavers", sky=640)
out("north yard", 10, 26, 12, 28.5)
out("pool yard", 9, 20.5, 16.25, 26, floor="leaves"), out("yard gap", 16.25, 22.5, 17, 24.5, floor="leaves")
out("boulevard", 17, 11, 21.5, 14, floor="pavers"), out("boulevard b", 21.5, 12.5, 23, 14, floor="pavers"), out("boulevard c", 23, 11, 26.25, 14, floor="pavers")
out("alley", 17, 14, 18, 22.5)
out("garden", 17, 22.5, 22.75, 27.5, floor="leaves"), out("garden b", 22.75, 22.5, 24, 24.75, floor="leaves"), out("garden c", 22.75, 27, 24, 27.5, floor="leaves"), out("garden d", 24, 22.5, 25, 27.5, floor="leaves")
w.roofway("transformer", q(22.75, 24.75, 24, 27), 168, 640)                                # hut that closes the view from the park to the pool yard
stairs("garden steps", [(25, 26.5, 0), (27, 26.5, 128)], 256, "concrete", "concrete", h=84)          # under the house: open to the sky it would show the pool roof from the park
stairs("station steps", [(19.5, 27.5, 0), (19.5, 29.5, 128)], 192, None, "concrete", sky=640)
out("fire station", 15, 29.5, 22, 31, 128), out("fire station b", 15, 31, 17.5, 33.5, 128), out("fire station c", 19, 31, 22, 33.5, 128), out("fire station d", 15, 33.5, 22, 36.5, 128)          # what stands between them is the hose tower
out("north road", 22, 31, 27, 33, 128)
out("square", 26.25, 11, 32, 17, floor="pavers")
out("street d", 29, 7, 31, 11), out("street e", 28.5, 17, 30.5, 20.5), out("street f", 30.5, 18.5, 32.5, 20.5), out("street g", 31, 20.5, 33, 23)
stairs("park steps", [(32, 23, 0), (32, 25.5, 128)], 256, None, "pavers", sky=640)
out("park gate", 31, 25.5, 33, 26, 128, floor="pavers")
out("park", 27, 26, 33, 33, 128, floor="pavers", top=768), out("rides", 31, 27, 37, 34, 128, floor="pavers", top=768)
out("post yard", 28, 33, 30, 36.5, 128)
out("garages a", 34, 3, 37, 5), out("garages b", 35, 5, 37, 12), out("garages c", 32, 12, 35, 14), out("garages d", 35, 12, 37, 15)

# ------------------------------------------------------------ A: the swimming pool
P_ = dict(wall=("tilewhite", "pooltile", 72), floor="checker")
room("foyer", 10, 12.625, 13, 13.75, wall=OCHRE, floor="checker")
hole(11.125, 12.5, 12.125, 12.625, 0, 104), hole(10.25, 13.75, 11, 13.875), win("x", 10, 12.5, 12.625, 0), win("x", 12, 12.5, 12.625, 0)
stairs("pool stairs", [(13, 13.125, 0), (15.375, 13.125, 128)], wall=OCHRE)
room("pool landing", 15.375, 12.75, 16, 13.875, 128, OCHRE, "checker")
room("hall", 9, 15, 16, 19.875, h=240, ceil="concrete", **P_)
room("under stand", 9, 13.875, 16, 15, ceil="concrete", **P_)
room("stand", 9, 13.875, 16, 15, 128, ceil="concrete", wall="tilewhite", floor="concrete")
B_ = dict(wall="pooltile", floor="poolfloor", ceil="concrete", rank=3)
room("shallow end", 10, 15.75, 11.5, 19, -56, h=296, **B_)
w.lane("pool slope", [(13 * 128, 17.375 * 128, -144, 416), (11.5 * 128, 17.375 * 128, -56, 416)], 0, wall="pooltile", floor="poolfloor", ceil="concrete", h=296, rank=3, rise=0)
room("deep end", 13, 15.75, 15.25, 19, -144, h=384, **B_)
room("roof light a", 10.25, 16.5, 11.25, 18.25, -56, h=330, **{**B_, "ceil": "sky", "rank": 5}), room("roof light b", 13.5, 16.5, 14.75, 18.25, -144, h=420, **{**B_, "ceil": "sky", "rank": 5})
for x in (10, 11, 13, 14):
    hole(x + .125, 19.875, x + .875, 20.5, 44, 172)
hole(12.25, 19.875, 12.75, 20.5, 0, 104)
room("changing room", 7.125, 16, 8.75, 18, wall=BLUE, floor="checker"), room("showers", 7.125, 18.125, 8.75, 19.75, wall=("tilewhite", "pooltile", 72), floor="checker")
hole(6.5, 16.5, 7.125, 17, 0, 104), hole(8.75, 16.25, 9, 16.875), hole(8.75, 19, 9, 19.5), hole(7.5, 18, 8, 18.125)
D = dict(wall="duct", floor="ductfloor", ceil="duct")
room("filter room", 15.875, 16, 17.5, 18.25, -144, h=120, **D)
hole(15.25, 16.75, 15.875, 17.375, -144, 80)
w.roofway("pool roof", q(7, 12.5, 17, 20.5), 256, 640)
hole(16, 14.125, 17, 14.75, 128, 104), hole(18, 14.125, 18.125, 14.75, 128, 104)                    # covered way to the school, over the alley

# ------------------------------------------------------------ school no. 3
S_ = dict(floor="lino")
room("school hall", 20.125, 14.125, 22.875, 16.875, floor="checker"), hole(21.125, 14, 21.875, 14.125, 0, 104), hole(20.75, 16.875, 22.25, 17), win("x", 20, 14, 14.125, 0), win("x", 22, 14, 14.125, 0)
stairs("school stairs", [(22.875, 14.5, 0), (23.25, 14.5, 0), (25.25, 14.5, 128)])
room("canteen", 23, 15, 25.875, 16.875, wall=BLUE, floor="checker"), hole(22.875, 15.5, 23, 16), hole(24.5, 16.875, 25, 17), hole(25.875, 15.5, 26.25, 16)
room("lower corridor", 18.125, 17, 25.875, 17.875), hole(18, 17.25, 18.125, 17.75)
room("gym", 18.125, 18, 21.875, 21.875, h=240, wall=("plain", "oilochre", 72), floor="parquet"), hole(19, 17.875, 19.5, 18), hole(20, 17.875, 21.5, 18, 128, 100), hole(19.5, 21.875, 20.25, 22.5, 0, 108)
hole(20.75, 21.875, 21.625, 22.5, 128, 90)
room("class a", 22, 18, 25.875, 20.5, wall=OCHRE), hole(23, 17.875, 23.5, 18), room("class b", 22, 20.625, 25.875, 22.375, wall=PINK), hole(24.375, 20.5, 24.875, 20.625)
for b in (22, 23, 24):
    win("x", b, 22.375, 22.5, 0), win("x", b, 22.375, 22.5, 128)
room("school landing", 25.25, 14.125, 25.875, 17, 128), room("upper corridor", 18.125, 17, 25.875, 17.875, 128)
room("physics", 18.125, 14.125, 21.875, 16.875, 128, wall=OCHRE), hole(20.5, 16.875, 21, 17, 128), win("x", 19, 14, 14.125, 128), win("x", 20, 14, 14.125, 128)
room("mask room", 22.125, 15, 25.125, 16.875, 128, wall=PINK), hole(23, 16.875, 23.5, 17, 128), hole(21.875, 15.5, 22.125, 16.125, 128, 84)
room("teachers", 22, 18, 25.875, 20.5, 128, wall=BLUE, floor="parquet"), hole(24.5, 17.875, 25, 18, 128), room("library", 22, 20.625, 25.875, 22.375, 128, wall=GREEN, floor="parquet"), hole(22.75, 20.5, 23.25, 20.625, 128)
w.inside("roof hatch", q(25.375, 21.875, 25.875, 22.375), 128, 300, "plain", "parquet", "sky", rank=5)
w.roofway("school roof", [(x * 128, y * 128) for x, y in ((18, 14), (26, 14), (26, 22.5), (22.5, 22.5), (22.5, 19.5), (18, 19.5))], 256, 640)          # the block over the gym is higher: it closes the view from the park to the pool roof

# ------------------------------------------------------------ flats between the bus station and the boulevard
room("stair hall", 18.125, 6.125, 20.375, 7.5, floor="checker"), hole(18.5, 6, 19.25, 6.125, 0, 104)
stairs("flat stairs", [(20.375, 6.75, 0), (22.5, 6.75, 128)])
room("flat hall", 22.5, 6.25, 23.25, 10.875, 128, wall=GREEN)
room("living room", 19.375, 8, 22.375, 10.875, 128, wall="paperB", floor="parquet"), hole(22.375, 9, 22.5, 9.5, 128), room("kitchen", 17.125, 8, 19.25, 10.875, 128, wall=("plain", "tilewhite", 60)), hole(19.25, 9, 19.375, 9.625, 128, 88)
room("flat east", 23.375, 8, 25.875, 10.875, 128, wall="paperG", floor="parquet"), hole(23.25, 9.5, 23.375, 10, 128), room("bedroom", 23.375, 4.125, 25.875, 7.875, 128, wall="paper", floor="parquet"), hole(24.5, 7.875, 25, 8, 128)
room("empty flat", 18.125, 7.625, 21.375, 10.875, wall="paper", floor="parquet"), hole(19, 7.5, 19.5, 7.625), hole(20.25, 10.875, 20.75, 11)
win("x", 19, 10.875, 11, 0), win("x", 19, 10.875, 11, 128), win("x", 17, 10.875, 11, 128), hole(20.25, 10.875, 20.75, 11, 128), win("x", 24, 10.875, 11, 128), win("x", 24, 4, 4.125, 128), win("y", 5, 25.875, 26, 128)

# ------------------------------------------------------------ flats between the square and the park
room("house hall", 26.5, 18.125, 28.375, 19.75, wall=BLUE, floor="checker"), hole(28.375, 18.75, 28.5, 19.25, 0, 104)
stairs("house stairs", [(27.5, 19.75, 0), (27.5, 21.75, 128)], wall=BLUE), room("house landing", 26.25, 21.75, 28.375, 22.75, 128, wall=BLUE)
room("big flat", 27.125, 22.875, 30.375, 24.375, 128, wall="paperG", floor="parquet"), hole(27.5, 22.75, 28, 22.875, 128), room("park flat", 27.125, 24.5, 30.375, 25.875, 128, wall="paperB", floor="parquet"), hole(29, 24.375, 29.5, 24.5, 128)
hole(28, 25.875, 28.5, 26, 128), win("x", 29, 25.875, 26, 128)

# ------------------------------------------------------------ food shop
room("shop", 33.125, 15.125, 36.875, 18.875, wall=("plain", "tilewhite", 72), floor="checker"), hole(35.5, 15, 36.5, 15.125, 0, 104)
room("store room", 33.125, 19, 36.875, 21.875, wall=GREEN, floor="ductfloor"), hole(34, 18.875, 34.5, 19), win("y", 21, 33, 33.125, 0)
stairs("shop stairs", [(36.25, 21.875, 0), (36.25, 24.25, 128)]), room("shop office", 33.5, 24.25, 36.875, 26.875, 128, wall=OCHRE)
hole(35, 26.875, 35.5, 27, 128), win("x", 34, 26.875, 27, 128), win("y", 24, 33, 33.5, 128)

# ------------------------------------------------------------ post office
room("post office", 22.125, 34.25, 24.875, 36.375, 128, wall=OCHRE, floor="checker"), hole(22, 35, 22.125, 35.75, 128, 104), room("sorting room", 25, 34.25, 27.875, 36.375, 128, wall=GREEN), hole(24.875, 34.75, 25, 35.25, 128), hole(27.875, 35.25, 28, 35.75, 128, 104)
win("x", 23, 33, 34.25, 128)

# ------------------------------------------------------------ the heating ducts under the town
T_ = dict(wall="duct", floor="ductfloor", h=104)
w.lane("duct steps", [(26 * 128, 5.5 * 128, 0, 96), (24 * 128, 5.5 * 128, -144, 96)], 0, ceil="duct", wall="duct", floor="ductfloor", h=104)
w.lane("duct a", [(x * 128, y * 128, -144, 100) for x, y in ((24, 5.5), (22, 7.5), (21.5, 10), (20, 13), (19.5, 16), (17.5, 17.125))], 0, ceil="duct", **T_)
w.lane("duct b", [(x * 128, y * 128, -144, 100) for x, y in ((19.5, 16), (20.5, 20), (22.75, 24), (25, 26.25), (28, 27.25), (29.25, 28.5))], 0, ceil="duct", **T_)
w.lane("duct c", [(29.25 * 128, 28.5 * 128, -144, 100), (29.25 * 128, 31 * 128, 0, 100)], 0, ceil="duct", **T_)
room("wheel engine", 28.25, 31, 30.25, 32.5, 0, h=112, **D)
w.inside("wheel shaft", q(29.125, 31.875, 29.75, 32.5), 0, 440, "duct", "ductfloor", "sky", rank=5)
room("duct niche", 21.5, 24.25, 22.75, 24.875, -144, h=104, **D)
w.inside("garden shaft", q(21.5, 24.25, 22, 24.875), -144, 400, "duct", "ductfloor", "sky", rank=5)

# ------------------------------------------------------------ whose house is where
for x, y, t in ((12, 16.5, "poolwall"), (8, 15, "poolwall"), (16, 19, "poolwall"), (16, 13.5, "poolwall"), (8, 19.5, "poolwall"), (22, 18, "brickW"), (19, 15, "brickW"), (25, 15, "brickW"), (19, 21.5, "brickW"), (24.5, 21.5, "brickW"), (22, 21.5, "brickW"), (22, 15, "brickW"),
                (22, 8, "panelB"), (19, 9, "panelB"), (25, 9, "panelB"), (25, 5, "panelB"), (19, 7, "panelB"), (22, 5, "panelB"), (28, 9, "panelA"), (33, 9, "panelA"), (30, .3, "panelA"), (23, 1, "panelA"), (17, 1.5, "panelC"), (13, 2.5, "panelC"), (17, 8, "panelC"),
                (9, 3.5, "panelA"), (7, 6, "panelA"), (11, 9.5, "panelC"), (15, 9.5, "panelC"), (6.5, 9.5, "panelA"), (3, 12, "panelB"), (3, 17, "panelB"), (4, 20, "panelA"), (3, 26, "panelA"), (8, 23, "panelC"), (7.5, 27.5, "panelC"), (3, 30, "panelB"), (8, 34.5, "panelB"),
                (13.5, 28.5, "panelA"), (8.2, 29.2, "panelC"), (15, 27.5, "panelA"), (12, 35, "panelB"), (14, 35.5, "shopwall"), (18, 37.5, "shopwall"), (23, 29, "panelB"), (25, 29.5, "panelB"), (22.5, 28.5, "panelB"), (18.2, 32.2, "brickW"), (23.4, 25.9, "shopwall"), (24, 34.5, "panelC"), (27, 35, "panelC"), (28.5, 22, "panelC"),
                (27.5, 19, "panelC"), (29, 25, "panelC"), (31.5, 35, "panelA"), (34, 35, "panelA"), (38, 30, "panelB"), (35, 17, "shopwall"), (34, 20, "shopwall"), (33.5, 16, "shopwall"), (35, 25, "panelA"), (32, 9, "panelA"), (35.5, 1.5, "panelB"), (33.5, 8, "panelA"), (38, 7, "panelC"), (38, 13, "panelC"), (31.5, 17.8, "shopwall")):
    w.quarter(x * 128, y * 128, {"panelA": ("panelA", "baseA", 128), "panelC": ("panelC", "baseC", 128)}.get(t, t))
w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1)

# ------------------------------------------------------------ teams, sites
T0, C0 = w.P(32.6 * 128, 3.7 * 128), w.P(18.7 * 128, 30.2 * 128)                      # the crew lines up before the fire station, not behind its tower: that is what gives them 5 s at the pool
for n, (x, y), z, t, yaw, dx, dy in (("T", T0, 0, 1, 100, (-150, -50, 50, 150), (-120, -40, 40, 120)), ("CT", C0, 128, 2, 270, (-245, -175, -105, -35, 35, 105, 175, 245), (-40, 40))):
    w.spawns(t, [x + d for d in dx], [y + d for d in dy], z, yaw, (x - 300, y - 300, z, x + 300, y + 300, z + 160))
    w.meta["starts"][n] = (x, y, z)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "POOL", (14.1, 17.375), -144, (1.7, 2.5)), ("B", "FUNFAIR", (34.25, 30.75), 128, (3.0, 2.3))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("playground", 12, 6, 0), ("pool plaza", 11, 11.5, 0), ("west street", 5.75, 20, 0), ("pool yard", 13, 23, 0), ("garden", 21, 26, 0), ("boulevard", 19, 12.5, 0), ("square", 29, 14, 0), ("park", 28, 27.5, 128), ("rides", 34, 28, 128), ("north road", 24, 32, 128),
                   ("school hall", 21.5, 15.5, 0), ("gym", 20, 20, 0), ("physics", 20, 15.5, 128), ("mask room", 23.5, 16, 128), ("library", 24, 21.5, 128), ("stand", 12, 14.4, 128), ("living room", 21, 9.5, 128), ("bedroom", 24.5, 6, 128), ("shop", 35, 17, 0),
                   ("shop office", 35, 25.5, 128), ("big flat", 29, 23.6, 128), ("post office", 23.5, 35.3, 128), ("filter room", 16.7, 17, -144), ("wheel engine", 28.8, 31.6, 0), ("school roof", 22, 18, 256), ("pool roof", 8.5, 16, 256), ("garages", 36, 9, 0), ("changing room", 8, 17, 0), ("north street", 12, 32.5, 128)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.carve_town()
for x, y, a, z0, z1 in ((29.45, 32.2, 90, 0, 128), (21.75, 24.55, 180, -144, 0), (25.6, 22.1, 0, 128, 256), (15.7, 21, 270, 0, 256), (10.5, 17.4, 180, -56, 0), (14.6, 18.7, 90, -144, 0), (14.2, 16.2, 270, -144, 0)):
    w.rungs(x * 128, y * 128, a, z0, z1)
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
