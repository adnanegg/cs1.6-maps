"""de_amazon, third edition: a river that winds through real hills, a drowned stilt village, a plane that fell out of the sky, and a jungle on top of it all."""
import math
import random
import sys
import numpy as np
from wild import *
from mapkit import noisy
import wildlife as W
import assets as A
import cabins as T
import photo as F_
import joinery as J
from kit import Kit, cube, seamless

F_.install()                                                                                    # leaves, bark, boards and stones from photographs (Poly Haven, CC0)

LEVEL = -96
w = Wild("de_amazon", "The Amazon", """
Terrorists: the drowned village in the northwest (A) or the plane wreck in the southeast (B). Four researchers sit in your river lodge.
Counter-Terrorists: stop the bomb, or walk the researchers back to the ranger post.
Three ways over the river: the hanging bridge, the fallen giant, and two fords. If you fall in, muddy tracks lead out of the water on both banks.
The caimans bite: do not stand in front of one.
Warning: if the time runs out, the bombsites are safe and the Counter-Terrorists win.
""", LEVEL, sky="selva", sun=(255, 238, 200, 165), amb=(170, 190, 182, 165), angle=50, pitch=-52, lamp=(255, 220, 160), longest=4600, budget=4500,
         pal={"leaf": (44, 104, 40), "stone": (110, 116, 96), "cloth": (190, 110, 40)})
m = w.m
kit = Kit(w)
H, add = kit.H, kit.surface
board, post, hanging, hut, walkway, thing, stone, deadtree, drums, tent, canoe, logs, car, lodge = kit.board, kit.post, kit.hanging, kit.hut, kit.walkway, kit.thing, kit.stone, kit.deadtree, kit.drums, kit.tent, kit.canoe, kit.logs, kit.car, kit.lodge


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




w.add("forest", F_.blend(F_.surface("forest_leaves_03", 512, 512, 1.15, (1, 1, .9)), F_.surface("brown_mud_leaves_01", 512, 512, .95, (.92, 1, .8), .9), 2, .55), 1.0)
w.add("trail", F_.blend(F_.surface("forest_ground_04", 512, 512, 1.0, (1, .95, .82)), F_.surface("brown_mud_leaves_01", 512, 512, .85, (.95, 1, .85), .8), 5, .3), 1.0)
add("mud", "brown_mud_rocks_01", 512, 1.0, .95, (1, .94, .8))
w.add("cliff", F_.blend(F_.surface("aerial_rocks_02", 512, 512, .92, sat=.9), F_.surface("forest_leaves_03", 512, 512, .9, (.8, 1.1, .7)), 9, .35), 1.0)
add("cave", "rock_boulder_dry", 512, .8, .72), add("cavefloor", "brown_mud_rocks_01", 256, 1, 1.0)
add("planks", "old_planks_02", 256, .8, 1.05, (1, .98, .9)), add("thatch", "reed_roof_04", 256, 3, .8), add("eaves", "rough_wood", 256, 2, .75)
add("lodgewall", "weathered_plank_siding", 256, .8, 1.55, (1.04, 1, .9)), add("gable", "brown_planks_03", 256, .8, 1.0, (1.05, .98, .86)), add("base", "rustic_stone_wall", 256, .7, .95)
w.add("trunk", F_.surface("bark_brown_02", 128, 256, .95, part=(.25, 0, .75, 1)), 1)
PAPER = {"hall0": ("bamboo_wall_02", "brown_planks_03", 1.0, (1.04, 1, .92)), "hall1": ("patterned_clay_plaster", "brown_planks_03", 1.35, (1.05, 1, .88)), "hall2": ("clay_plaster", "dark_planks", 1.75, (1.05, 1, .92)),
         "kit": ("patterned_clay_plaster", "blue_painted_planks", 1.4, (.98, 1, .95)), "bath": ("bamboo_wall_03", "green_rough_planks", 1.0, (1, .97, .88))}
for n, (up, lo, l_, c_) in PAPER.items():                                                        # weave or limewash above a rail, boards below it
    w.add(n + "_w", J.wallpaper(up, lo, l_, c_, 1.05, (1.12, 1, .84) if lo == "brown_planks_03" else (1, 1, 1)), .5)
for n in range(3):
    add(f"hall{n}_f", ("old_planks_02", "brown_planks_03", "old_planks_02")[n], 256, .9, (1.0, .8, 1.1)[n], (1.08, .96, .8)), add(f"hall{n}_c", "raw_plank_wall", 256, 1.2, .55)
for n in ("kit", "bath"):
    add(n + "_f", "brown_planks_03", 256, .9, .9), add(n + "_c", "raw_plank_wall", 256, 1.2, .55)
