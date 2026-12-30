"""Houses, boats, racks and gear of the village. Positions are plan positions, like in generate.py."""
import sys
from pathlib import Path
import shapely as _sh
import pirate as R
import soviet as V
import venice as VE
from gadgets import Gadgets
from medina import bed
D_ = Dress(w, {"iron stove": 90, "smack": 330, "cradle": 90, "barrel": 30, "coil": 40, "cabinlamp": 18, "rack_": 90, "workbench": 110, "bunk": 36, "harbourlamp": 46, "table": 24, "couch": 60, "stool": 16}, gone=("iron stove", "cabinlamp", "coil", "table", "bunk", "stool", "sledge", "bench", "workbench", "couch", "codline", "beam", "switch"))
D_.frail = {"barrel": (1, 40), "stool": (1, 15), "fishbox": (1, 30)}
w.loose = []                                                                          # small crates break
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 220, 200, 520, 420
w.chop(400)
w.houses_drawn = True
w.piers_drawn = True
for k_, q_ in (("netting", lambda: R.netting(far=True)), *((f"fishbox{n}", lambda n=n: N.fishbox(n, n, True)) for n in (1, 2, 3))):              # see-through nets and slats: the light versions are made by hand
    w.middle[k_] = w.simple[k_] = q_()
for n in (1, 2, 3):
    w.simple[f"fishbox{n}"] = N.fishbox(n, n, 2)
rnd = random.Random(7)
at, wall = D_.at, D_.wall
H_ = N.House
B = lambda x0, y0, z0, x1, y1, z1, tex, to=None: m.box(*w.P(x0, y0), z0, *w.P(x1, y1), z1, tex, m.detail if to is None else to)  # noqa: E731


def far(name, mesh):
    w.middle[name] = w.simple[name] = mesh()


# ------------------------------------------------------------ the sea and the ice
w.add("!fjord", R.sea((30, 52, 62)), 2)
S1 = 1152
for i in range(5):
    for j in range(5):
        x0, y0 = -2880 + i * S1, -2880 + j * S1
        if any(a.z0 < -60 and a.poly.intersects(_sh.box(x0, y0, x0 + S1, y0 + S1)) for a in w.areas2):
            b = []
            m.box(x0, y0, SEA, x0 + S1, y0 + S1, WET, {"top": "!fjord", "*": "NULL"}, b)
            w.water(b, amount=226, wave=0)
            m.box(x0, y0, WET - 8, x0 + S1, y0 + S1, WET, {"top": "HINT", "*": "SKIP"}, m.world)
w.dive = 0
THIN = ((1010, 3600, 1130, 3720), (1190, 3790, 1300, 3900), (820, 3560, 920, 3670))
(ix0, iy0), (ix1, iy1) = w.P(700, 3260), w.P(1480, 4120)
m.shell((ix0, iy0, WET, ix1, iy1, WET + 8), [(*w.P(a, b_), WET - 1, *w.P(c, d), WET + 9) for a, b_, c, d in THIN], {"*": "ice"}, m.detail)
for a, b_, c, d in THIN:
    for x, y, i, j in ((a, b_, 1, 1), (c, b_, -1, 1), (c, d, -1, -1), (a, d, 1, -1)):                 # thick ice in the corners: the thin place is round, not square
        u, v = rnd.randint(26, 52), rnd.randint(26, 52)
        m.hull([(*w.P(*p), z) for p in ((x, y), (x + i * u, y), (x, y + j * v)) for z in (WET - 1, WET + 8)], "ice", m.detail)
    b = []
    m.box(*w.P(a, b_), WET, *w.P(c, d), WET + 7, {"*": "thinice"}, b), m.ent("func_breakable", b, material=0, health=25, spawnflags=0)

# ------------------------------------------------------------ A: the fish hall
HALL = H_(w, 2400, 3480, 0, 820, 400, 32, eave=250, wall="red", inner="rawboards", over=26, floorhole=(-330, -130, -230, -30), storeys=((144, (60, 402), (162, 136, 302, 192)),),
          holes=(("s", -300, -180, 0, 118), ("s", 130, 240, 0, 118), ("s", -90, -46, 46, 100), ("s", 20, 64, 46, 100), ("s", 300, 344, 46, 100), ("s", 180, 226, 176, 226), ("w", -60, 60, 0, 124), ("w", -36, 36, 170, 226), ("e", -130, -66, 0, 108), ("e", -36, 36, 144, 252),
                 ("n", -170, -106, 0, 108), ("n", 100, 164, 144, 246), ("n", -330, -286, 46, 100)),
          windows=(("s", -150, 160, 44, 58, "l"), ("s", -20, 160, 44, 58, "d"), ("s", 90, 160, 44, 58, "l"), ("s", 320, 160, 44, 58, "d"), ("s", -340, 160, 44, 58, "d"), ("w", 0, 300, 40, 50, "l"), ("w", -130, 60, 44, 58, "l"), ("w", 130, 60, 44, 58, "d"),
                   ("e", 120, 50, 44, 58, "l"), ("n", 20, 60, 44, 58, "d"), ("n", 280, 60, 44, 58, "l"), ("n", -40, 180, 44, 50, "l"), ("n", -240, 180, 44, 50, "d")))
