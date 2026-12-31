"""de_hanoi: tube houses along a railway that is also the main street. When the train comes, the town is two towns. Plan in cells of 128 units, heights in units."""
import math
import sys
from town import Town
from wild import *
import assets as A
import photo as F_
from kit import Kit
from streets import Dress

F_.install()
w = Town("de_hanoi", "Hanoi", """
Terrorists: blow up the railway workshop (A) or the market hall (B).
Counter-Terrorists: you start on the upper road in the north, above the tunnel.
The tracks lie between the two sites. When the lamps on the poles turn red a train comes, and it does not stop for anybody.
While it passes, only the footbridge and the drain under the rails lead across.
""", (2560, 2496), top=860, bottom=-260, wall="yellow", floor="cement", roof="slab", sky="hanoi", sun=(255, 232, 200, 120), amb=(206, 208, 206, 640), angle=305, pitch=-58, lamp=(255, 214, 160), longest=3600, budget=1500)
m, kit = w.m, Kit(w)
add = kit.surface

# ------------------------------------------------------------ lime wash of a hundred rainy seasons: ochre above, dark and green at the foot
WASH = {"yellow": ("plastered_wall_04", (206, 164, 84)), "ochre": ("plastered_wall_03", (188, 132, 66)), "mint": ("plastered_wall_05", (138, 164, 146)), "azure": ("plastered_wall_04", (134, 160, 176)), "rose": ("plastered_wall_05", (190, 134, 116)), "grey": ("plastered_wall_03", (158, 156, 146))}
damp = F_.dyed("rock_pitted_mossy", (92, 92, 78), 256, 256, keep=.25, contrast=1.1)
for i, (k, (p, rgb)) in enumerate(WASH.items()):
    t = F_.dyed(p, rgb, 256, 256, keep=.25, contrast=1.5)
    w.add(k, t, 1.25), w.add(k + "F", F_.blend(t, damp, 5 + i % 3, .45, .2), 1)
add("cement", "concrete_floor_worn_001", 256, .8, .95, (1, .99, .95)), add("slab", "concrete_wall_006", 256, .9, .9), add("road", "asphalt_02", 512, .8, .9), add("brick", "brick_wall_006", 256, .9, .9), add("ballast", "ganges_river_pebbles", 256, .45, .8, (1, .97, .92), .6)
add("tiles", "patterned_terracotta_tiling", 256, .8, .9), add("check", "square_tiles", 256, .8, .95), add("concrete", "concrete_wall_006", 256, 1, 1.05), w.add("limew", F_.dyed("plastered_wall_04", (206, 200, 180), 256, 256, keep=.1, contrast=.9), 1), add("beams", "old_planks_02", 256, .9, .7), add("wood", "brown_planks_03", 256, .8, .8)
add("tin", "worn_corrugated_iron", 256, 1, .9), add("tunnel", "brick_wall_006", 256, 1, .42, (.95, 1, 1), .4), add("dark", "asphalt_02", 64, 1, .12), add("drain", "concrete_wall_006", 256, 1, .6, (.92, 1, .92)), w.add("steel", F_.dyed("rusty_painted_metal", (96, 92, 86), 128, 128, keep=.25, contrast=.9), .8), add("oilfloor", "concrete_floor_worn_001", 256, .8, .6)
w.add("greenwall", __import__("soviet").halfpaint((74, 116, 104)), .75), w.add("bluewall", __import__("soviet").halfpaint((92, 124, 142)), .75)

R1, R2, DR = 176, 352, -128                                                                         # upper floors and upper road, roofs, drain
GREEN, BLUE = ("limew", "greenwall", 56), ("limew", "bluewall", 56)
q = lambda x0, y0, x1, y1: [(x0 * 128, y0 * 128), (x1 * 128, y0 * 128), (x1 * 128, y1 * 128), (x0 * 128, y1 * 128)]  # noqa: E731


def out(name, x0, y0, x1, y1, z=0, top=700, **kv):
    w.place(name, q(x0, y0, x1, y1), z, top, **kv)


def shape(name, pts, z=0, top=700, **kv):
    w.place(name, [(x * 128, y * 128) for x, y in pts], z, top, **kv)


def alley(name, *pts, wide=150, z=0):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y in pts], 700)


def room(name, x0, y0, x1, y1, z=0, wall=GREEN, floor="tiles", h=None, ceil="limew", **kv):
    w.inside(name, q(x0, y0, x1, y1), z, h or (152 if z == 0 else 144), wall, floor, ceil, **kv)