add("wood", "weathered_brown_planks", 128, .7, 1.05, part=(0, 0, .5, .5)), add("stone", "rustic_stone_wall", 128, .7, part=(0, 0, .5, .5)), add("metal", "worn_corrugated_iron", 128, 1, part=(0, 0, .5, .5))
for n, c_ in dict(cloth=(150, 84, 44), white=(214, 206, 186), blue=(66, 92, 120), green=(70, 98, 60), orange=(178, 104, 48)).items():
    w.add(n, F_.dyed("hessian_230", c_, 128, 128, part=(0, 0, .5, .5)), .5)
box = A.shot(A.load("wooden_military_crate"), (160, 160), 90, 0, keep=False)[0].convert("RGB").crop((14, 14, 146, 146)).resize((128, 128), K.Image.LANCZOS)
q = np.array(box).astype(float)
q = q.mean(2, keepdims=True) * .45 + q * .55                                                    # sun-bleached
w.add("crate", K.Image.fromarray((q * (1.12, 1.12, 1.05)).clip(0, 255).astype(np.uint8)), 1)
w.railtex = "CLIP"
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
w.way((-980, -1580, 46, 400), (-520, -1580, 46, 400), bump=30, kind="pad")                    # the rangers' forward camp
w.way((1800, -1720, 10, 330), (2320, -1600, 10, 330), bump=40, kind="pad")
w.way((-1850, 1850, -66, 170), bump=30, kind="pad")
w.way((0, 2480, 40, 690), (960, 2480, 40, 690), bump=60, kind="pad")                          # the lodge clearing
w.cave((-1440, 3020, -86, 125), (-1440, 3280, -60, 125), (-960, 3280, -20, 125), (-640, 3440, 0, 125), (-240, 3440, 20, 125), (160, 3280, 40, 125), (160, 3180, 40, 125), h=180)      # smugglers' cave: from the village to the back of the lodge
w.way((-1700, 2500, -110, 130), (-1480, 2960, -90, 110), bump=4)
w.way((120, 3120, 40, 130), (200, 3260, 40, 90), bump=4)
w.lofty = [(600, -400, 800, 700), (-1600, -1040, -1400, 480)]
w.sculpt()

C = lambda v: (v + HALF) / 80  # noqa: E731


# ------------------------------------------------------------ bridges
LN = 680                                                                                       # length of the wreck
w.simple["fuselage"] = SH.far_fuselage(LN)
hanging(700, -250, 560, 58)
LOG = (-1500, -900, 340, 4)                                                                   # the fallen giant
m.cyl("y", LOG[0], LOG[3], 50, LOG[1], LOG[2], "NULL", 8, 45, to=m.small)
w.model("fallen", lambda: SH.fallen(LOG[2] - LOG[1]), LOG[0], (LOG[1] + LOG[2]) / 2, LOG[3], 90, (0, 0, 130))
for y in range(-1000, 460, 80):
    w.ban(LOG[0], y, 80)


# ------------------------------------------------------------ A: the drowned village
for n, (p_, l_, c_) in dict(hutblue=("blue_painted_planks", 1.0, (1, 1, 1)), hutbamboo=("bamboo_wall_03", .92, (1, .97, .85)), hutlog=("weathered_plank_siding", 1.6, (1.02, 1, .9)), hutgreen=("green_rough_planks", 1.0, (1, 1, 1)), hutdark=("dark_planks", 1.05, (1.08, 1, .88)), hutin=("bamboo_wall", 1.15, (1, .96, .84))).items():
    add(n, p_, 256, .8, l_, c_)


F = -44                                                                                        # floor of the village
hut(-2240, 2040, F, 230, 180, {"east": "door", "south": "window", "west": "window"}, "hutblue", "reed", "shuttern", ("north", "west"))
hut(-1560, 2120, F, 200, 170, {"west": "door", "south": "door", "east": "window"}, "hutbamboo", "rust", "shutterb", ("north", "east"))
hut(-2180, 1480, F, 180, 220, {"north": "door", "east": "window", "south": "door"}, "hutlog", "reed", "shutter", ("west", "east"), rise=84)
hut(-1420, 1650, F, 200, 160, {"west": "door", "north": "window", "south": "window"}, "hutgreen", "tin", "shuttern", ("east", "south"), rise=58)
walkway((-2091, 2040, F), (-1990, 2040, F), (-1910, 2040, -66))
walkway((-1694, 2120, F), (-1800, 2120, F), (-1800, 1980, -66))
walkway((-2180, 1624, F), (-2180, 1790, F))
walkway((-2216, 1826, F), (-1990, 1826, F), (-1930, 1826, -66))
walkway((-1554, 1650, F), (-1760, 1650, F))
walkway((-1796, 1614, F), (-1796, 1700, F), (-1796, 1760, -66))
walkway((-2180, 1336, F), (-2180, 1240, -118))
walkway((-1560, 2001, F), (-1560, 1900, -118))
w.crate(-1722, 1900, 46, 60, -80)
w.crate(-1962, 1868, 64, 64, -66), w.crate(-1790, 1880, 48, 48, -66), w.crate(-1916, 1720, 56, 56, -66)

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
w.middle["fuselage"] = A.low(SH.fuselage(LN, gaps=GAPS), 500, "hullfar", 256)