HALL.inner_wall("v", 60, -192, 192, holes=((-150, -80, 0, 108), (70, 140, 0, 108)), high=136)
HALL.inner_wall("u", 10, 63, 402, holes=((150, 214, 0, 108),), high=136)
for u in (-270, -140, -10):                                                                       # tie beams
    HALL.beam(D_, u - 6, -192, 238, u + 6, 192, 250)
for u, v in ((-140, 0), (-10, 0), (230, 100), (230, -110)):
    HALL.beam(D_, u - 6, v - 6, 0, u + 6, v + 6, 238 if u < 0 else 136, True)
HALL.solid(158, 132, 144, 302, 136, 182, "casing", m.detail), HALL.solid(158, 136, 144, 162, 192, 182, "casing", m.detail)      # rails round the stairwell
HALL.stair(150, 302, 0, 144, 140, 190)
HALL.solid(60, -190, 144, 65, 190, 182, "rawboards", m.detail)                                     # breastwork of the loft
pier(w, (2532, 3700, 176), (2532, 3935, 154), posts=False, wide=84)
for u, v, z, val in ((-270, 15, 214, 190), (-10, -90, 214, 190), (-10, 150, 214, 190), (200, -100, 120, 150), (340, -60, 120, 120), (240, 100, 120, 130), (150, 0, 300, 170), (330, 0, 300, 170)):
    HALL.lamp(u, v, z, val)
    if z < 220:
        HALL.put(D_, "cabinlamp", N.cabinlamp, u, v, z + (24 if z > 200 else 22))

# the hoist: a pallet that takes fish, or you, up to the loft
G_ = Gadgets(m, w.name)
E_ = HALL.plan(410, 0)
hx, hy = w.P(*E_)
b = []
m.box(hx + 4, hy - 40, 26, hx + 88, hy + 40, 32, "planks", b), m.box(hx + 4, hy - 40, 24, hx + 88, hy - 30, 26, "trunk", b), m.box(hx + 4, hy + 30, 24, hx + 88, hy + 40, 26, "trunk", b)
m.ent("func_door", b, targetname="hoist", angles="-90 0 0", speed=62, wait=-1, lip=8 - 144, dmg=0, spawnflags=32, movesnd=0, stopsnd=0)
for u, v, z, yaw, x0, x1 in ((410, 56, 46, -90, 0, 8), (402, -52, 190, 90, -16, -8)):                   # a switch at the quay and one beside the loft door
    HALL.put(D_, f"switch{z}", N.switch, u, v, z, yaw), m.box(hx + x0, hy + v - 8, 32 + z - 11, hx + x1, hy + v + 8, 32 + z + 11, "NULL", b := [])
    m.ent("func_button", b, target="hoist", wait=2, speed=5, spawnflags=1, sounds=0)
w.meta["allowed"] = 4700                                                                              # along the road and over the bay, 4 seconds of open water
w.meta["hoist"] = (hx + 46, hy, 32, 176)

# ------------------------------------------------------------ the island: the sea house
SEAH = H_(w, 2610, 2300, 8, 420, 270, 32, eave=248, wall="ochre", inner="panel", storeys=((128, (-202, 202), (-190, 60, -62, 127)),), floor="floorwood",
          holes=(("s", -150, -90, 0, 106), ("n", 90, 150, 0, 106), ("e", -84, -24, 0, 106), ("s", 60, 106, 44, 96), ("n", -110, -66, 44, 96), ("s", -60, -14, 170, 222), ("s", 110, 156, 170, 222), ("n", 20, 66, 170, 222), ("w", -24, 24, 170, 222), ("e", 10, 56, 170, 222)),
          windows=(("s", 160, 44, 44, 54, "l"), ("s", -10, 44, 44, 54, "l"), ("n", 0, 44, 44, 54, "l"), ("n", -170, 44, 44, 54, "l"), ("w", 60, 44, 44, 54, "l"), ("w", -60, 44, 44, 54, "l"), ("e", 70, 44, 44, 54, "l"), ("s", -150, 170, 44, 52, "l"), ("n", -100, 170, 44, 52, "d"), ("n", 140, 170, 44, 52, "l"),
                   ("w", 0, 282, 36, 44, "d"), ("e", 0, 282, 36, 44, "l")))
SEAH.inner_wall("v", -30, -127, 127, holes=((-90, -30, 0, 104),), high=120)
SEAH.strip("x", -27, 202, 6, 20, "panelblue", [(60, 120, 0, 104)], 0, 120)
SEAH.stair(-86, -190, 0, 128, 62, 126, n=9)
SEAH.strip("y", -127, 127, 6, 20, "panelgreen", [(-60, 0, 128, 236)], 128, 420)
SEAH.solid(-150, 54, 128, -62, 59, 164, "casing", m.detail)
for u, v, z in ((-110, -40, 118), (90, -60, 118), (90, 80, 118), (-90, -20, 244), (120, 0, 244)):
    SEAH.lamp(u, v, z - 24, 150), SEAH.put(D_, "cabinlamp", N.cabinlamp, u, v, z + (0 if z < 200 else 10))
    if z > 200:
        SEAH.beam(D_, u - 4, -117, 254, u + 4, 117, 264)                                              # a tie beam for the lamp

