"""de_lofoten: a fishing village in the snow round a harbour. Everybody meets on the island in the middle, or goes round it, or under it."""
import math
import random
import sys
from town import Town
from wild import *
import assets as A
import photo as F_
import lofoten as N
from kit import Kit
from ships import ladder, lump, pier
from streets import Dress

F_.install()
w = Town("de_lofoten", "Lofoten", """
Terrorists: you came with the ferry. Blow up the fish hall (A) or the slip where the boats are mended (B).
Counter-Terrorists: you hold the village above the harbour.
Thin ice breaks. Below it a channel runs under the shore to the hatch in the fish hall.
Fish goes up to the loft on the hoist, and so do you. A shot at the overhanging snow shuts the tunnel.
""", (2800, 2650), top=900, bottom=-320, wall="cliff", floor="snow", roof="cliff", sky="lofoten", sun=(255, 210, 156, 140), amb=(150, 180, 222, 300), angle=62, pitch=-30, lamp=(255, 196, 124), longest=3500, budget=1750)
m, kit = w.m, Kit(w)
add = kit.surface
_rock = F_.blend(F_.dyed("cliff_side", (104, 106, 112), 512, 512, keep=.12, contrast=1.05), F_.dyed("rock_face_03", (98, 102, 110), 512, 512, keep=.15, contrast=1.25), 3, .45, .3)
_snow = F_.surface("snow_02", 512, 512, 1.2, (.98, 1.0, 1.04))
w.add("cliff", N.ledges(_rock, _snow), 2)
w.add("cave", F_.dyed("rock_face_03", (96, 98, 104), 256, 256, keep=.15, contrast=1.1), 1.5)
add("snow", "snow_01", 512, 2, 1.02, (1, 1.01, 1.05)), add("drift", "snow_02", 256, 2, 1.08, (1, 1.01, 1.04)), add("snowroof", "snow_02", 256, 2.2, 1.1, (1, 1.01, 1.04))
add("seabed", "coast_sand_rocks_02", 256, 3.5, .7, (.8, .98, 1.02)), add("stonebase", "medieval_wall_01", 256, .7, .85, (.95, 1, 1.05), .5), add("gravel", "asphalt_02", 256, 1, .9, (1, 1, 1.04))
for k_ in N.COLOURS:
    w.add("wall" + k_, N.boards(N.COLOURS[k_]), .95)
w.add("panel", N.boards((186, 182, 164)), .85), w.add("panelblue", N.boards((104, 128, 140)), .85), w.add("panelgreen", N.boards((122, 138, 112)), .85)
w.add("casing", N.pic("white"), 1), w.add("ice", N.ice(), 2), w.add("thinice", N.thin(), 1.5)
add("planks", "weathered_planks", 256, 1.25, 1.0, (1, .98, .96), .6), add("floorwood", "brown_planks_03", 256, 1.0, .95), add("rawboards", "weathered_plank_siding", 256, 1.0, 1.2, (1, .96, .9), .7)
add("trunk", "weathered_brown_planks", 128, 2, .62, (1, .98, .95), .5, turn=1), add("eaves", "weathered_planks", 256, 1.7, .8, (1, .96, .9), .7), add("sill", "weathered_planks", 256, .6, .7, turn=1)
kit.tex.update(planks="planks", trunk="trunk", eaves="eaves", thatch="snowroof", gable="planks", base="stonebase", hutin="rawboards")
R_ = random.Random(12)


def rough(pts, amp=30, step=230):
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


def out(name, pts, z, top=620, amp=26, floor=None, wall=None, **kv):
    w.place(name, rough(pts, amp), z, top, floor=floor or ("seabed" if z < -60 else "snow"), wall=wall, **kv)


def tunnel(name, pts, wide=150, h=140, floor="gravel", sky=0, wall=None, **kv):
    w.lane(name, [(x, y, z, wide) for x, y, z in pts], sky, wall=wall or (None if sky else "cave"), floor=floor, ceil="sky" if sky else "cave", h=None if sky else h, **kv)


