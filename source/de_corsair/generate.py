"""de_corsair: a hideout of sea robbers inside a ring of cliffs. Old ships lie aground in a lagoon, a town on stilts hangs between them."""
import math
import random
import sys
import numpy as np
from town import Town
from wild import *
import assets as A
import photo as F_
from kit import Kit
from ships import Hull
from streets import Dress

F_.install()
w = Town("de_corsair", "Corsair", """
Terrorists: blow up the hold of the old galleon (A) or the smugglers' cave (B).
Counter-Terrorists: you hold the sea fort above the lagoon.
Four storeys: under water, on the piers, on the decks, and up on the masts.
The loaded cannon opens the boarded store. It fires once, and everybody hears it.
""", (2800, 2700), top=900, bottom=-320, wall="cliff", floor="sand", roof="cliff", sky="corsair", sun=(255, 236, 200, 150), amb=(176, 200, 226, 420), angle=305, pitch=-48, lamp=(255, 206, 140), longest=3750, budget=1850)
m, kit = w.m, Kit(w)
add = kit.surface
w.add("cliff", F_.blend(F_.dyed("cliff_side", (154, 139, 117), 512, 512, keep=.25, contrast=1.0), F_.dyed("rock_face_03", (146, 134, 114), 512, 512, keep=.3, contrast=1.3), 3, .45, .3), 1.2)
w.add("cave", F_.dyed("cliff_side", (112, 104, 94), 256, 256, keep=.15, contrast=1.0), 1.5)
add("sand", "coast_sand_01", 512, .9, 1.25, (1.06, 1, .88)), add("seabed", "coast_sand_01", 256, 1.6, .9, (.8, 1.02, 1.0)), add("shelf", "rock_face_03", 512, .8, .95, (.96, 1, 1.02), .5)
add("coral", "coral_fort_wall_02", 512, .7, 1.05, (1.02, 1, .94)), add("flag", "coral_stone_wall", 256, 1, 1.0)
add("hullwood", "weathered_brown_planks", 512, .55, .80, (1, .96, .9), .8), add("holdwood", "weathered_plank_siding", 256, .8, 1.35, (1.02, .98, .92)), add("deckwood", "brown_planks_09", 256, .7, .80, (1, .95, .88), .8)
add("deckturn", "brown_planks_09", 256, .7, .80, (1, .95, .88), .8, turn=1), add("wale", "weathered_brown_planks", 128, .5, .55, (1, .94, .86), .7), add("planks", "brown_planks_03", 256, .6, 1.0, (1.06, 1, .9)), add("greywall", "brown_planks_03", 256, .7, .86, (1, 1, .98))
add("mastwood", "weathered_brown_planks", 128, .6, .85, (1.05, 1, .9), .6, turn=1), add("trunk", "weathered_brown_planks", 128, .5, .6, (1, .97, .92), .5, turn=1)
for k, v in (("thatch", ("reed_roof_04", 1.0)), ("eaves", ("old_planks_02", .7)), ("gable", ("brown_planks_03", .8)), ("base", ("coral_stone_wall", .8)), ("hutin", ("old_planks_02", .95))):
    add(k, v[0], 256, .7, v[1])
import pirate as _R  # noqa: E402
w.add("!sea", _R.sea(), 2)
R_ = random.Random(5)


def rough(pts, amp=30, step=210):
    """A cliff line: the outline with bays and noses."""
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


def out(name, pts, z, top=620, amp=30, floor=None, wall=None, **kv):
    w.place(name, rough(pts, amp), z, top, floor=floor or ("seabed" if z < -20 else "shelf"), wall=wall, **kv)


def cavern(name, pts, z, h, amp=16, floor="shelf", wall="cave", rank=1, step=160):
    w.inside(name, rough(pts, amp, step), z, h, wall, floor, "cave", rank=rank)


def tunnel(name, pts, wide=130, h=136, floor="shelf", sky=0, wall=None, **kv):
    w.lane(name, [(x, y, z, wide) for x, y, z in pts], sky, wall=wall or (None if sky else "cave"), floor=floor, ceil="sky" if sky else "cave", h=None if sky else h, **kv)