def hole(x0, y0, x1, y1, z=0, h=108, tex="concrete"):
    w.inside("gap", q(x0, y0, x1, y1), z, h, tex, tex, tex)


def win(side, at, a, b, z, wide=.45):
    hole(*((at - wide / 2, a, at + wide / 2, b) if side == "x" else (a, at - wide / 2, b, at + wide / 2)), z + 42, 70)


def stairs(name, pts, wide=84, wall=GREEN, floor="cement", h=116, sky=0, **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], sky, wall=wall, floor=floor, ceil="sky" if sky else "limew", h=None if sky else h, **kv)


# ------------------------------------------------------------ the railway: tunnel, street, tunnel
out("train street", 19, 8, 22, 30, floor="ballast")
T_ = dict(wall="tunnel", floor="ballast", ceil="tunnel")
room("south tunnel", 19.4, 5.4, 21.6, 8, h=156, **T_), room("north tunnel", 19.4, 30, 21.6, 33, h=156, **T_)
room("signal room", 14.75, 6, 18.5, 7.75, wall=BLUE, floor="cement"), hole(18.5, 6.5, 19.4, 7.2), hole(12.8, 6.5, 14.75, 7.2)
room("pump room", 22.5, 30.75, 25.75, 32.75, wall=BLUE, floor="cement"), hole(21.6, 31.4, 22.5, 32.1), hole(25.75, 31.4, 28, 32.1)
# ------------------------------------------------------------ upper roads over the tunnels
shape("south road", ((14.25, .5), (26.75, 0), (27.25, 5.25), (14.25, 5.5)), R1, 860, floor="road"), shape("north road", ((13.75, 33.25), (26.25, 33.25), (26.75, 38.25), (14.25, 38.75)), R1, 860, floor="road")
stairs("south steps west", [(14.4, 3, R1), (11.2, 3, 0)], 230, None, "concrete", sky=860), stairs("south steps east", [(26.9, 2.5, R1), (30.3, 2.5, 0)], 230, None, "concrete", sky=860)