# ------------------------------------------------------------ cabins of the fishermen: rorbuer
CAB = {}


def cabin(k, x, y, yaw, z, a=320, b=230, col="red", inner="panel", deck=0, doors=(("s", -70), ("n", 80)), part=0, wins=(("s", 70), ("n", -70), ("w", 0), ("e", 0))):
    h = [(s, u - 30, u + 30, 0, 104) for s, u in doors] + [(s, u - 23, u + 23, 44, 94) for s, u in wins[:2]]
    c = H_(w, x, y, yaw, a, b, z, eave=128, wall=col, inner=inner, holes=h, floor="floorwood", name=f"cabin{k}",
           windows=[(s, u, 46, 44, 50, "l") for s, u in wins[2:]] + [("w", 0, 146, 34, 38, "l"), ("e", 0, 146, 34, 38, "d")])
    c.strip("y", -b / 2 + 8, b / 2 - 8, 6, part, inner, [(-32, 30, 0, 104)], 0)
    for u in (-a / 4 + part / 2, a / 4 + part / 2):
        c.lamp(u, 0, 100, 140), c.beam(D_, u - 4, -b / 2 + 8, 128, u + 4, b / 2 - 8, 138), c.put(D_, "cabinlamp", N.cabinlamp, u, 0, 128)
    CAB[k] = c
    return c


cabin("quay", 2640, 800, 14, 16, part=20)
far("stilt", lambda: N.stilts(330, 200, 160, True, 240))
cabin("water", 2820, 1560, -6, 24, 330, 240, "red", "panelblue", part=-20)
w.model("stilt", lambda: N.stilts(330, 200, 110, True, 240), *w.P(2820, 1560), 16, -6)
for x0, y0, x1, y1 in ((2620, 1400, 3020, 1720),):                                               # the deck it stands on
    c = CAB["water"]
    for q in c.minus((-205, -175, 205, 175), (-165, -120, 165, 120)):
        c.solid(q[0], q[1], -8, q[2], q[3], 0, {"*": "trunk", "top": "planks", "bottom": "planks"}, m.detail)
cabin("green", 3790, 960, 22, 16, 320, 230, "green", "panel", part=-30, doors=(("s", 80), ("w", 40)), wins=(("n", -70), ("e", 30), ("s", -60), ("n", 60)))
cabin("quayside", 3230, 3500, -12, 32, 310, 220, "white", "panelgreen", part=10, doors=(("s", 60), ("w", -30)), wins=(("s", -80), ("e", 40), ("n", 70), ("n", -70)))
cabin("shop", 4270, 3960, 8, 160, 380, 250, "ochre", "panel", part=50, doors=(("s", -80), ("e", -60)), wins=(("s", 60), ("n", 0), ("n", 130), ("w", 0)))

# houses that stay shut: somebody is at home in some
SHUT = ((1930, 520, 4, 460, 250, 8, "ochre", 210), (3110, 530, -7, 300, 210, 8, "red", 128), (1240, 760, 82, 320, 230, 8, "white", 140), (4230, 1390, 64, 300, 210, 8, "red", 128), (3560, 1150, 12, 230, 180, 8, "grey", 110),
        (4240, 1800, -14, 250, 170, 24, "green", 118), (4220, 4640, -8, 380, 240, 152, "white", 200), (4960, 4600, 58, 300, 220, 152, "red", 140), (1290, 4270, 6, 260, 180, 24, "grey", 116), (4010, 4140, 48, 240, 180, 152, "green", 124), (1790, 3275, 82, 240, 170, 24, "ochre", 122))
for x, y, yaw, a, b, z, col, e in SHUT:
    n2 = 2 if e > 180 else 1
    wins, half = [], a / 2 - 50
    for s, L in (("s", half), ("n", half), ("w", b / 2 - 55), ("e", b / 2 - 55)):
        for f in range(n2):
            for i, u in enumerate(np.linspace(-L, L, max(1, round(2 * L / 105) + 1))):
                if col == "grey" and i % 2 or (s == "s" and f == 0 and abs(u) < 44):
                    continue
                wins.append((s, float(u), 46 + f * 100, 42, 52 if f == 0 else 46, "l" if rnd.random() < .45 else "d"))
    H_(w, x, y, yaw, a, b, z, eave=e, wall=col, closed=True, windows=wins, doors=(("s", 0, {"red": "white", "white": "green", "ochre": "green", "green": "white", "grey": "red"}[col]),))

# ------------------------------------------------------------ B: the slip, the shed, the smack on her cradle
SHED = H_(w, 4640, 2730, -8, 380, 250, 32, eave=170, wall="grey", inner="rawboards", holes=(("s", -90, 90, 0, 150), ("w", -30, 34, 0, 106), ("n", 90, 134, 46, 98)), windows=(("e", 0, 50, 44, 54, "d"), ("s", 145, 60, 40, 50, "d"), ("w", 0, 190, 36, 40, "d")))
for u in (-60, 60):
    SHED.beam(D_, u - 5, -117, 170, u + 5, 117, 180)