SEA, WET = -190, -44
# ------------------------------------------------------------ the harbour and the island in it
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
SEA_ = Polygon(rough([(1050, 1400), (2100, 1230), (3300, 1330), (3980, 1750), (4060, 2500), (3720, 3060), (2900, 3260), (1900, 3220), (1000, 2950), (850, 2300)], 26))
# six ridges of rock stand in it, solid up to the sky: channels and jetties run between them. Without them everybody sees (and the engine draws) the whole village at once.
state_ = R_.getstate()                                                                                # everything after this keeps the shape it had without the ridges
RIDGES = [Polygon([(round(a), round(b)) for a, b in rough(q, 16, 130)]) for q in (
    [(1270, 1720), (1760, 1710), (1850, 1840), (2030, 2060), (2010, 2220), (1720, 2280), (1530, 2130), (1240, 2110)],
    [(1590, 2570), (1720, 2550), (2110, 2490), (2210, 2650), (2220, 2860), (2050, 2920), (1690, 2910)],
    [(2720, 2600), (2900, 2580), (3290, 2720), (3370, 2790), (3280, 2860), (2730, 2870)],
    [(2200, 1760), (2670, 1730), (2670, 1850), (2560, 1930), (2330, 1930)],
    [(3100, 1600), (3340, 1570), (3350, 2090), (3220, 2180), (3130, 1990), (2960, 1910), (3040, 1790)],
    [(3630, 2770), (3900, 2700), (4200, 2700), (4200, 3200), (3640, 3200)])]
cut_ = sorted({0, 9000, *(round(r.representative_point().x) for r in RIDGES)})
for i_, (a_, b_) in enumerate(zip(cut_, cut_[1:])):                                                 # a place has no holes: cut through every ridge
    g_ = SEA_.difference(unary_union(RIDGES)).intersection(box(a_, 0, b_, 9000))
    for k_, q_ in enumerate(getattr(g_, "geoms", [g_])):
        if q_.area > 3000:
            out(f"harbour {i_} {k_}", [(round(a), round(b)) for a, b in list(q_.exterior.coords)[:-1]], SEA, 560, amp=0)
R_.setstate(state_)
out("holmen", [(2240, 2040), (2880, 1980), (3080, 2300), (2860, 2640), (2320, 2600), (2150, 2330)], 24, 600, amp=12, rank=4)
# ------------------------------------------------------------ south: where the ferry lands
out("south quay", [(1300, 420), (3000, 380), (3420, 640), (3400, 1330), (3300, 1370), (2100, 1250), (1420, 1440), (1000, 1330), (1040, 700)], 8, 470, rank=3, amp=10)
out("row", [(3340, 600), (4060, 560), (4480, 900), (4620, 1640), (3960, 1800), (3840, 1690), (3320, 1370)], 8, 450, rank=3, amp=10)
# ------------------------------------------------------------ west: the breakwater, the cove under ice, the racks
w.lane("mole", [(1180, 1240, 8, 230), (980, 1700, 24, 210), (900, 2250, 24, 210), (1000, 2820, 24, 230)], 540, floor="snow", rank=3, rise=0)
out("headland", [(700, 2780), (1060, 2860), (1500, 3040), (1680, 3170), (1700, 3700), (1840, 3990), (1500, 4150), (1440, 4420), (760, 4420), (480, 3800), (520, 3050)], 24, 470, rank=3)
out("cove", [(840, 3360), (1360, 3300), (1440, 3900), (1180, 4080), (760, 3900)], SEA, 470, rank=4, amp=14)
# ------------------------------------------------------------ north: the quay of the fish hall, the road above
out("north quay", [(1600, 3150), (1920, 3160), (1930, 3200), (2900, 3200), (3420, 3040), (3740, 3020), (3780, 3560), (3420, 3945), (1620, 3945)], 24, 600, rank=3, amp=0)
w.lane("road", [(3900, 4240, 152, 280), (3300, 4060, 152, 260), (1900, 4060, 152, 260)], 600, floor="snow", rank=2)
w.lane("road down", [(2000, 4060, 152, 240), (1720, 4130, 152, 220), (1500, 4060, 34, 220), (1400, 4000, 24, 220)], 560, floor="snow", rank=5, rise=0)
out("village", [(3760, 3760), (4500, 3560), (5000, 3700), (5080, 4400), (4700, 4800), (3900, 4780), (3700, 4300)], 152, 590, rank=3)
w.lane("quay steps", [(3560, 4140, 152, 220), (3560, 3960, 152, 220), (3560, 3580, 24, 220)], 600, floor="snow", rank=4)
for n, z, q in (("nook west", 24, [(1770, 3880), (1960, 3880), (1960, 4000), (1770, 4000)]), ("nook east", 24, [(3320, 3860), (3480, 3860), (3480, 4000), (3320, 4000)]), ("nook steps", 152, [(3600, 3900), (3780, 3900), (3780, 4110), (3600, 4110)])):
    out(n, q, z, 600, rank=1, amp=0)                                                              # no thin fins of rock between the fields