stairs("north steps west", [(14, 36, R1), (10.7, 36, 0)], 230, None, "concrete", sky=860), stairs("north steps east", [(26.4, 36, R1), (29.8, 36, 0)], 230, None, "concrete", sky=860)
stairs("north steps track", [(17.75, 33.5, R1), (17.75, 30, 0)], 150, None, "concrete", sky=860), shape("goods yard", ((14.25, 28.1), (19, 28.1), (19, 30.25), (16.9, 30.25), (16.9, 31.75), (14.25, 31.75))), alley("yard way", (15.4, 28.4), (15.5, 26.8), wide=130)
# ------------------------------------------------------------ west: alleys, workshop yard (A)
shape("yard south", ((8.5, 1.5), (11.6, 1.75), (11.4, 5), (8.75, 5.25))), alley("west alley a", (10.5, 4.6), (11.9, 7), (11.6, 9.5), (12.9, 12)), alley("cross a", (12.4, 12.4), (15, 13.3), (17, 12.9), (19.5, 13.2))
alley("west alley b", (12.9, 12), (12.5, 14.5), (12.7, 17), (12.6, 19.8)), alley("cross b", (12.6, 19.2), (15.5, 19.6), (17.2, 19.1), (19.5, 19.4)), alley("west alley c", (12.7, 19.8), (13.1, 22.5), (12.3, 25.4), (12.9, 27.3))
alley("cross c", (12.4, 26.6), (15.6, 26.9), (17.6, 26.2), (19.5, 26.4)), alley("west alley d", (12.9, 27.3), (11.8, 30), (11.3, 33.2)), shape("yard north", ((8, 33), (12.2, 32.75), (11.25, 37.75), (7.75, 37.25)))
shape("siding", ((3, 9), (9.75, 8.25), (10, 13), (3.25, 13)), floor="ballast"), alley("siding way", (9.5, 9.2), (12.2, 8.6)), alley("siding way b", (3.8, 4.4), (4.6, 6.8), (4.4, 9.4)), alley("siding way c", (9.2, 3.4), (6.4, 3.2), (3.8, 4.6))
room("workshop", 2, 13.25, 10.75, 21.75, h=292, wall=("brick", "greenwall", 60), floor="oilfloor", ceil="tin"), hole(5, 13, 7.2, 13.25, 0, 170, "steel"), hole(10.75, 17.2, 12.5, 18.1, 0, 120), hole(10.75, 20.3, 12.9, 21), hole(4.5, 21.75, 5.5, 22)
room("pit", 5.6, 14.75, 6.6, 19.75, -72, h=200, wall="concrete", floor="oilfloor", rank=3), w.inside("skylight a", q(3.5, 15, 8.5, 16.5), 292, 420, "tin", "tin", "sky"), w.inside("skylight b", q(3.5, 18.5, 8.5, 20), 292, 420, "tin", "tin", "sky")
shape("coal lane", ((2.5, 22), (9.5, 22), (9.75, 25.5), (3, 25.25))), alley("coal way", (9.4, 24.2), (11.2, 23.8), (13, 24)), alley("coal way north", (5, 25), (5.4, 28), (7.6, 30.2), (9.4, 33.4))
# ------------------------------------------------------------ east: alleys, market hall (B)
shape("east yard", ((29.6, 1), (33.5, 1.25), (33.25, 5.5), (29.75, 5))), alley("east alley a", (30.5, 4.6), (29.4, 7.5), (30.2, 10)), alley("cross d", (21.5, 16.3), (24, 16.7), (26.4, 16), (28.6, 16.4)), alley("cross e", (21.5, 10.2), (24.2, 10), (27, 10.6), (30.4, 9.8))
alley("east alley b", (30.2, 10), (28.9, 12.6), (28.4, 16.4), (28.9, 19.5)), alley("cross f", (21.5, 22.9), (24, 23.3), (26.2, 22.7), (28.8, 23)), alley("east alley c", (28.9, 19.5), (28.5, 23), (29.3, 26.5), (28.5, 29.4), (29.2, 32)), shape("court north", ((28.6, 31.4), (32.8, 31.75), (32.5, 37.25), (29, 37.5)))
alley("lake way", (33, 3.4), (36, 4.4), (37.2, 7.6), (36.6, 10.4)), shape("market front", ((31.25, 10), (39, 9.75), (39.25, 13.5), (31, 13.5))), alley("front way", (29.4, 11.8), (31.6, 11.9))
room("market hall", 31, 13.75, 39.5, 22.75, h=292, wall=("limew", "bluewall", 60), floor="check", ceil="tin"), hole(33, 13.5, 35.2, 13.75, 0, 150), hole(37.5, 13.5, 38.25, 13.75), hole(28.9, 19.2, 31, 20.1, 0, 120), hole(34.5, 22.75, 36, 23, 0, 130)
w.inside("market light", q(33, 16, 37.5, 20.5), 292, 420, "tin", "tin", "sky")
shape("market back", ((31.5, 23), (39, 23), (38.5, 27), (31.75, 27.25))), alley("back way", (29, 25.2), (32, 25)), alley("back way north", (35, 26.6), (34.4, 29.4), (32.2, 32.6))

# ------------------------------------------------------------ the footbridge and the drain
B_ = dict(wall="drain", floor="drain", ceil="drain")
w.lane("drain", [(x * 128, y * 128, DR, 104) for x, y in ((14.4, 16.2), (17.6, 16.4), (20.5, 15.2), (23.6, 14.2), (25.6, 14.2))], 0, h=104, **B_)
room("drain west", 13.6, 15.7, 14.6, 16.7, DR, h=104, **B_), w.inside("drain shaft west", q(13.6, 15.7, 14.1, 16.7), DR, 128 + 152, "drain", "drain", "limew", rank=5)
room("drain east", 25.4, 13.7, 26.4, 14.7, DR, h=104, **B_), w.inside("drain shaft east", q(25.9, 13.7, 26.4, 14.7), DR, 128 + 152, "drain", "drain", "limew", rank=5)