SHED.lamp(-60, 0, 140, 170), SHED.lamp(110, 0, 140, 150), SHED.put(D_, "cabinlamp", N.cabinlamp, -60, 0, 170), SHED.put(D_, "cabinlamp", N.cabinlamp, 60, 0, 170)
N.smack(D_, 4570, 2180, 50, 90)
at("cradle", N.cradle, 4570, 2180, 24, 0, more=[(x - 8, s_ * 82 - 8, 0, x + 8, s_ * 82 + 8, 68) for x in (-170, -10, 150) for s_ in (-1, 1)])

# ------------------------------------------------------------ jetties
pier(w, (1900, 1215, 10), (1900, 1300, 24), (1900, 1720, 24), (2250, 2120, 24))
pier(w, (2790, 1230, 10), (2800, 1392, 24), posts=False), pier(w, (2850, 1735, 24), (2790, 1860, 24), (2740, 2030, 24))
pier(w, (2470, 2580, 24), (2360, 2860, 24), (2580, 3040, 24), (2580, 3260, 24))
pier(w, (3040, 2330, 24), (3500, 2430, 24), (4060, 2600, 24)), pier(w, (2190, 2330, 24), (1700, 2420, 24), (1450, 2240, 24), (960, 2240, 24))
pier(w, (3640, 1400, 10), (3600, 1500, 24), (3500, 1850, 24), (3500, 2430, 24)), pier(w, (3500, 2430, 24), (3500, 2830, 24), (3380, 3130, 24))
for x, y, z1, d in ((1900 + 48, 1550, 24, 0), (3500 - 48, 2100, 24, 180), (1551, 2374, 24, 126), (2120, 3352, 34, 90), (2580 + 48, 3130, 24, 0), (3060, 2210, 24, 330), (2108, 2392, 24, 80)):
    ladder(w, x, y, -120, z1, d)

# ------------------------------------------------------------ smacks and rowboats
for x, y, yaw in ((1660, 1560, 4), (2130, 1480, 178), (1420, 2560, 74), (2990, 3030, 2)):
    N.smack(D_, x, y, WET - 27, yaw)
far("rowboat", lambda: N.rowboat(True))
for x, y, yaw, z in ((2530, 1600, 40, WET - 8), (3300, 2560, 100, WET - 8), (1180, 1900, 12, WET - 8), (3720, 1700, 150, WET - 8), (1720, 3040, 100, WET - 8), (4740, 1720, 60, 24), (1480, 3060, 30, 24)):
    at("rowboat", N.rowboat, x, y, z, yaw, more=((-24, -84, 0, 24, 84, 24),))

# ------------------------------------------------------------ racks of cod
for k, (x, y, yaw, L) in enumerate(((640, 3300, 82, 420), (1120, 2920, 8, 420), (600, 3950, 96, 420), (900, 4330, 178, 300), (3560, 3300, 35, 300), (1360, 1080, 20, 300), (4420, 820, 40, 300) if False else (3000, 940, 80, 300))):
    n = f"rack{L}_{k % 2}"
    far(n, lambda: N.rack(L, far=1))
    X, Y = at(n, lambda: N.rack(L, seed=k % 2), x, y, None, yaw)
    c = max(2, round(L / 180))
    for i in range(c + 1):
        for s in (-1, 1):
            w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(-L / 2 + L * i / c + q * 5, s * v, w.ground(X, Y)[0] + h) for q in (-1, 1) for v, h in ((80, 0), (68, 0), (30, 130), (42, 130))])])

# ------------------------------------------------------------ gear
barrel = lambda: A.fit("wooden_barrels_01", -12, 40, 40, 54, at=(-20, -20, 0), size=128, pick=0, sat=.6, light=.9)  # noqa: E731
PUT = {}


def box_(x, y, z=None, n=3, yaw=0):
    at(f"fishbox{n}", lambda: N.fishbox(n, n), x, y, z, yaw, (31, 20, 21 * n))


for x, y, n, a in ((2350, 900, 3, 10), (2300, 960, 2, 100), (2240, 640, 3, 40), (1500, 1180, 3, 20), (3330, 860, 3, 70), (3420, 920, 2, 10), (4060, 1180, 3, 50), (4440, 1560, 3, 120), (3480, 3700, 3, 20), (2920, 3300, 3, 80), (2990, 3330, 2, 20), (3640, 3420, 3, 100), (2240, 3230, 3, 0), (1930, 3420, 3, 90), (1720, 3760, 3, 30),
                   (4180, 2500, 3, 90), (4200, 2570, 2, 20), (4770, 2470, 3, 80), (4380, 2830, 3, 20), (2260, 2480, 3, 30), (2960, 2160, 3, 70), (900, 3150, 3, 40), (1400, 3180, 3, 0), (700, 4120, 3, 60), (4080, 4420, 3, 20), (4700, 3780, 3, 10), (2900, 4010, 3, 0), (2300, 4110, 3, 5), (880, 1820, 3, 80), (868, 2560, 3, 95), (4980, 1500, 2, 70)):
    if w.heights(*w.P(x, y)):
        box_(x, y, None, n, a)