# T: illegal logging camp
car(2480, 2960, 120)
w.crate(2690, 3010, 64, 64, 88), w.crate(2690, 3074, 64, 64, 88), w.crate(2700, 3030, 60, 60, 152)
logs(2950, 2700, 0), stone(2520, 2640, 62, 0, 40), stone(2260, 2820, 58, 6, 100)
tent(2630, 2800, 30, 1), drums(2770, 2570, 0), drums(3080, 2600, 2)
# CT: ranger post
hut(-2830, -3000, 74, 220, 170, {"east": "door", "north": "window", "south": "window"}, "hutdark", "tin", "shutter", ("south",), rise=62)
walkway((-2686, -3000, 74), (-2650, -3000, 60))
tent(-2820, -2660, 20, 1), drums(-2560, -3130, 0)
logs(-2130, -2590, 30)
# their camp at the crossroads, where a round starts
tent(-1060, -1650, 80, 1), drums(-560, -1770, 0), w.crate(-450, -1480, 64, 64, 46), w.crate(-450, -1424, 48, 48, 46)
# wreck and village
drums(1716, -1490, 2), w.crate(2300, -1500, 64, 64, 10), w.crate(2300, -1436, 64, 64, 10), w.crate(2300, -1500, 64, 64, 74), w.crate(1660, -1860, 64, 64, 10), w.crate(1730, -1850, 48, 48, 10), w.crate(2430, -1760, 64, 72, 10)
for x, y in ((2330, -1450), (1700, -1830), (2460, -1730)):
    w.ban(x, y, 90)
canoe(-1900, 1430, 25, 0, LEVEL - 8)
# cover on the way
for i, (x, y, s) in enumerate(((-3000, -1500, 62), (-2540, -1700, 54), (-1950, -1980, 58), (-1050, -1420, 60), (-260, -1080, 66), (380, -1290, 54), (900, -1600, 60), (1450, -1300, 58), (3010, -1180, 62), (3120, -820, 56), (-1000, -2620, 60), (-330, -2880, 62), (360, -2600, 56), (880, -2780, 60), (1380, -2440, 54),
                               (3250, 2130, 60), (2850, 1500, 62), (3080, 940, 56), (2160, 1660, 58), (1640, 1390, 56), (1060, 1080, 60), (300, 1310, 62), (-380, 1230, 58), (-840, 1370, 60), (-1200, 940, 54), (-820, 780, 52), (-3150, 1130, 62), (-3010, 460, 56), (-960, 2840, 58), (-1330, 2500, 60), (2240, 2700, 54), (-2700, 60, 58), (2500, 0, 60), (-3180, -250, 64), (3080, 240, 58), (620, -700, 52), (760, 900, 54))):
    stone(x, y, (56, 62, 58, 54, 60, 57, 64, 59)[i % 8], i % 8, i * 47 % 360)                  # eight shapes, turned
deadtree(-1120, -2790, 100), deadtree(-620, 2470, 60), deadtree(1640, 2720, 10), deadtree(2330, 1740, 70)

# ------------------------------------------------------------ the river lodge, furnished on both floors
LX, LY, LZ = C(-160), C(1920), 48
w.paper = "wood"
PLANS = ("""
########EE##############EE######
#..............................#
#.kkkk......XX.....SSS.........#
#...........XX.................#
#.......................l......#
####DD#####..........#####DD####
#ppp......#..........#.........#
W.........#..........#.OKK..F..W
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
#.b...o..#............#.....dd.#
W.b......D............D.....c..W
#.....s..D....HHH.....D........#
#........#....HHH.....#........#
#........#............#........#
#........#............#........#
#........#............#.LLL..$.#
#############EEEEEE#############
""", """
################################
#BB.CC.#BB.CC.#..#BB.CC.#BB.CC.#
#BB....#BB....#..#BB....#BB....#
W......#......#..#......#......W
#......#......#..#......#......#
####DD###DD####..####DD###DD####
#..............................#
#..............................#
#..............................#
#...P.....................P....#
####DD####............####DD####
#SSS.....#............#kkk.....#
#........D............D........#
W..rrr...D............D........W
#..rrr...#............#........#
#..TT....#..:::::::...#..pppp..#
###########.:::::::...##########
#..............................#
#..............................#
####DD####............####DD####
#........#............#........#
#.dd..dd.D............D.BB..BB.#
#.c...c..D............D.BB..BB.#
#........#............#........#
W........#............#........W
#........#............#........#
#LLL...R.#............#CC....CC#
####WW#######NNNNNN#######WW####
""")
PORCH = ((-1, (-680, -510, -340, -170, 170, 340, 510, 680), (-200, 200)), (1, (-680, -510, -400, -160, 0, 160, 260, 470, 680), (-700, 700)))
w.flat(LX, LY, *PLANS, z=LZ, radio="Jungle weather: wet. Then wetter. Then frogs.", light=250)
X0, Y0, X1, Y1 = lodge(LX, LY, PLANS, LZ, PORCH, chimney=(380, 150))
for x, y in ((2.4, 11.5), (5.3, 10.5), (10.9, 11.5), (13.5, 10.7)):
    w.hostage(LX + x, LY + y, LZ + 128, 270)