# ------------------------------------------------------------ tube houses, west side
room("cafe", 14.25, 8.5, 18.75, 12, wall=("limew", "greenwall", 60)), hole(18.75, 9, 19, 9.8), hole(18.75, 10.5, 19, 11.6, 34, 80), hole(16, 12, 16.7, 12.7)
stairs("cafe stairs", [(14.65, 8.9, 0), (14.65, 11.65, R1)]), room("cafe landing", 14.25, 11.65, 15.5, 12.25, R1, GREEN), room("balcony cafe", 15.5, 8.5, 18.75, 12.25, R1, ("limew", "bluewall", 60)), hole(18.75, 9.2, 19, 9.9, R1), win("y", 11.2, 18.75, 19, R1), hole(18.75, 10.2, 19, 10.7, R1 + 42, 70)
room("tailor", 15, 14.25, 18.75, 17.75, wall=BLUE), hole(18.75, 16.6, 19, 17.4), hole(15.02, 13.6, 15.55, 14.25), room("back kitchen", 13.5, 14.75, 14.875, 17.75, wall=GREEN), hole(14.875, 17, 15, 17.6), hole(13.2, 17.0, 13.5, 17.6)
stairs("tailor stairs", [(18.4, 14.6, 0), (15.6, 14.6, R1)]), room("tailor landing", 14.4, 14.25, 15.6, 15.3, R1, GREEN), room("tailor flat", 14.4, 15.3, 18.75, 18.4, R1, BLUE), hole(18.75, 16.5, 19, 17.2, R1), win("y", 17.8, 18.75, 19, R1)
room("herb shop", 14.5, 20.75, 18.75, 25.5, wall=("limew", "greenwall", 60)), hole(18.75, 21.2, 19, 22), hole(18.75, 23.5, 19, 24.8, 34, 90), hole(16, 25.5, 16.8, 26.2), hole(12.8, 24.2, 14.5, 24.8)
stairs("herb stairs", [(14.9, 23.5, 0), (14.9, 20.75, R1)]), room("herb flat", 15.4, 20.25, 18.75, 25.5, R1, GREEN), room("herb landing", 14.5, 20.25, 15.4, 20.75, R1, GREEN), hole(15.2, 20.25, 15.5, 20.75, R1), win("y", 21.6, 18.75, 19, R1), hole(18.75, 23.2, 19, 23.9, R1), win("y", 24.6, 18.75, 19, R1)
# ------------------------------------------------------------ tube houses, east side
room("noodle kitchen", 22.25, 11, 26.75, 13.5, wall=("limew", "greenwall", 60)), hole(22, 11.4, 22.25, 12.6), hole(22.6, 10.3, 23.3, 11), hole(26.75, 12.2, 28.9, 12.9)
room("noodle store", 22.25, 13.625, 26.5, 15.25, wall=BLUE, floor="cement"), hole(25, 13.5, 25.6, 13.625), hole(23, 15.25, 23.7, 16.1)
stairs("noodle stairs", [(26.4, 11.35, 0), (23.7, 11.35, R1)]), room("noodle landing", 22.25, 11, 23.7, 12, R1, GREEN), room("bird flat", 22.25, 12, 26.75, 15.25, R1, BLUE), hole(22, 12.7, 22.25, 13.4, R1), win("y", 14.4, 22, 22.25, R1)
room("bike shop", 22.25, 17.75, 27, 21.75, wall=BLUE, floor="cement"), hole(22, 18.2, 22.25, 19.8, 0, 120), hole(24.2, 17.1, 25, 17.75), hole(27, 20.4, 28.6, 21)
stairs("bike stairs", [(23.6, 21.35, 0), (26.3, 21.35, R1)]), room("bike landing", 26.3, 20.7, 27.4, 21.75, R1, GREEN), room("roof flat", 22.25, 17.75, 27.4, 20.7, R1, ("limew", "bluewall", 60)), hole(22, 18.6, 22.25, 19.3, R1), win("y", 20.2, 22, 22.25, R1), hole(27.4, 19, 28.7, 19.7, R1 + 34, 80)
room("tea house", 22.25, 24.25, 27.5, 29.5, wall=("limew", "greenwall", 60)), hole(22, 24.8, 22.25, 25.6), hole(22, 26.6, 22.25, 28.2, 34, 90), hole(24.4, 23.5, 25.2, 24.25), hole(27.5, 27.4, 28.8, 28.1)
stairs("tea stairs", [(27.1, 24.7, 0), (27.1, 27.4, R1)]), room("tea landing", 26.2, 27.4, 27.5, 28.4, R1, GREEN), room("tea room", 22.25, 24.25, 26.2, 29.5, R1, BLUE), hole(26.1, 27.6, 26.3, 28.2, R1), win("y", 25.4, 22, 22.25, R1), hole(22, 27.2, 22.25, 27.9, R1)