for u, v, n, z in ((-372, 150, 3, 0), (-320, 160, 2, 0), (4, 170, 3, 0), (-110, -120, 3, 0), (20, -160, 3, 0), (330, -150, 3, 0), (98, -130, 2, 144), (330, -140, 3, 144), (92, 40, 3, 144)):
    HALL.put(D_, f"fishbox{n}", lambda: N.fishbox(n, n), u, v, z, rnd.choice((0, 4, 90, 85)), (31, 20, 21 * n))
for u, v, yaw in ((-90, -56, 0), (-66, 74, 90), (315, -16, 0)):
    HALL.put(D_, "bench", N.bench, u, v, 0, yaw, (85, 21, 44))
HALL.put(D_, "scales", N.scales, -376, -160, 0, 200, (18, 21, 50)), HALL.put(D_, "barrel", barrel, 120, -160, 0, 20, (17, 17, 54)), HALL.put(D_, "barrel", barrel, 84, -166, 0, 70, (17, 17, 54)), HALL.put(D_, "barrel", barrel, 378, 160, 0, 40, (17, 17, 54))
for k, (u, v, z, a) in enumerate(((-270, -60, 236, 90), (-270, 90, 236, 90), (-140, 100, 236, 90), (-140, -90, 236, 90), (-10, 60, 236, 90), (160, -60, 330, 0), (290, -60, 330, 0), (160, 40, 330, 0), (290, 40, 330, 0), (160, 0, 372, 0), (290, 0, 372, 0))):
    HALL.put(D_, f"codline{k % 2}", lambda: N.codline(124, k % 2), u, v, z, a)
for u in (100, 225, 350):                                                                         # collar beams from slope to slope: the poles hang under them
    HALL.beam(D_, u - 4, -125, 329, u + 4, 125, 339), HALL.beam(D_, u - 4, -85, 371, u + 4, 85, 381)
HALL.put(D_, "hoistbeam", N.hoist, 410, 0, 268, -90)
wall_ = lambda h, side, u, z, name, mesh: h.put(D_, name, mesh, *{"s": (u, -h.b / 2 - 1), "n": (u, h.b / 2 + 1), "w": (-h.a / 2 - 1, u), "e": (h.a / 2 + 1, u)}[side], z, {"s": 180, "n": 0, "w": 90, "e": -90}[side])  # noqa: E731
buoys = lambda k: (lambda: N.buoys(6, k))  # noqa: E731
for k_ in (0, 1):
    w.middle[f"buoys{k_}"] = w.simple[f"buoys{k_}"] = N.buoys(6, k_, far=True)
for h, s, u, z in ((HALL, "s", 60, 150), (HALL, "w", 120, 150), (CAB["water"], "w", 60, 118), (CAB["green"], "n", 0, 116), (CAB["quayside"], "s", 120, 112), (SHED, "s", -140, 140), (SEAH, "e", 100, 150), (SEAH, "w", 0, 150)):
    wall_(h, s, u, z, f"buoys{int(u) % 2}", buoys(int(u) % 2))
for x, y, a in ((1000, 2650, 90), (760, 3560, 80), (4180, 1560, 170), (3130, 2520, 70) if False else (2900, 2560, 20), (2060, 3260, 0) if False else (3650, 3250, 40)):
    at("netting", R.netting, x, y, None, a)
for x, y, a in ((1960, 1260, 0), (2960, 2320, 40), (3400, 3180, 80), (4300, 2380, 10), (4760, 2330, 60), (900, 1950, 30)):
    if w.heights(*w.P(x, y)):
        at("coil", R.coil, x, y, None, a)
for x, y, a in ((2480, 640, 100), (3400, 3690, 20)):
    at("sledge", N.sledge, x, y, None, a, (12, 30, 24))
for x, y, z, a in ((2020, 1190, 8, 180), (3330, 1200, 8, 90), (2300, 2520, 24, 0), (3060, 3270, 24, 0), (4120, 2060, 24, 90), (3900, 4400, 152, 0), (3300, 4170, 152, 180), (940, 3000, 24, 0)):
    at("harbourlamp", N.harbourlamp, x, y, z, a, (6, 6, 210))
    X, Y = w.P(x, y)
    q = w.turned2(X, Y, a, [(0, 34)])[0]
    w.light(round(q[0]), round(q[1]), z + 186, 170, (255, 202, 132))

# ------------------------------------------------------------ inside the houses
w.indoor = True
stove = lambda: A.fit("sk_ironstove2", 420, 30, 88, 88, at=(-15, -20, 0), size=128)  # noqa: E731
table, stool = R.table, R.stool
DOLL = {"bunk": (N.bunk, (75, 31, 112)), "table": (table, (48, 24, 36)), "stool": (stool, (11, 11, 26)), "iron stove": (stove, (14, 18, 50)), "wallunit": (lambda: V.wallunit(("drawers", "glass", "doors")), (69, 12, 92)), "couch": (lambda: V.couch((84, 96, 104)), (75, 20, 30)), "rack_": (lambda: N.shelf(seed=2), (66, 15, 86)), "barrel": (barrel, (17, 17, 54))}


