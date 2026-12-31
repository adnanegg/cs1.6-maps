"""de_tidemark: a harbour whose sea runs out and comes back during the round. Low water: dry sand between the shores. High water: chest-deep flats, a flooded
gully and floating bridges. Plan in cells of 128 units."""
import math
import sys
import shapely
from PIL import Image
from shapely.geometry import Point, Polygon
from town import Town
from wild import *
import photo as F_
import skyland as S
import tide
from streets import Dress

F_.install()
F, G, HIGH, LOW, WALL, LOFT = -64, -168, -8, -146, 136, 152                  # sand flats, gully, high and low water, rampart, roofs
w = Town("de_tidemark", "Tidemark", """
Terrorists: blow up the sea fort (A) or the tide mill (B).
Counter-Terrorists: you start at the customs yard.
The round begins at low water: walk across the sand. After 45 seconds the sea
comes back: the flats are slow to wade, the gully is deep enough to dive,
and the floating bridges to the fort rise into place. A minute later it leaves again.
""", (20 * 128, 18 * 128), top=700, bottom=-490, wall="lime", floor="pave", roof="slate", sky="tidemark", sun=(255, 236, 204, 158), amb=(170, 196, 226, 180), angle=215, pitch=-42, lamp=(255, 210, 150), longest=3900, budget=1650)
m = w.m
w.flow = True


def half(im):
    """the same picture twice as fine: smaller stones without more polygons"""
    q, o = im.convert("RGB").resize((256, 256), Image.LANCZOS), Image.new("RGB", (512, 512))
    for x in (0, 256):
        for y in (0, 256):
            o.paste(q, (x, y))
    return o


stone = half(F_.dyed("coral_stone_wall", (186, 164, 138), 512, 512, keep=.35, contrast=1.05))
w.add("seawall", stone, 1.3)
w.add("fort", F_.dyed("medieval_wall_01", (190, 166, 134), 512, 512, keep=.3, contrast=1.0), 1.4)
w.add("weed", F_.blend(half(F_.dyed("coral_stone_wall", (92, 88, 66), 512, 512, keep=.2, contrast=1.1)), F_.dyed("mossy_rock", (70, 84, 44), 512, 512, keep=.35, contrast=1.1), 5, .5, .3), 1.3)
w.add("lime", F_.dyed("white_rough_plaster", (222, 216, 202), 512, 512, keep=.15, contrast=.45), 1.5)
w.add("butter", F_.dyed("plastered_wall_03", (222, 194, 138), 512, 512, keep=.12, contrast=1), 1.5)
w.add("rose", F_.dyed("plastered_wall_03", (204, 142, 118), 512, 512, keep=.12, contrast=1), 1.5)
w.add("wetsand", F_.blend(F_.dyed("damp_sand", (158, 138, 108), 512, 512, keep=.35, contrast=1.1), F_.dyed("coast_sand_01", (178, 156, 122), 512, 512, keep=.35, contrast=1), 6, .5, .35), 2)
w.add("sand", F_.dyed("coast_sand_rocks_02", (206, 184, 146), 512, 512, keep=.35, contrast=.9), 2)
w.add("mud", F_.dyed("coast_sand_01", (112, 98, 74), 512, 512, keep=.35, contrast=1.1), 2)
w.add("pave", F_.dyed("patterned_cobblestone", (168, 154, 134), 512, 512, keep=.3, contrast=.8), 1.4)
w.add("flags", F_.dyed("stone_embedded_tiles", (172, 158, 136), 256, 256, keep=.3), 1.4)
w.add("slate", F_.dyed("roof_planks", (96, 106, 120), 256, 256, contrast=.45), 1)
w.add("planks", F_.dyed("weathered_planks", (164, 142, 112), 256, 256, keep=.2), .8)
w.add("timber", F_.dyed("weathered_brown_planks", (112, 88, 66), 128, 256, keep=.2, turn=1), .8)
w.add("scrollsea", tide.water(), 4)
w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1)
U = lambda p: [(x * 128, y * 128) for x, y in p]  # noqa: E731
ngon = lambda x, y, r, n=8, o=.5: [(x + r * math.cos((i + o) * math.tau / n), y + r * math.sin((i + o) * math.tau / n)) for i in range(n)]  # noqa: E731
WET, DEEP = (None, "weed", 60), ("weed", "weed", 40)