# ------------------------------------------------------------ east: the slip
out("slip yard", [(3930, 1660), (4760, 1560), (5060, 2200), (4860, 2900), (4180, 2960), (4010, 2700), (4020, 2400)], 24, 460, rank=3, amp=16)
w.lane("yard road", [(4420, 3660, 152, 230), (4440, 3480, 152, 230), (4400, 3040, 24, 230), (4390, 2900, 24, 230)], 540, floor="snow", rank=2, rise=0)
w.lane("slipway", [(4330, 2180, 24, 260), (4240, 2180, 24, 260), (3760, 2180, -150, 260), (3700, 2180, -150, 260)], 500, floor="planks", rank=5, rise=0)
w.lane("cove south", [(1100, 3080, 24, 240), (1100, 3130, 24, 240), (1100, 3420, -36, 240), (1100, 3470, -36, 240)], 470, floor="snow", rank=5, rise=0)
w.lane("cove east", [(1700, 3560, 24, 220), (1640, 3575, 24, 220), (1360, 3640, -36, 220), (1310, 3650, -36, 220)], 470, floor="snow", rank=5, rise=0)
w.lane("cove north", [(980, 4300, 24, 220), (980, 4240, 24, 220), (980, 3960, -36, 220), (980, 3910, -36, 220)], 470, floor="snow", rank=5, rise=0)
out("open sea", [(200, 1340), (930, 1300), (930, 2880), (200, 2780)], SEA, 480, rank=1, amp=0)
out("hatch", [(2070, 3350), (2170, 3350), (2170, 3450), (2070, 3450)], SEA, 600, rank=6, amp=0)
# ------------------------------------------------------------ in the rock
tunnel("road tunnel", [(4950, 2300, 24), (5250, 2700, 24), (5260, 3300, 110), (5120, 3760, 152), (4950, 4000, 152)], 170, 150)
tunnel("south tunnel", [(4300, 800, 8), (4760, 960, 8), (5020, 1420, 24), (4860, 1900, 24)], 160, 146)
tunnel("channel", [(1300, 3700, SEA), (1600, 3610, SEA), (2120, 3430, SEA), (2230, 3110, SEA)], 130, 118, "seabed", rank=5)
for x, y, t in ((2700, 2400, "cliff"), (4900, 5000, "cliff"), (200, 200, "cliff"), (-300, 2050, "sky"), (900, 3700, "cliff"), (1500, 1000, "cliff"), (1700, 2050, "cliff")):
    w.quarter(x, y, t)

T0, C0 = w.P(1540, 830), w.P(4560, 4320)
for n, (x, y), z, t, yaw in (("T", T0, 8, 1, 45), ("CT", C0, 152, 2, 225)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -45, 30, 105)], z, yaw, (x - 300, y - 250, z, x + 300, y + 250, z + 160))
    w.meta["starts"][n] = (x, y, z)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "FISH HALL", (2400, 3480), 24, (4.6, 2.6)), ("B", "SLIP", (4600, 2370), 24, (3.0, 3.6))):
    a, b = (C(v) for v in w.P(*p))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("island", 2430, 2100, 24), ("mole", 900, 2250, 24), ("headland", 620, 3300, 24), ("north quay", 3300, 3500, 24), ("road", 2700, 4060, 152), ("row", 4300, 1250, 8), ("road tunnel", 5255, 3000, 70), ("yard road", 4420, 3300, 100), ("south quay", 2430, 980, 8)):
    w.meta["places"][n] = (*w.P(x, y), z)
for a_ in w.areas2:                                                                                   # one height for the sky: every step in it is seen, and costs, from half the map
    if a_.open:
        a_.z1 = 560
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