def furn(h, *items):
    for n, u, v, yaw, *z in items:
        mesh, bx = DOLL[n]
        h.put(D_, n, mesh, u, v, z[0] if z else 0, yaw, None if n in ("bunk", "wallunit", "couch", "iron stove") else bx)
        if n in ("bunk", "wallunit", "couch", "iron stove"):
            q = w.shapes[n].bounds()
            (x0, y0, z0), (x1, y1, z1) = q[0], q[1]
            X, Y, Z = h.T(u, v, h.z + (z[0] if z else 0))
            zt = min(z1, 50 if n == "iron stove" else 112)
            y1 = min(y1, 20) if n == "iron stove" else y1
            w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, h.yaw + yaw, [(i, j, Z + kk) for i in (x0, x1) for j in (y0, y1) for kk in (0, zt)])])


furn(CAB["quay"], ("bunk", -152, 40, 270), ("table", -60, 70, 0), ("stool", -60, 30, 0), ("iron stove", 130, 70, 180), ("couch", 100, -104, 0), ("stool", 0, -50, 20))
furn(CAB["water"], ("bunk", 157, -8, 90), ("table", 70, -70, 0), ("stool", 20, -80, 0), ("iron stove", -130, 80, 180), ("wallunit", -90, -112, 0) if False else ("barrel", -140, -80, 0), ("table", -140, 0, 90))
furn(CAB["green"], ("bunk", 152, 20, 90), ("iron stove", -130, -86, 0), ("table", 20, 86, 0), ("stool", 20, 50, 0), ("barrel", -60, 90, 0))
furn(CAB["quayside"], ("bunk", 40, 102, 180), ("table", -100, 60, 0), ("stool", -100, 20, 0), ("iron stove", 130, -70, 0), ("barrel", -130, -84, 0))
furn(CAB["shop"], ("rack_", -100, 30, 0), ("rack_", -100, 100, 0), ("table", -2, -98, 0), ("wallunit", 120, 117, 180), ("barrel", 90, -100, 0), ("iron stove", 0, 90, 180))
furn(SEAH, ("couch", -201, -22, 270), ("iron stove", -56, -110, 0), ("table", 40, 80, 90), ("table", 118, -103, 0), ("stool", 178, -112, 0), ("stool", 44, -108, 0), ("barrel", 184, 0, 0),
     ("bunk", -112, -127, 0, 128), ("bunk", 196, -60, 90, 128), ("bunk", 110, 127, 180, 128), ("stool", 150, 30, 0, 128), ("barrel", 50, 100, 0, 128))
at("workbench", lambda: N.shelf(seed=3), *SHED.plan(106, 100), 32, SHED.yaw, (66, 15, 86)), SHED.put(D_, "barrel", barrel, -150, 90, 0, 0, (17, 17, 54)), SHED.put(D_, "rowboat", N.rowboat, 60, 0, 0, 80, None, ((-24, -84, 0, 24, 84, 24),)), SHED.put(D_, "netting", R.netting, -60, 100, 0, 0)
w.indoor = False

# ------------------------------------------------------------ rock and drifts: blocks between the lines of sight, snow against the walls
SR = lambda n: "drift" if n[2] > .55 else "cliff"  # noqa: E731


def boulder(x, y, r, h, to=None, z=None, k=6, crown=.58):
    """Rounded rock: foot, a belly that is widest at a third of its height, and a small crown that slopes."""
    z = w.ground(*w.P(x, y))[0] if z is None else z
    for go in range(8):
        P, a0, tilt = [], rnd.uniform(0, 6), rnd.uniform(0, 6)
        for i in range(k):
            a = a0 + i * math.tau / k + rnd.uniform(-.2, .2)
            P += [(x + r * math.cos(a), y + r * math.sin(a), z - 8), (x + r * 1.04 * math.cos(a + .3), y + r * 1.04 * math.sin(a + .3), z + h * rnd.uniform(.26, .5))]
        for i in range(3):
            a = a0 + .5 + i * math.tau / 3 + rnd.uniform(-.25, .25)
            P += [(x + r * crown * math.cos(a), y + r * crown * math.sin(a), z + h * (.86 + .14 * math.cos(a - tilt)))]
        q = len(m.detail if to is None else to)
        lump(w, [(*w.P(*p[:2]), p[2]) for p in P], SR, rnd, to, flat=True, near=.998 if h > 200 else .985)
        if len(m.detail if to is None else to) > q:
            return


sys.path.insert(0, str(Path(__file__).parent))
import walks as K_  # noqa: E402
for _, (x, y, z), steps, _ in K_.TESTS:                                                            # the paths of the tests stay free of loose rock
    for s_ in steps:
        if s_[0] == "go" and z < 160:
            for d in np.arange(0, s_[2] * 215, 40):
                w.ban(*w.P(x + d * math.cos(math.radians(s_[1])), y + d * math.sin(math.radians(s_[1]))), 34)
            x, y = x + s_[2] * 215 * math.cos(math.radians(s_[1])), y + s_[2] * 215 * math.sin(math.radians(s_[1]))