def place(name, pts, z=0, top=None, **kv):
    return w.place(name, U(pts), z, top or z + 290, **kv)


def lane(name, *pts, wide=250, top=290, **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], top, **kv)


def tunnel(name, *pts, wide=120, h=84, wall="weed", floor="mud", ceil="weed", **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], 0, wall=wall, floor=floor, ceil=ceil, h=h, rise=0, rank=.9, **kv)


def room(name, x0, y0, x1, y1, z=0, h=136, wall="lime", floor="planks", ceil="planks", **kv):
    w.inside(name, U([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), z, h, wall, floor, ceil, **kv)


def door(x0, y0, x1, y1, z=0, wide=80, h=108, **kv):
    w.lane("door", [(x0 * 128, y0 * 128, z, wide), (x1 * 128, y1 * 128, z, wide)], 0, wall="timber", floor="flags", ceil="timber", h=h, rank=.8, **kv)


# ------------------------------------------------------------ the bay, in four parts round the fort
FX, FY = 21.5, 20.6
BAY = Polygon([(8.6, 14), (12.5, 11), (16, 9.8), (24, 9.6), (30.5, 10), (31.2, 14), (30.6, 18), (31.6, 22), (30, 26.6), (27, 28.9), (16, 28.9), (12.8, 28.6), (9.6, 26), (8.4, 20)]).difference(Polygon(ngon(FX, FY, 5.5)))
c0 = (FX, FY)
for n, wedge in (("south flat", [c0, (9, 5), (34, 5), c0]), ("east flat", [c0, (34, 5), (36, 33), c0]), ("north basin", [c0, (36, 33), (7, 33), c0]), ("west flat", [c0, (7, 33), (3, 20), (9, 5), c0])):
    g = shapely.set_precision(BAY.intersection(Polygon(wedge)), 1 / 32)
    g = max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    place(n, list(g.exterior.coords)[:-1], F, 290, wall=WET, floor="wetsand")
GULLY = dict(wall=DEEP, floor="mud", rank=3)
lane("gully", (8, 15.6, G), (11.6, 14.9, G), (13.6, 14.3, G), (17.4, 12.7, G), (22.4, 12.3, G), (27.4, 12.8, G), (31.1, 11.1, G), wide=200, top=290, **GULLY)
lane("gully west", (11, 17.3, F), (13.6, 14.3, G), wide=200, top=290, wall=DEEP, floor="mud", rank=3, rise=0)
lane("gully east", (27.4, 12.8, G), (28.8, 16.4, F), wide=170, top=290, wall=DEEP, floor="mud", rank=3, rise=0)
lane("gully south", (17.4, 10, F), (17.4, 12.7, G), wide=160, top=290, wall=DEEP, floor="mud", rank=3.1, rise=0)
# ------------------------------------------------------------ the side of the terrorists
place("dunes", [(2.4, 2.5), (8.2, 2.5), (11.8, 5.4), (9.6, 9), (6.6, 10), (2.4, 9.6)], floor="sand", top=330)
S.horizon(w, "open sea", U([(.5, .5), (2.5, .5), (2.5, 11), (.5, 11)]), 330)
lane("slipway", (9.7, 6.4, 0), (11.4, 9.2, 0), (12.4, 12.2, F), wide=276, floor="sand", rise=0)
lane("west street", (4.4, 9, 0), (3.6, 13.4, 0), (5.6, 17.6, 0), (4.4, 22.4, 0), (6.4, 27, 0), wide=260)
lane("west jetty", (5.4, 17.6, 0), (9.6, 18.6, 0), wide=230, floor="planks", rank=2), lane("jetty steps", (8.2, 20.3, 0), (10.4, 21.2, F), wide=150, floor="flags", rank=1.2), lane("net lane", (4.6, 22.1, 0), (6.5, 20.7, 0), (8.3, 20.4, 0), wide=180)
lane("south lane", (10.6, 4, 0), (14.6, 3, 0), (17.6, 5, 48), (22.6, 3.6, 48), (27.6, 5, 48), (30.6, 4, 0), (34.6, 5.6, 0), wide=250, top=340)
room("boat shed", 19, 6.4, 24, 9, 0, h=150, floor="flags"), door(22.9, 3.9, 22.9, 6.6, 48, wide=110)
w.lane("shed stair", [(22.9 * 128, 6.42 * 128, 48, 110), (22.9 * 128, 7.4 * 128, 0, 110)], 0, wall="lime", floor="planks", ceil="planks", h=102, rank=1.4)
lane("shed slip", (20.2, 8.8, 0), (20.2, 10.4, F), wide=190, top=290, floor="flags", rise=0, rank=1.1)
room("salt store", 26.2, 6.4, 30, 8.8, 0, h=136, wall="seawall", floor="flags"), door(27.6, 8.6, 27.6, 10.2), door(29.8, 8.35, 32, 8.35, wide=72)
# ------------------------------------------------------------ the town quay and the counter-terrorists
lane("fish quay", (6.2, 26.4, 0), (8.8, 29.4, 0), (13, 31, 0), wide=280), lane("quay edge", (8.6, 28.4, 0), (10.4, 26.6, 0), wide=220)
place("square", [(12.6, 28.6), (20.4, 28.6), (20.6, 32.9), (13, 32.9)]), lane("east quay", (20.2, 31.4, 0), (24, 30, 0), (28, 31.4, 0), (32, 30.4, 0), wide=270), lane("harbour lip", (24, 30, 0), (26, 28.4, 0), wide=200)
lane("mole", (10.4, 26.8, 0), (12.4, 24.9, 0), (13.6, 23, 0), wide=190, floor="flags", rank=2.5), place("light rock", ngon(13.9, 22, 1.45), 0, 290, floor="flags", rank=2.6)
place("customs yard", [(31.2, 28.2), (37.6, 28), (38.4, 34), (31.6, 34.6)])
lane("east lane", (35.8, 28.8, 0), (36.6, 24.4, 0), (34.4, 20.4, 0), (35.6, 17, 0), wide=250), lane("strand steps", (35, 21.6, 0), (32.6, 21.2, 0), (30.8, 20.8, F), wide=190, floor="flags")
lane("back lane", (31.8, 29, 0), (32.6, 25.4, 0), (35.8, 23.6, 0), wide=200), lane("north strand", (32.4, 26, 0), (30.8, 25.2, 0), (29.4, 24.4, F), wide=180, floor="flags")
# ------------------------------------------------------------ A: the fort
place("fort court", ngon(FX, FY, 3.7), 0, 330, wall="fort", floor="flags")
w.roofway("rampart", U(ngon(FX, FY, 5.5)), WALL, 460, floor="flags", wall="fort")
FORT = dict(wall="fort", floor="flags")
w.lane("south gate", [(FX * 128, 14.6 * 128, F, 170), (FX * 128, 15.3 * 128, F, 170), (FX * 128, 16.8 * 128, 0, 170), (FX * 128, 17.6 * 128, 0, 170)], 0, ceil="fort", h=112, rank=.9, **FORT)
w.lane("north gate", [(FX * 128, 23.8 * 128, 0, 160), (FX * 128, 25.9 * 128, 0, 160)], 0, ceil="fort", h=112, rank=.9, **FORT), w.lane("breach", [(15.9 * 128, 19.6 * 128, 0, 130), (18.4 * 128, 20 * 128, 0, 130)], 0, ceil="fort", h=108, rank=.9, **FORT)
w.lane("rampart stair", [(24.1 * 128, 21.7 * 128, 0, 100), (25.45 * 128, 19.0 * 128, WALL, 100)], 460, rank=1.2, **FORT)
w.inside("well", U(ngon(19.7, 21.7, .42)), G, 500, "weed", "mud", "sky", rank=3)
tunnel("fort drain", (22.6, 12.9, G), (22.6, 15.4, G), (20, 18.6, G), (19.7, 21.8, G))
# ------------------------------------------------------------ B: the tide mill
place("mill court", [(33.2, 15.2), (38, 15), (38.6, 18.6), (34, 19)])
room("mill", 31.8, 8, 38.4, 14.2, h=216, wall="seawall", floor="flags", ceil="planks")
door(35.8, 14, 35.8, 15.4, wide=120, h=120), door(34.4, 5.4, 34.4, 8.2, wide=110, h=120), door(30.9, 13.2, 32, 13.2, wide=100, h=112)
w.inside("wheel pit", U([(32.2, 9.4), (35, 9.4), (35, 12.4), (32.2, 12.4)]), G, 216 - G, "weed", "mud", "planks", rank=3)
tunnel("tail race", (30.6, 11.3, G), (31.4, 10.4, G), (33, 10.3, G), wide=150, h=120)
# ------------------------------------------------------------ roofs
w.roofway("shed roof", U([(18.4, 4), (24.6, 4), (24.6, 7), (18.4, 7)]), 176, 420), w.roofway("loft roof", U([(15.2, 32.7), (18.6, 32.7), (18.6, 33.7), (15.2, 33.7)]), LOFT, 420)
w.inside("net loft", U([(24, 32.25), (26.5, 32.25), (27.4, 32.8), (27.4, 35), (24, 35)]), 0, 136, "butter", "planks", "planks"), door(25.4, 30.6, 25.4, 32.5), door(27.2, 33.6, 31.8, 33.6), door(20.4, 32.6, 24.2, 32.6)
for x, y, t in ((0, 13, "lime"), (7, 13.6, "butter"), (2, 17, "rose"), (7.4, 15.8, "lime"), (1.6, 22, "lime"), (6.6, 22.6, "butter"), (6.6, 19.4, "rose"), (3, 28, "butter"), (6.4, 31.6, "lime"), (10.4, 33, "rose"), (11, 28.8, "lime"), (14, 36, "rose"), (19, 36, "rose"), (16.9, 34, "rose"),
                (22.4, 34, "lime"), (22.4, 28.9, "butter"), (25.6, 33.2, "butter"), (29.6, 34, "rose"), (29.6, 28.2, "lime"), (33.8, 36.4, "lime"), (40, 31, "butter"), (34.6, 26.4, "rose"), (39, 24.6, "lime"), (32.2, 23.4, "lime"), (32.6, 18, "butter"), (37.2, 20.8, "rose"), (40.4, 16.6, "lime"),
                (35, 11, "seawall"), (35.8, 14.9, "butter"), (12, 1, "lime"), (13.6, 6, "butter"), (16.6, 7.8, "lime"), (18, 2, "rose"), (21.5, 7.6, "lime"), (25, 1.6, "lime"), (25.4, 7, "rose"), (28.2, 7.6, "seawall"), (32, 1.6, "butter"), (36.8, 5, "lime"), (6, -1, "seawall"), (21.5, 20.6, "fort"), (18.4, 20.6, "fort"), (24.6, 20.6, "fort"), (21.5, 17.5, "fort"), (21.5, 23.7, "fort"), (14, 22, "seawall"), (13, 9, "seawall")):
    w.quarter(x * 128, y * 128, (t, "seawall", 34) if t not in ("seawall", "fort") else t)
# ------------------------------------------------------------ teams, sites, places
T0, C0 = w.P(4.7 * 128, 4.1 * 128), w.P(33.1 * 128, 30.9 * 128)
for n, (x, y), t, yaw in (("T", T0, 1, 45), ("CT", C0, 2, 230)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 0, yaw, (x - 300, y - 250, 0, x + 300, y + 250, 160))
    w.meta["starts"][n] = (x, y, 0)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, (dx, dy) in (("A", "SEA FORT", (FX + .4, FY - .6), (3.2, 3.2)), ("B", "TIDE MILL", (36.8, 11.4), (2.2, 4))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, 0, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("dunes", 7, 7, 0), ("west street", 4, 13.4, 0), ("jetty", 8.4, 18.4, 0), ("fish quay", 9, 29.4, 0), ("mole", 12, 24.6, 0), ("square", 16.6, 31, 0), ("east quay", 25, 30.4, 0), ("east lane", 36, 24, 0), ("back lane", 32.8, 25.4, 0), ("mill court", 36, 17, 0),
                   ("south lane", 14.6, 3.2, 0), ("lane hill", 24, 4, 48), ("boat shed", 22, 8, 0), ("salt store", 28, 7.6, 0), ("west flat", 13, 19, F), ("south flat", 24.6, 14.6, F), ("east flat", 29, 21, F), ("north basin", 18, 27.4, F), ("gully", 17.4, 12.7, G), ("wheel pit", 33.4, 11, G),
                   ("net loft", 25.6, 33.4, 0), ("rampart", 21.5, 15.8, WALL), ("fort drain", 20.6, 17.6, G)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.blunt(square=26, also=((-1502, 272, 0), (497, 1397, 0), (1476, 478, F)))
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