for x in np.arange(X0 - 40, X1 + 80, 110):
    for y in np.arange(Y0 - 40, Y1 + 80, 110):
        w.ban(x, y, 95)

# ------------------------------------------------------------ rules
w.marks = {}
w.team("T", C(2800), C(2840), C(3240), C(3220), 90, yaw=215)
w.team("CT", C(-920), C(-1720), C(-580), C(-1440), 46, yaw=60)
w.site("A", "DROWNED VILLAGE", C(-2060), C(1660), C(-1640), C(2050), -66, (C(-1850), C(1850)), [-2, 9], floor=False)
w.site("B", "PLANE WRECK", C(1700), C(-1960), C(2420), C(-1420), 10, tuple(C(v) for v in local(-20, 0)), [-2, 9], floor=False)
w.rescue(C(-2760), C(-3040), C(-2240), C(-2640), 60)
for x, y in ((-2400, -2850), (3000, 3000), (-750, -1580)):
    w.ban(x, y, 330)
w.ban(-1850, 1850, 200), w.ban(2050, -1650, 190)
w.meta.update(rotate=34, contact=5, allowed=6000, near=False, water=LEVEL)
for n, (x, y) in {"bridge": (700, 160), "fallen giant": (-1500, -260), "west ford": (-2950, -330), "east ford": (2750, 60), "hill path": (1680, 1330), "cave": (-440, 3440), "waterfall": (-3250, 2700), "south path": (-400, -2950), "crossroads": (-300, -1160), "lodge yard": (560, 1760)}.items():
    w.place(n, C(x), C(y), {"bridge": 24, "fallen giant": 52, "cave": 10}.get(n, round(H(x, y))))
import sitemarks as K  # noqa: E402
w.sign("south", C(480), C(Y0 - 93), 196, ["RIVER LODGE"], bg=(120, 88, 56), fg=(250, 244, 210), w=176, h=64, back="wood")
for side, x, y, z in (("east", -2240 + 121, 1987, 44), ("north", -1420, 1742, 22)):
    w.model("mark_wovenmat", K.wovenmat, x, y, z - 40, {"east": -90, "north": 0}[side])
qx, qy = local(-16, 136)                                                                       # leans on the hull beside the wing
w.model("mark_planeskin", K.planeskin, qx, qy, H(qx, qy) + 6, PA)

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
    stone(x, y, s_, i)
w.hum("falls", C(-3260), C(2740), LEVEL + 80, LARGE, 7), w.hum("falls", C(-3260), C(2700), LEVEL + 80, SMALL, 6)

# ------------------------------------------------------------ big trees where they matter, then everything else grows by itself
for i, (x, y) in enumerate(((-2320, 2330), (1540, -90), (-60, 480), (-2230, 60), (-1150, 1960), (-2560, 1900), (-1560, 1200), (420, 820), (1330, 560), (90, -520), (1000, -420), (-1220, -760), (-2020, 640), (-1250, 420), (1500, -1960), (2520, -1960), (1330, -1050), (2560, -1300), (-3240, -120), (-2620, -820), (2450, 420), (3120, 500), (3180, -120), (-2100, -3330), (-2990, -3260), (-1750, -2500), (2380, 3260), (3480, 2620), (1450, 1900), (-420, 1700), (-520, 3150), (1500, 3100), (-760, -820), (-150, -1500), (150, 1000), (-500, 900), (1400, 1620), (2450, 2350), (3480, 1900), (2550, 1250), (-1800, -1350), (-2350, -2250), (-3230, -1850), (-700, -3150), (0, -2350), (620, -3050), (1150, -2050), (3260, -1250))):
    w.giant(x, y, i + 100)
for x, y in ((-1420, 3080), (-1500, 2940), (120, 3200), (200, 3130), (-3370, 2740), (-3480, 2740), (-3600, 2740), (-3700, 2740)):       # the last four: nothing grows in the waterfall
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