for i, g in enumerate(RIDGES[:-1]):                                                                 # no ridge ends in a flat top
    c, o = g.representative_point(), list(g.simplify(12).exterior.coords)[:-1]
    if not g.exterior.is_ccw:
        o = o[::-1]
    X, Y = w.P(c.x, c.y)
    w.model(f"crest{i}", lambda: N.crest([(x - c.x, y - c.y) for x, y in o], i + 1, 200, (230, 210, 130, 130, 170)[i]), X, Y, 360, 0, (0, 0, 460))


def rock(X, Y, r, h, z=None):
    """The same as a model, for everything that need not hide what is behind it: much cheaper, and it looks better. World position."""
    k = rnd.randrange(3)
    r, h, z = 10 * round(r / 10), 20 * max(2, round(h / 20)), w.ground(X, Y)[0] if z is None else z
    n, yaw = f"rock{r}_{h}_{k}", rnd.randrange(360)
    if n not in w.middle:
        w.middle[n] = w.simple[n] = N.rock(r, h, k + 1, True)
    w.model(n, lambda: N.rock(r, h, k + 1), round(X), round(Y), z, yaw, (0, 0, h + 30))
    c = [math.tau * q / 6 for q in range(6)]
    w.ghosthull([tuple(map(round, p)) for p in [*((X + r * .9 * math.cos(a), Y + r * .9 * math.sin(a), z - 8) for a in c), *((X + r * .86 * math.cos(a), Y + r * .86 * math.sin(a), z + h * .5) for a in c), *((X + r * .4 * math.cos(a), Y + r * .4 * math.sin(a), z + h * .94) for a in c[::2])]])
    w.ban(X, Y, r)


def crag(x, y, r, h):
    """Tall rock in the water: a model round an unseen core that stops people, bullets and the engine's view."""
    X, Y = w.P(x, y)
    k = rnd.randrange(1, 4)
    n, yaw = f"crag{r}_{h}_{k}", rnd.randrange(360)
    w.middle[n] = w.simple[n] = N.crag(r, h, k, True)
    w.model(n, lambda: N.crag(r, h, k), X, Y, SEA, yaw, (0, 0, h + 40))
    c = [(math.cos(math.tau * (q + .5) / 6), math.sin(math.tau * (q + .5) / 6)) for q in range(6)]
    m.hull([(round(X + a * r * f), round(Y + b_ * r * f), round(SEA + h * t)) for a, b_ in c for f, t in ((1.0, -.01), (.52, .88))], "NULL", m.detail)
    w.ban(X, Y, r + 40)


for x, y, r, h in ((2330, 2170, 70, 120), (2920, 2450, 100, 160), (2880, 2080, 70, 90), (4100, 2320, 60, 80), (1500, 4150, 70, 110), (620, 3620, 70, 100), (900, 2960, 70, 80), (3480, 760, 60, 80), (4560, 1090, 70, 100), (3900, 4660, 90, 140), (4900, 2700, 70, 100)):
    if w.heights(*w.P(x, y)):
        rock(*w.P(x, y), r, h)
for y in np.linspace(1390, 2700, 15):                                                              # the breakwater: big stones on both flanks
    P_ = [(1160, 1330), (980, 1700), (900, 2250), (980, 2760)]
    i = 0 if y < 1700 else 1 if y < 2250 else 2
    f = (y - P_[i][1]) / (P_[i + 1][1] - P_[i][1])
    x = P_[i][0] + (P_[i + 1][0] - P_[i][0]) * f
    for s in (-1, 1):
        if abs(y - 2240) > 90 or s < 0:
            rock(*w.P(x + s * 146 + rnd.uniform(-10, 10), y + rnd.uniform(-20, 20)), rnd.uniform(52, 70), rnd.uniform(245, 275) if s < 0 else rnd.uniform(215, 240), SEA)
for a, b_, lo, hi, tex, q_, home, n in sorted(w.fronts(120), key=lambda f: (f[0][0], f[0][1], f[2])):      # the feet of the cliffs: broken rock
    if tex != "cliff" or not q_.open or hi - lo < 200 or lo < 0:
        continue
    L = math.dist(a, b_)
    for t in np.arange(rnd.uniform(50, 160), L - 40, 230):
        c = a + (b_ - a) * t / L + n * rnd.uniform(0, 16)
        r = rnd.uniform(46, 84)
        v = [w.heights(*(c + n * d + np.array((-n[1], n[0])) * e))[:1] for d in (30, r + 60) for e in (-60, 0, 60)]
        if v[0] and all(h[0][0] == lo for h in v if h) and all(v) and w.free(*(c + n * 40), 10) and w.free(*(c + n * (r + 30)), 0) and w.free(*c, r):
            rock(*c, r, rnd.uniform(70, 200), lo)