SEA = -176
# ------------------------------------------------------------ the landing beach
out("cove", [(2300, 180), (3200, 180), (3260, 620), (2250, 640)], 8, 560, floor="sand")
out("cove mouth", [(2480, 600), (2800, 600), (2840, 960), (2550, 960)], 8, 560, amp=14, floor="sand")
# the camp of the terrorists behind it: without this walk they would be in the cave before anybody can hold it
_keep = R_.getstate()                                         # added later: the cliffs of the rest of the map stay as they were
out("camp", [(640, 170), (1270, 160), (1310, 690), (650, 760)], 8, 560, floor="sand")
tunnel("camp path", [(1230, 290, 8), (1700, 215, 8), (2050, 225, 8), (2330, 265, 8)], 170, sky=560, floor="sand")
R_.setstate(_keep)
# ------------------------------------------------------------ four basins of the lagoon, and the narrows between them
out("town water", [(1800, 1100), (2350, 900), (3200, 900), (3560, 1250), (3450, 1900), (3000, 2200), (2250, 2180), (1800, 1750)], SEA, 640)
out("town beach", [(2250, 900), (3000, 880), (3050, 1010), (2260, 1020)], 8, 640, amp=10, floor="sand")
w.lane("town surf", [(2600, 1010, 8, 420), (2600, 1300, -110, 420)], 640, floor="sand", rank=1, rise=0)
out("west water", [(600, 2600), (1000, 2280), (1700, 2230), (2150, 2550), (2260, 3200), (2060, 3900), (1400, 4200), (800, 3980), (520, 3300)], SEA, 700)
cavern("arch south", [(1720, 1680), (2020, 1800), (1600, 2080), (1960, 2420), (1560, 2400), (1270, 2080)], SEA, 305, floor="seabed")
out("north water", [(2700, 3020), (3250, 2860), (3800, 3000), (4060, 3500), (3800, 4000), (3150, 4120), (2700, 3880)], SEA, 660)
cavern("arch long", [(2660, 2100), (3020, 2100), (3470, 2560), (3110, 3000), (2760, 3060), (3110, 2570)], SEA, 305, floor="seabed")
out("east water", [(4000, 1500), (4500, 1300), (4900, 1640), (4880, 2400), (4500, 2760), (4000, 2500), (3850, 2000)], SEA, 640)
cavern("arch north", [(3760, 3090), (3930, 3260), (4100, 3040), (4450, 2640), (4160, 2440)], SEA, 305, floor="seabed")
cavern("arch west", [(2160, 3240), (2800, 3340), (2780, 3600), (2140, 3520)], SEA, 330, floor="seabed")
cavern("arch ledge", [(2140, 3440), (2790, 3540), (2780, 3610), (2140, 3530)], 24, 130)
cavern("arch east", [(3440, 1480), (3980, 1760), (3900, 2000), (3400, 1740)], SEA, 330, floor="seabed")
cavern("arch east ledge", [(3440, 1480), (3990, 1760), (3950, 1850), (3410, 1570)], 24, 130)
# ------------------------------------------------------------ shelves of rock at the water
out("west shelf", [(560, 2500), (1010, 2250), (1060, 2420), (720, 2760), (560, 2760)], 24, 700, amp=10)
out("north shelf", [(1000, 3960), (1900, 3950), (1960, 4260), (1400, 4260), (960, 4120)], 24, 700, amp=10)
out("brig shelf", [(3560, 3900), (3960, 3860), (3960, 4160), (3560, 4160)], 24, 660, amp=8)
out("east shelf", [(4480, 2560), (4860, 2380), (4960, 2560), (4720, 2860), (4480, 2800)], 24, 640, amp=8)
out("south shelf", [(4150, 1270), (4560, 1230), (4620, 1420), (4200, 1500)], 24, 640, amp=8)
# ------------------------------------------------------------ B: the smugglers' cave
cavern("cave", [(4960, 1450), (5330, 1500), (5440, 1950), (5380, 2300), (5000, 2330), (4930, 1900)], 24, 300)
cavern("cave mouth", [(4820, 1800), (4990, 1800), (4990, 2120), (4820, 2120)], 24, 200, amp=8)
cavern("cave pool", [(5130, 2080), (5330, 2080), (5330, 2290), (5130, 2290)], SEA, 500, rank=3, amp=8, floor="seabed")
tunnel("dive", [(4780, 2340, SEA), (5000, 2420, SEA), (5230, 2220, SEA)], 130, 110, "seabed")
cavern("cave gallery", [(4990, 2230), (5390, 2230), (5410, 2520), (4980, 2520)], 160, 164)
# rooms where the tunnels bend: a grotto under a hole in the rock, a store, a guard room
cavern("cave grotto", [(1060, 1240), (1420, 1200), (1500, 1520), (1300, 1720), (1020, 1600)], 8, 230)
w.inside("grotto light", rough([(1210, 1380), (1370, 1370), (1380, 1520), (1230, 1530)], 14, 90), 8, 760, "cliff", "sand", "sky", rank=1)
cavern("cave pond", [(1050, 1320), (1190, 1330), (1180, 1560), (1060, 1560)], -90, 300, rank=3, amp=8, floor="seabed")
cavern("cave store", [(4060, 560), (4420, 560), (4480, 860), (4260, 960), (4040, 800)], 8, 170)
cavern("cave guard", [(4640, 4010), (4950, 4060), (5010, 4330), (4760, 4420), (4600, 4280)], 160, 170)
# ------------------------------------------------------------ paths in the rock
tunnel("west tunnel", [(2300, 420, 8), (1900, 480, 8), (1500, 850, 8), (1180, 1450, 8), (900, 2000, 24), (880, 2420, 24)])
tunnel("east tunnel", [(3200, 400, 8), (3650, 480, 8), (4250, 780, 8), (4800, 1080, 24), (5080, 1520, 24)])
tunnel("store tunnel", [(4560, 1390, 24), (5010, 1620, 24)], 120)
tunnel("shore tunnel", [(4250, 780, 8), (4380, 1300, 24)], 120)
# ------------------------------------------------------------ the sea fort
out("fort", [(3300, 4460), (4500, 4460), (4500, 5150), (3300, 5150)], 160, 500, amp=0, wall="coral", floor="flag")
tunnel("fort steps", [(3760, 4470, 160), (3760, 4080, 24)], 170, sky=660, wall="coral", floor="flag")
tunnel("cliff path", [(3310, 4760, 160), (2750, 4760, 160), (2250, 4520, 160), (1960, 4200, 160), (1900, 3960, 160)], 180, sky=700)
tunnel("shelf steps", [(2350, 4560, 160), (2000, 4480, 100), (1640, 4200, 24)], 130, 150)
tunnel("gallery", [(4490, 4700, 160), (4850, 4200, 160), (5080, 3500, 160), (5200, 2900, 160), (5200, 2480, 160)], 140, 140)
tunnel("east steps", [(5080, 3500, 160), (4800, 3100, 60), (4660, 2780, 24)], 124, 140)
for x, y, t in ((3900, 4800, "coral"), (3000, 4500, "cliff"), (4700, 4500, "cliff"), (3000, 5100, "cliff"), (1400, 3000, "cliff"), (2700, 1500, "cliff"), (4400, 2000, "cliff"), (3300, 3500, "cliff"), (2700, 300, "cliff"), (4700, 3800, "cliff")):
    w.quarter(x, y, t)

T0, C0 = w.P(960, 450), w.P(4130, 4850)
for n, (x, y), z, t, yaw in (("T", T0, 8, 1, 340), ("CT", C0, 160, 2, 270)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -45, 30, 105)], z, yaw, (x - 300, y - 250, z, x + 300, y + 250, z + 160))
    w.meta["starts"][n] = (x, y, z)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "GALLEON", (1400, 3150), 16, (2.2, 5)), ("B", "CAVE", (5180, 1800), 24, (2.4, 3))):
    a, b = (C(v) for v in w.P(*p))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("beach", 2600, 950, 8), ("west shelf", 800, 2600, 24), ("north shelf", 1300, 4100, 24), ("brig shelf", 3760, 4000, 24), ("east shelf", 4650, 2700, 24), ("south shelf", 4350, 1380, 24), ("cave gallery", 5200, 2430, 160), ("cliff path", 2250, 4540, 160), ("fort", 3500, 4600, 160)):
    w.meta["places"][n] = (*w.P(x, y), z)
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