# ------------------------------------------------------------ whose house is where
for x, y, t in ((16.5, 10.5, "yellow"), (12.9, 9, "ochre"), (16.5, 16, "mint"), (13.9, 14, "ochre"), (16.5, 23, "ochre"), (13.7, 21, "yellow"), (16, 29, "azure"), (18, 28.2, "yellow"), (24.5, 12.5, "ochre"), (27.5, 13.5, "yellow"), (24.5, 14.8, "rose"), (24.5, 19.5, "yellow"), (27.8, 18.5, "ochre"), (24.8, 26.8, "mint"), (24, 30.2, "yellow"),
                (26, 30.2, "grey"), (25.5, 8, "azure"), (27.5, 8, "yellow"), (17, 7.5, "grey"), (15, 7, "yellow"), (10, 7, "yellow"), (8, 6.5, "rose"), (6.5, 1.5, "azure"), (2, 6, "ochre"), (2, 11, "yellow"), (6, 17, "brick"), (11.6, 15, "brick"), (11.4, 19, "brick"), (1.5, 24, "grey"), (7, 27, "yellow"), (4, 29, "rose"), (10.5, 26.5, "ochre"),
                (10, 29.5, "mint"), (6, 34, "yellow"), (10, 39, "ochre"), (13.4, 31.5, "yellow"), (15.5, 31.5, "rose"), (20.5, 39.5, "yellow"), (17, 39.5, "mint"), (24, 39.5, "ochre"), (27.5, 34, "ochre"), (31, 39, "yellow"), (34.5, 35, "azure"), (31, 29, "yellow"), (30.8, 27.5, "rose"), (37, 29, "ochre"), (40, 25, "yellow"),
                (35, 18, "grey"), (30, 15, "yellow"), (30, 21, "ochre"), (40, 18, "grey"), (40, 11, "yellow"), (35, 8, "ochre"), (33, 7.5, "mint"), (38.5, 5, "yellow"), (35, 1.5, "rose"), (31.5, -.5, "yellow"), (20.5, -1, "yellow"), (17, -1, "ochre"), (24, -1, "mint"), (28.4, 5, "yellow"), (12.8, 4.8, "ochre"), (12.8, 1, "yellow"), (10, .5, "rose"), (28.4, .5, "ochre"), (32, 9, "yellow")):
    w.quarter(x * 128, y * 128, (t, t + "F", 52) if t != "brick" else t)
w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1)

# ------------------------------------------------------------ teams, sites
T0, C0 = w.P(20.5 * 128, 1.9 * 128), w.P(17.4 * 128, 29.18 * 128)
for n, (x, y), z, t, yaw, i, j in (("T", T0, R1, 1, 90, 1, 1), ("CT", C0, 0, 2, 0, 1, .7)):
    w.spawns(t, [x + d * i for d in (-150, -50, 50, 150)], [y + d * j for d in (-120, -40, 40, 120)], z, yaw, (x - 300, y - 250, z, x + 300, y + 250, z + 160))
    w.meta["starts"][n] = (x, y, z)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "WORKSHOP", (8.3, 18.7), 0, (3.0, 3.4)), ("B", "MARKET", (35.2, 19.2), 0, (3.2, 3.2))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("train street", 20.5, 18, 0), ("street south", 20.5, 10, 0), ("street north", 20.5, 28, 0), ("south tunnel", 20.5, 6.6, 0), ("north tunnel", 20.5, 31.6, 0), ("yard south", 10, 3.4, 0), ("yard north", 9.7, 35, 0), ("east yard", 31.5, 3.2, 0), ("court north", 30.7, 34.4, 0), ("siding", 6.4, 11, 0), ("coal lane", 6, 23.6, 0),
                   ("market front", 35, 11.6, 0), ("market back", 35, 25, 0), ("west alley", 12.9, 15.6, 0), ("east alley", 28.6, 17.6, 0), ("drain", 20.5, 15.2, DR), ("cafe", 16.6, 10.2, 0), ("balcony cafe", 17.2, 10.6, R1), ("tailor", 17, 16.2, 0), ("tailor flat", 17, 17, R1), ("herb shop", 16.8, 23.2, 0), ("herb flat", 17, 23, R1),
                   ("noodle kitchen", 24.4, 12.4, 0), ("bird flat", 24.5, 13.8, R1), ("bike shop", 24.6, 19.4, 0), ("roof flat", 24.8, 19.2, R1), ("tea house", 24.6, 26.8, 0), ("tea room", 24.2, 26.8, R1)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.blunt()                                                              # no corner between two streets as sharp as a knife
w.carve_town()
for x, y, a, z0, z1 in ((13.7, 16.2, 180, DR, 0), (26.3, 14.2, 0, DR, 0), (6.1, 19.5, 90, -72, 0)):
    w.rungs(x * 128, y * 128, a, z0, z1)
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