# ------------------------------------------------------------ the snow that hangs over the mouth of the tunnel
X, Y = w.P(4955, 2349)
CQ = lambda pts: [tuple(map(round, p)) for p in w.turned(X, Y, 109.5, pts)]  # noqa: E731  x along the cliff, y away from it
b = []
lip_ = ((-118, .5, 6, -14), (-52, .88, -6, 0), (36, .92, -4, 0), (118, .55, 4, -10))      # along the cliff: how far it reaches out, its underside, its top
bow = lambda f, lo, hi: [(-90, 206 + lo), (14 * f, 206 + lo), (66 * f, 236), (62 * f, 264 + hi * .5), (0, 318 + hi), (-90, 350 + hi)]  # noqa: E731
lump(w, CQ([(x_, *p) for x_, *f_ in lip_ for p in bow(*f_)]), lambda n: "NULL" if n[0] * math.sin(math.radians(109.5)) - n[1] * math.cos(math.radians(109.5)) > .97 else "drift", rnd, b, near=.998)     # one block: pieces that touch cut each other to ribbons
up_ = ((-250, .3, 300, 350), (-185, .8, 268, 392), (-118, 1, 262, 430), (-20, 1.15, 322, 452), (60, 1.05, 322, 440), (118, 1, 268, 424), (190, .75, 276, 380), (240, .3, 306, 344))                       # the slope it hangs from stays
w.model("snowslope", lambda: N.slope(up_), X, Y, 0, 109.5, (0, 90, 330))
m.ent("func_door", b, targetname="cornice", angles="90 0 0", speed=600, wait=-1, lip=150 - 184, dmg=150, spawnflags=0, movesnd=0, stopsnd=0)
b = []
m.hull(CQ([(i, j, z) for i in (-110, 110) for j, z in ((-60, 212), (74, 212), (-60, 340), (40, 300))]), "NULL", b), m.ent("func_button", b, target="cornice", wait=-1, speed=5, health=1, spawnflags=1)
w.meta["cornice"] = (X, Y)

# ------------------------------------------------------------ names and ways
HA, SL, SJ, FE = ("", "FISKEBRUK", "A"), ("", "SLIPP", "B"), ("", "SJØHUS", ""), ("", "FERGE", "")
for x, y, deg, rows in ((2130, 1010, 45, ((HA, 60), (SL, 5))), (2690, 1130, 60, ((SJ, 70), (SL, 0))), (2330, 2120, 60, ((HA, 100), (SL, 0))), (2560, 2500, 80, ((HA, 120),)), (3480, 640, 20, ((SL, 85),)), (4180, 4300, 200, ((HA, 190), (SL, 270))), (4260, 2900, 270, ((SL, 280),)), (3150, 3260, 100, ((HA, 160),)),
                     (1290, 3000, 80, ((HA, 40),))):
    N.signpost(D_, x, y, deg, [(*a, to) for a, to in rows])
w.meta["lead"] = {"FISKEBRUK": "A", "SLIPP": "B", "FERGE": "T", "SJØHUS": "island"}

w.m.hull([(x, y, z) for x, y in ((956, -2084), (1028, -2084), (978, -2058), (1006, -2060)) for z in (-20, 470)], "cliff", w.m.detail)      # a rib of rock over a slit that the compiler leaves between two walls
# ------------------------------------------------------------ light in the rock, sky, sounds
for x, y, z, rod in ((5100, 2500, 24, 34), (5255, 2950, 60, 84), (5220, 3400, 120, 66), (4600, 910, 8, 30), (4900, 1200, 16, 38), (4980, 1600, 24, 30)):      # rod: up to the rock
    w.light(*w.P(x, y), z + 112, 190, (255, 200, 130)), at(f"cabinlamp{rod}", lambda: N.cabinlamp(rod), x, y, z + 116 + rod)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "winter_lake_01", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=1.12, haze=(206, 206, 208))
N.shore(w.out / "gfx" / "env", w.sky, (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)))
import sitemarks as K  # noqa: E402
D_.site("A", K.floats, at=(-445, 1021, 180), z=134)
D_.site("B", K.lifebuoy, at=(1700, -130, 180), z=22)        # what marks the two sites
w.marks = {}
w.sounds = {"fire": ("1-17808-A-12", True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True)}
w.sounds["fire"] = (bed(("1-17808-A-12", "1-17808-B-12"), 19, 6, 900, (.2, 1.2)), True)
for i, (wav, h, u, v, z) in enumerate((("fire", CAB["quay"], 130, 70, 20), ("fire", CAB["water"], -130, 80, 20), ("fire", SEAH, -56, -104, 20), ("fire", CAB["shop"], 0, 90, 20))):
    w.sound(f"bed{i}", wav, h.T(u, v - 34 if v > 0 else v, h.z + 96), 1 if False else MEDIUM, 2)
for i, (x, y, z) in enumerate(((5250, 3000, 80), (4950, 1300, 60), (1700, 3580, -120))):
    w.sound(f"drip{i}", "drip", (*w.P(x, y), z), MEDIUM, 3)
w.meta["water"] = 0
w.meta["tight"] = 12
