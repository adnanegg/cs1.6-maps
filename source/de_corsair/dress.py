import pirate as R  # noqa: E402
from ships import ladder, lump, pier  # noqa: E402
import shapes as SH  # noqa: E402
import shapely as _sh  # noqa: E402
from medina import bed  # noqa: E402
D_ = Dress(w, dict(chest=300, hammock=80, table=70, stool=40, keg=40, sign=60, coil=40), gone=("table", "stool", "keg", "coil", "chest"))
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 220, 200, 520, 440
w.lod_far = 800
w.chop(300)
w.piers_drawn = True
D_.frail = {"keg": (1, 40), "stool": (1, 15)}
w.loose = []                                                                          # small crates break
rnd = random.Random(12)
at, wall = D_.at, D_.wall
from PIL import ImageEnhance  # noqa: E402
w.add("crate", ImageEnhance.Brightness(ImageEnhance.Color(__import__("medina").pic("crate")).enhance(.5)).enhance(.86), 1)


def lamp(x, y, z, v=150, rgb=(255, 206, 140)):
    w.light(*w.P(x, y), z, v, rgb)


def crate(x, y, z, s=64):
    X, Y = w.P(x, y)
    w.crate(X - s // 2, Y - s // 2, s, s, z, "crate")


w.middle["lookbridge"] = w.simple["lookbridge"] = SH.bridgeside(302, 40, 4, 7, 26)
w.middle["hammock"], w.simple["hammock"] = R.hammock(far=True), None
w.middle["cannon"], w.simple["cannon"] = R.cannon(5), R.cannon(3)


def far(name, mesh):
    w.middle[name] = w.simple[name] = mesh()


# ------------------------------------------------------------ the sea
S1 = 1152
for i in range(5):
    for j in range(5):
        x0, y0 = -2880 + i * S1, -2880 + j * S1
        if any(a.z0 < 0 and a.poly.intersects(_sh.box(x0, y0, x0 + S1, y0 + S1)) for a in w.areas2):
            b = []
            m.box(x0, y0, SEA, x0 + S1, y0 + S1, 0, {"top": "!sea", "*": "NULL"}, b)
            w.water(b, amount=214, wave=0)
            m.box(x0, y0, -8, x0 + S1, y0 + S1, 0, {"top": "HINT", "*": "SKIP"}, m.world)                                  # leaves end at the surface
w.dive = 0

# ------------------------------------------------------------ cliffs lean: a skirt of rock against long pieces of wall
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(110), key=lambda f: (f[0][0], f[0][1], f[2])):
    if tex != "cliff" or not q_.open or hi - lo < 380 or lo != q_.z0 or lo > 100 or rnd.random() < .5:
        continue
    p, q = a, b
    o = rnd.uniform(50, 80) if lo < 0 else rnd.uniform(14, 22)
    h = rnd.uniform(.5, .85) * (hi - max(lo, 0)) + max(lo, 0)
    c = p + (q - p) * rnd.uniform(.35, .65)
    if any(any(z[0] != lo for z in w.heights(*(v + n * 90))) or not w.heights(*(v + n * 90)) for v in (p + (c - p) * .1, q + (c - q) * .1, c)):
        continue
    u, v = p + (c - p) * .35 + n * o * rnd.uniform(.7, 1), q + (c - q) * .35 + n * o * rnd.uniform(.7, 1)
    lump(w, [(x, y, z) for (x, y), z in ((p - n * 6, lo), (q - n * 6, lo), (u, lo), (v, lo), (u, max(lo, 0) + rnd.uniform(20, 90)), (v, max(lo, 0) + rnd.uniform(20, 90)), (p - n * 6, h * .55), (q - n * 6, h * .7), (c - n * 6, h))], {"*": "cliff", "bottom": "NULL"}, rnd)

# ------------------------------------------------------------ A: the galleon
G = Hull(w, 1400, 3240, 90, 1440, 232, -176, 152, castle=(-420, 330), step=144)
PORT = [(s, u - 17, u + 17, 74, 108) for s in (-1, 1) for u in (-330, -210, 150, 270, 390) if (s, u) != (-1, 150)]
with w.drawn("galleon", inside=("holdwood",), floors=7000):
    G.sides(holes=[*PORT, (1, -40, 40, 16, 118), (-1, 150, 230, 16, 118), ("stern", -46, 46, 196, 256), (-1, 250, 330, 160, 340)], cut=lambda u, z, side: side < 0 and 430 < u < 610 and z < -10, shares=(0, .2, .55, 1))
    G.keelson()
    G.floor(16, "holdwood", u1=440)
    G.floor(152, holes=[(-60, -52, 70, 52), (300, -30, 420, 30), (-560, -100, -500, -50)], beams=240)
    G.steps(290, 420, 16, 152, -26, 26)
    G.floor(290, u1=-420)             # no beams: the compiler lost a strip of the ceiling between them
    G.wall(-420, 152, 282, holes=[(-30, 30, 152, 252), (80, 130, 196, 244), (-130, -80, 196, 244)], tex="holdwood")
    G.hull([(u, v, z) for v in (-70, 70) for u, z in ((440, 16), (560, -78), (440, 6), (560, -88))], "holdwood")            # broken floor that slopes into the water
    G.steps(-300, -424, 152, 290, 130, 176)                                                                               # up to the quarterdeck
    for u, r, top in ((-250, 17, 800), (200, 19, 880)):
        G.mast(u, 16, top, r)
    gx, gy = G.place(-530, -75)
    ladder(w, gx, gy - 25, 16, 152, 90)

TOP = 336                                                                                                                # lookout platforms on both masts
for u in (-250, 200):
    G.box(u - 74, -74, TOP - 8, u + 74, 74, TOP, "deckwood")
    x, y = G.place(u, 92)
    ladder(w, x + 10, y, 152, TOP, 180)
    for s in (-1, 1):
        a_, b_ = sorted((s * 74, s * 70))
        G.box(u - 74, a_, TOP, u + 74, b_, TOP + 30, "wale") if s < 0 < u else None
    for z, L, kind in ((TOP + 90, 470, "torn"), (TOP + 300, 360, "furled")):
        w.middle[f"yard_{kind}{u}"] = w.simple[f"yard_{kind}{u}"] = R.yard(L, kind, 200, u, lite=True)
        at(f"yard_{kind}{u}", (lambda L=L, kind=kind, u=u: R.yard(L, kind, 200, u)), *G.place(u + 22, 0), z, 0)
    for s in (-1, 1):
        x, y = G.place(u, s * 214)
        at("shroud", lambda: R.shroud(TOP - 196, 130, 150), x, y, 194, 90 * s - 0 if False else (270 if s > 0 else 90))

# ------------------------------------------------------------ the brig that broke in two
H = Hull(w, 3280, 3480, 25, 1000, 150, -170, 96, sheer=(50, 70), bulwark=36, step=84)
with w.drawn("brig", inside=("holdwood",), floors=7000):
    H.sides(shares=(0, .3, .62, 1), holes=[(1, -216, -144, 96, 200), (1, 262, 340, 96, 220), (-1, -350, -290, 96, 220)], cut=lambda u, z, side: -64 < u < 64 and (z > -70 or side < 0))
    H.keelson()
    HOL = [(-238, -27, -176, 27), (152, -27, 216, 27)]
    H.floor(96, u1=-66, holes=HOL, beams=200, plate=True), H.floor(96, u0=66, holes=HOL, beams=200, plate=True), H.floor(-24, "holdwood", u1=-60), H.floor(-24, "holdwood", u0=60)
    H.box(-90, -58, 96, 100, -6, 103, "planks")                                                                             # planks over the gap
    H.mast(-250, -24, 640, 14), H.mast(230, -24, 420, 14)

for u, d in ((-234, 25), (213, 205)):
    ladder(w, *H.place(u, 0), -24, 98, d)
w.middle["yard_brig"] = w.simple["yard_brig"] = R.yard(330, "torn", 170, 3, lite=True)
at("yard_brig", lambda: R.yard(330, "torn", 170, 3), *H.place(-230, 0), 420, 115)

# ------------------------------------------------------------ a sloop on her keel in the east water
K_ = Hull(w, 4330, 2080, 70, 620, 104, -150, 40, sheer=(30, 60), bulwark=26, step=104)
with w.drawn("sloop", inside=("holdwood",), floors=7000):
    K_.sides(shares=(0, .3, .65, 1)), K_.keelson(), K_.floor(40, plate=True), K_.mast(60, 30, 430, 12)

w.middle["yard_sloop"] = w.simple["yard_sloop"] = R.yard(260, "furled", 0, 5, lite=True)
at("yard_sloop", lambda: R.yard(260, "furled", 0, 5), *K_.place(74, 0), 300, 160)

# the slope of the town beach goes on to the sea bed instead of ending as a plate in the water
m.hull([(*w.P(x, y), z) for x in (2394, 2806) for y, z in ((1016, 2), (1016, -178), (1297, -112), (1297, -178))], {"*": "sand", "top": "NULL", "bottom": "NULL"}, m.detail)

# ------------------------------------------------------------ boardwalks
pier(w, (780, 2700, 24), (850, 2780, 24), (850, 3240, 24), (1172, 3240, 24)), pier(w, (850, 3240, 24), (850, 3780, 24), (1040, 4010, 24))
pier(w, (1960, 4010, 160), (1900, 3900, 160), (1612, 3530, 160), wide=76, posts=False)                                  # gangway from the cliff path to the deck
pier(w, (1790, 1800, 40), (1435, 2080, 24), (1790, 2470, 24), (1790, 3440, 24), (2180, 3490, 24)), pier(w, (1790, 2940, 24), (1690, 2940, 24)), pier(w, (1790, 3430, 24), (1625, 3430, 24))
x, y = G.place(-330, -236)
ladder(w, x + 4, 2940, 24, 204, 0), G.box(-330, -236, 152, -250, -210, 156, "deckwood")               # clear of the slide from the lookout, which would catch who climbs up here
pier(w, (3010, 3160, 24), (3480, 3060, 24), (3845, 3190, 24)), pier(w, (3950, 1810, 24), K_.place(-60, 110) + (40,), posts=False), pier(w, K_.place(40, -110) + (40,), (4690, 1960, 24), posts=False), pier(w, (2770, 3570, 24), (2850, 3575, 24)), pier(w, (2850, 3575, 24), (3046, 3560, 100), posts=False)
pier(w, H.place(300, 140) + (100,), (3610, 3950, 24), wide=76, posts=False)
pier(w, (3850, 3900, 24), (3870, 3520, 24), (3845, 3190, 24), (4290, 2590, 24), (4520, 2650, 24))
pier(w, (4690, 2500, 24), (4690, 1960, 24), (4900, 1960, 24)), pier(w, (4690, 1960, 24), (4600, 1460, 24), (4480, 1400, 24)), pier(w, (3950, 1810, 24), (4115, 1740, 24), (4230, 1430, 24))
pier(w, (2420, 1000, 10), (2420, 1130, 40), wide=100, posts=False), pier(w, (2420, 1130, 40), (2420, 1700, 40)), pier(w, (2230, 1350, 40), (2420, 1350, 40)), pier(w, (2420, 1560, 40), (2550, 1560, 40))
pier(w, (2950, 1000, 10), (2950, 1130, 40), wide=100, posts=False), pier(w, (2950, 1130, 40), (2950, 1960, 40)), pier(w, (2950, 1350, 40), (2992, 1350, 40)), pier(w, (2850, 1560, 40), (2950, 1560, 40))
pier(w, (2950, 1960, 40), (2920, 2160, 24), (3290, 2565, 24), (2950, 2960, 24), (3010, 3160, 24)), pier(w, (2440, 1850, 40), (2950, 1850, 40))
pier(w, (2250, 1700, 40), (2420, 1700, 40)), pier(w, (2050, 1490, 40), (2050, 1560, 40), (1880, 1700, 40), (1790, 1800, 40)), pier(w, (3150, 1510, 40), (3150, 1610, 40), (3440, 1560, 24))
x, y = H.place(-320, -146)
ladder(w, x - 4, y + 2, 24, 134, 295)

# ------------------------------------------------------------ the town on stilts
kit.tex["trunk"] = "trunk"
for x, y, a, b, doors, wt, rails in ((2050, 1350, 300, 220, {"east": "door", "north": "door", "south": "window", "west": "window"}, "greywall", ()), (3150, 1350, 260, 260, {"west": "door", "north": "door", "east": "window", "south": "window"}, "holdwood", ()),
                                     (2250, 1850, 320, 240, {"south": "door", "east": "door", "west": "window", "north": "window"}, "holdwood", ()), (2700, 1560, 240, 240, {"west": "door", "east": "door", "north": "window", "south": "window"}, "greywall", ())):
    kit.hut(*w.P(x, y), 40, a, b, doors, wt, "reed", "shutter", rails, h=124, rise=80, top=440)

# ------------------------------------------------------------ ways out of the water
for x, y, z1, d in ((852 + 48, 3100, 24, 0), (1790 + 48, 2860, 24, 0), (5142, 2180, 24, 0), (1790 + 48, 3200, 24, 0), (3139, 2331, 24, 318), (3813, 3700, 24, 180), (4690 - 48, 2250, 24, 180), (2420 + 52, 1250, 40, 0), (2950 + 48, 1750, 40, 0), (3480, 1614, 24, 113), (2500, 3486, 24, 279)):
    ladder(w, x, y, -120, z1, d)

# ------------------------------------------------------------ rope slide from the after mast to the town
sx, sy = G.place(-250, -80)
ex, ey, ez = 1790, 2700, 24
(X0, Y0), (X1, Y1) = w.P(sx, sy), w.P(ex, ey)
Z0, Z1 = TOP + 84, ez + 92
L = math.dist((X0, Y0), (X1, Y1))
yaw_, dip = math.degrees(math.atan2(Y1 - Y0, X1 - X0)), Z0 - Z1
at("slide", lambda: R.rope(L + 40, dip * (L + 40) / L, 0, 2, 3), sx, sy, Z0, yaw_)
_m = G.place(-250, 0)                                                                                                    # an arm on the mast holds it, a post at the other end
at("arm", lambda: R.spar(math.dist(_m, (sx, sy)) + 8, 5), *_m, Z0 + 3, math.degrees(math.atan2(*(np.array(w.P(sx, sy)) - w.P(*_m))[::-1])))
_e = w.P(sx, sy) + np.array((X1 - X0, Y1 - Y0)) * (L + 34) / L - w.P(0, 0)
_g = w.ground(*w.P(*_e))[0]
at("post", lambda: R.pole(Z0 - dip * (L + 34) / L + 8 - _g, 6), *_e, _g, 0, (6, 6, round(Z0 - dip - _g)))
nx, ny = -(Y1 - Y0) / L, (X1 - X0) / L
ux, uy = (X1 - X0) / L, (Y1 - Y0) / L
END = L * (Z0 - 205) / dip                                                                                               # let go here, high enough above the people on the pier
P_ = [(round(X0 + ux * t + nx * k), round(Y0 + uy * t + ny * k), round(Z0 - dip * t / L - h)) for t in (0, END) for k in (-10, 10) for h in (2, 40)]
b = []
m.hull(P_, "AAATRIGGER", b), m.ent("func_ladder", b)
b = []
m.hull([(round(X0 + ux * t + nx * k), round(Y0 + uy * t + ny * k), round(Z0 - dip * t / L - h)) for t in (0, END) for k in (-24, 24) for h in (-20, 90)], "AAATRIGGER", b)
m.ent("trigger_push", b, angles=f"{math.degrees(math.atan2(dip, L)):.1f} {yaw_:.1f} 0", speed=340)
for y in (2570, 2700):                                                                                                   # nets on the far side of the pier catch who comes down
    at("netting", R.netting, 1838, y, 24, 90)
D_.solid(1832, 2495, 24, 1840, 2775, 130)

# ------------------------------------------------------------ rope bridge between the two lookouts
b0, b1 = -176, 126
top_ = lambda u: TOP - 26 * (1 - (2 * (u - (b0 + b1) / 2) / (b1 - b0)) ** 2)  # noqa: E731
for i in range(6):
    u0, u1 = b0 + (b1 - b0) * i / 6, b0 + (b1 - b0) * (i + 1) / 6
    G.slab([(u0, -28, top_(u0)), (u1, -28, top_(u1)), (u1, 28, top_(u1)), (u0, 28, top_(u0))], (0, 0, -6), "planks")
for v in (-28, 28):
    at("lookbridge", lambda: SH.bridgeside(302, 40, 5, 7, 26), *G.place((b0 + b1) / 2, v), TOP, 90)

# ------------------------------------------------------------ a hull turned over: somebody lives in it
B_ = Hull(w, 3230, 1880, 90, 380, 126, -124, 0, sheer=(0, 0), bulwark=24, flip=40, step=76)
with w.drawn("wreck", inside=("holdwood",), floors=7000):
    B_.sides(holes=[("stern", -30, 30, -76, 24), (1, -30, 24, -62, -20), (-1, -30, 24, -62, -20)])

kit.board(*w.P(3080, 1660), 32, *w.P(3380, 2060), 40, "planks")
pier(w, (3150, 1590, 40), (3230, 1690, 40), posts=False)

# ------------------------------------------------------------ the loaded gun and the boarded store
gx, gy = 4430, 1370
at("cannon", R.cannon, gx, gy, 24, 27, (44, 26, 50))
b = []
m.hull([tuple(map(round, p)) for p in w.turned(*w.P(gx, gy), 27, [(i, j, z) for i in (-52, -30) for j in (-20, 20) for z in (24, 76)])], "NULL", b)
m.ent("func_button", b, target="gunfire", wait=-1, speed=5, spawnflags=1)
m.ent("multi_manager", targetname="gunfire", origin=m.nowhere, muzzle=0, store=.06, storeblast=.05)
P0, P1 = w.P(gx + 78, gy + 40), w.P(4650, 1436)
m.ent("env_explosion", targetname="muzzle", origin=(*P0, 66), iMagnitude=20), m.ent("env_explosion", targetname="storeblast", origin=(*P1, 74), iMagnitude=70)
sx_, sy_ = 4660, 1441
b, ux_, uy_ = [], math.cos(math.radians(117)), math.sin(math.radians(117))
for i in range(6):                                                                                                      # crooked boards
    z, k = 26 + i * 22, rnd.randint(-3, 3)
    X, Y = w.P(sx_, sy_)
    q = [(X - ux_ * 66, Y - uy_ * 66, z + k), (X + ux_ * 66, Y + uy_ * 66, z - k), (X + ux_ * 66, Y + uy_ * 66, z + 19 - k), (X - ux_ * 66, Y - uy_ * 66, z + 19 + k)]
    m.hull([(round(x + uy_ * d), round(y - ux_ * d), zz) for x, y, zz in q for d in (0, 6 + i % 2)], "planks", b)
m.ent("func_breakable", b, targetname="store", material=1, health=400)
w.meta["shut"].append((X - 60, Y - 60, X + 60, Y + 60, 0, 170))

# ------------------------------------------------------------ cargo that hangs in the mouth of the cave
X, Y = w.P(4905, 1990)
b = []
m.box(X - 36, Y - 36, 138, X + 36, Y + 36, 202, "crate", b), m.box(X - 40, Y - 5, 136, X + 40, Y + 5, 205, "trunk", b), m.box(X - 5, Y - 40, 136, X + 5, Y + 40, 205, "trunk", b)
m.ent("func_door", b, targetname="cargo", angles="0 -2 0", speed=650, wait=-1, lip=-42, dmg=150, spawnflags=0, movesnd=0, stopsnd=0)
at("cargorope", lambda: R.rope(24, 24, 0, 2, 2), 4905, 1990, 226, 0)
x, y = 5010, 2096
D_.solid(x - 6, y - 6, 24, x + 6, y + 6, 84), at("cleat", lambda: (lambda q: (R.use(q, "dark", "rope"), R.bar(q, "dark", -6, -6, 0, 6, 6, 60, "nsewt"), q)[2])(R.Mesh()), x, y, 24)
b = []
X, Y = w.P(x, y)
m.box(X - 9, Y - 9, 58, X + 9, Y + 9, 74, "mastwood", b), m.ent("func_button", b, target="cargo", wait=-1, speed=5, health=1, spawnflags=1)
b = []                                                                                                                   # a button that can be shot does not listen to the use key: a second one inside it does
m.box(X - 7, Y - 7, 60, X + 7, Y + 7, 72, "NULL", b), m.ent("func_button", b, target="cargo", wait=-1, speed=5, spawnflags=1)

# the mouth of the cave is broken rock, not a door frame
for y, t_, z_ in ((1786, 1, 110), (2134, -1, 136)):
    lump(w, [(*w.P(x, y + o * t_), z) for x in (4822, 4960) for o, z in ((0, 228), (118, 228), (62, 188), (0, z_))], "cave", rnd)

# ------------------------------------------------------------ cover and gear
for u, v, s in ((-130, 130, 64), (-130, 66, 64), (40, -130, 64), (240, 110, 64), (-300, -110, 64), (330, -100, 48)):
    crate(*G.place(u, v), 16, s)
crate(*G.place(-130, 98), 80, 48)
for u, v in ((20, -150), (-20, 160), (-100, 150)):
    crate(*G.place(u, v), 152, 56)
for x, y, s in ((5100, 1640, 64), (5320, 1720, 64), (5290, 1990, 64), (5040, 1880, 48), (5170, 1960, 64), (5260, 1580, 56), (2420, 300, 64), (2620, 600, 64), (3060, 300, 64), (700, 660, 64), (764, 670, 48), (1220, 620, 64)):
    crate(x, y, 24 if x > 4000 else 8, s)
crate(5320, 1720, 88, 48)
for x, y, z, s in ((4120, 620, 8, 64), (4190, 620, 8, 48), (4130, 700, 8, 56), (4400, 700, 8, 64), (4690, 4270, 160, 56), (1420, 1330, 8, 56), (1500, 4120, 24, 64), (1250, 4180, 24, 56), (3700, 4050, 24, 64), (4640, 2620, 24, 56), (4300, 1330, 24, 56), (3480, 4600, 160, 64), (4420, 4970, 160, 64), (4420, 4580, 160, 64), (3420, 5000, 160, 56), (780, 2420, 24, 56), (2250, 4650, 160, 56), (2820, 700, 8, 56)):
    if w.heights(*w.P(x, y)):
        crate(x, y, z, s)
barrel = lambda: A.fit("wooden_barrels_01", -12, 40, 40, 54, at=(-20, -20, 0), size=128, pick=0)  # noqa: E731
for x, y, z in ((4330, 610, 8), (4370, 640, 8), (4300, 890, 8), (4900, 4110, 160), (5360, 1840, 24), (5330, 1880, 24), (3460, 4560, 160), (4430, 5080, 160), (1100, 4090, 24), (2960, 260, 8), (2990, 300, 8), (720, 250, 8), (800, 268, 8)):
    at("keg", barrel, x, y, z, rnd.randrange(360), (17, 17, 54))
chest_ = lambda: A.low(A.fit("treasure_chest", 300, 58, 36, 40, at=(-29, -18, 0), size=128), 800, "chest_near", 128)  # noqa: E731
at("chest", chest_, 5230, 1540, 24, 70, (29, 18, 38))
at("chest", chest_, *G.place(-650, 90), 152, 0, (29, 18, 38))
for u, v, a_ in ((-330, 176, 180), (150, 176, 180), (270, 168, 180), (-210, -176, 0) ):                 # guns at their ports
    at("cannon", R.cannon, *G.place(u, v), 16, a_, (44, 24, 44))
    q = [G.place(u + i, v + j * (1 if v > 0 else -1)) for i in ((-64, 64) if v > 0 and u > 0 else (-34, 34)) for j in (0, 70)]
    D_.solid(min(x for x, y in q), min(y for x, y in q), 16, max(x for x, y in q), max(y for x, y in q), 150)                 # nobody falls behind a gun
for (x, y, z, a_) in ((3420, 4500, 160, 270), (3600, 4500, 160, 270), (4100, 4500, 160, 270)):
    at("cannon", R.cannon, x, y, z, a_, (44, 24, 44))
for i, (x, y, z) in enumerate(((2140, 1010, 40), (5000, 1560, 24), (1020, 4060, 24), (3700, 3960, 24), (2560, 860, 8), (2900, 420, 8))):
    if w.heights(*w.P(x, y)) and z != 40:
        at("coil", R.coil, x, y, z, i * 50) if w.ground(*w.P(x, y))[0] > z - 4 else print("no ground under the coil at", (x, y, z))
w.indoor = True
tbl = R.table  # noqa: E731
stool = R.stool  # noqa: E731
for i, (x, y, a_) in enumerate(((2110, 1410, 0), (3210, 1290, 90), (2180, 1910, 0), (2700, 1500, 0), (3200, 1960, 90))):
    at("table", tbl, x, y, 40, a_, (48, 24, 36) if a_ % 180 == 0 else (48, 24, 36)), at("stool", stool, x + (56 if a_ else 10), y + (0 if a_ else 42), 40, 30 * i, (11, 11, 26))
for x, y, a_ in ((1990, 1290, 0), (3230, 1430, 0), (2330, 1790, 90) if False else (2160, 1800, 0), (2720, 1630, 0), (3260, 1780, 90)):
    at("hammock", R.hammock, x, y, 40, a_)
at("table", tbl, 4760, 4120, 160, 20, (48, 24, 36)), at("stool", stool, 4790, 4170, 160, 0, (11, 11, 26)), at("hammock", R.hammock, 4880, 4270, 160, 60), at("hammock", R.hammock, 4400, 800, 8, 80)
at("table", tbl, *G.place(-600, -90), 152, 90, (48, 24, 36)), at("hammock", R.hammock, *G.place(-560, 120), 152, 90)
w.indoor = False
for x, y, z, a_ in ((900, 2560, 24, 40), (1200, 4060, 24, 0), (1130, 600, 8, 70), (3000, 900, 8, 20), (4580, 2700, 24, 60), (2330, 890, 8, 0)):
    at("netting", R.netting, x, y, z, a_) if w.ground(*w.P(x, y))[0] > z - 4 else print("no ground under the net at", (x, y, z))
at("netting", R.netting, 1400, 1590, 8, 130)
for i, (x, y, z, h) in enumerate(((2330, 240, 8, 260), (690, 540, 8, 270), (1200, 250, 8, 250), (3130, 230, 8, 300), (2300, 940, 8, 280), (2990, 940, 8, 240), (640, 2600, 24, 280), (1840, 4180, 24, 260), (4780, 2620, 24, 270), (4190, 1310, 24, 240), (3900, 4100, 24, 250), (3380, 5080, 160, 260), (4420, 4540, 160, 230))):
    if w.heights(*w.P(x, y)):
        k = i % 3
        far(f"palm{k}", lambda: SH.palmtree(k + 1, 250, far=True)), at(f"palm{k}", lambda: SH.palmtree(k + 1, 250), x, y, z, i * 47, (9, 9, 200))

# ------------------------------------------------------------ the fort: buttresses, a ledge of stone, a shed for the guard
def stone(x0, y0, x1, y1, z0, z1, tex="base"):
    (a, b), (c, d) = w.P(x0, y0), w.P(x1, y1)
    m.box(round(min(a, c)), round(min(b, d)), z0, round(max(a, c)), round(max(b, d)), z1, tex, m.detail)


def butt(x, y, nx, ny, z0=160, h=200):
    X, Y = w.P(x, y)
    m.hull([(round(X + nx * o + ny * s), round(Y + ny * o + nx * s), z) for s in (-22, 22) for o, z in ((0, z0), (0, z0 + h), (34, z0), (30, z0 + h * .55))], {"*": "coral", "bottom": "NULL"}, m.detail)


for x in (3330, 3560, 3960, 4240, 4470):
    butt(x, 4460, 0, 1)
for y in (4560, 5000):
    butt(3300, y, 1, 0), butt(4500, y, -1, 0)
stone(3300, 4460, 4500, 4470, 372, 388), stone(3300, 5140, 4500, 5150, 372, 388), stone(3300, 4470, 3310, 5140, 372, 388), stone(4490, 4470, 4500, 5140, 372, 388)
for i in range(4):                                                                                                      # lean-to roof
    a, b = 3420 + i * 240, 3420 + (i + 1) * 240
    q = [(*w.P(a, 4990), 268), (*w.P(b, 4990), 268), (*w.P(b, 5150), 340), (*w.P(a, 5150), 340)]
    m.hull([(round(x), round(y), z + d) for x, y, z in q for d in (0, 8)], {"*": "eaves", "top": "thatch"}, m.detail)
for i in range(5):
    x = 3426 + i * 237
    stone(x - 6, 5000, x + 6, 5012, 160, 274, "trunk")
stone(3414, 4998, 4386, 5014, 258, 270, "trunk")
w.indoor = True
at("table", tbl, 3700, 5085, 160, 0, (48, 24, 36)), at("stool", stool, 3680, 5045, 160, 0, (11, 11, 26)), at("table", tbl, 4150, 5090, 160, 0, (48, 24, 36))
at("hammock", R.hammock, 3920, 5085, 160, 0), at("keg", barrel, 3480, 5110, 160, 30, (17, 17, 54)), at("keg", barrel, 3525, 5118, 160, 70, (17, 17, 54)), at("coil", R.coil, 4330, 5095, 160, 0)
w.indoor = False
B_.box(-196, -8, -128, 196, 8, -118, "wale")

# ------------------------------------------------------------ the way to the sites
import waysigns  # noqa: E402
SHIP, CAVE, FORT = ("", "GALLEON", "A"), ("", "CAVE", "B"), ("", "FORT", "")
for x, y, deg, z, rows in ((2560, 560, 180, 100, ((SHIP, 90),)), (4050, 4800, 270, 250, ((SHIP, 180), (CAVE, 60))), (3600, 4750, 180, 250, ((SHIP, 180),)), (4300, 4750, 0, 250, ((CAVE, 0),)),
                           (4300, 1390, 180, 120, ((CAVE, 20),)), (4250, 700, 90, 120, ((CAVE, 30),))):
    D_.sign(waysigns.make("corsair"), x, y, deg, z, [(*a, to) for a, to in rows])
out = [(*CAVE, 2)]                                                             # over the mouth of the east tunnel: two pieces of wall meet there, so by hand
D_.wall("sign_CAVE2e", lambda: waysigns.make("corsair")(out), 3120, 405, 0, 185, 100, 40)
w.meta.setdefault("plates", []).append((out, *w.P(3120, 405), 0, 185))
w.meta["lead"] = {"GALLEON": "A", "CAVE": "B", "FORT": "CT"}

# ------------------------------------------------------------ light under the rock
for a in w.areas2:
    if not a.open and a.z1 > 0 and (a.name.startswith(("cave", "arch")) or "tunnel" in a.name or a.name.startswith(("gallery", "east steps", "shelf steps"))):
        x0, y0, x1, y1 = a.poly.bounds
        for i in range(max(1, round((x1 - x0) / 420))):
            for j in range(max(1, round((y1 - y0) / 420))):
                x, y = x0 + (x1 - x0) * (i + .5) / max(1, round((x1 - x0) / 420)), y0 + (y1 - y0) * (j + .5) / max(1, round((y1 - y0) / 420))
                if a.poly.contains(_sh.Point(x, y)):
                    w.light(round(x), round(y), round(max(w.ground(x, y, a.z0)[0], 0) + 90), 210, (255, 208, 146) if "tunnel" in a.name else (226, 222, 206))
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=1.0, haze=(214, 222, 226))
import sitemarks as K  # noqa: E402
D_.site("A", K.sailcloth, at=(-1400, 723, 180), z=38)
D_.site("B", K.wreckwood, 0, 66, 104, 126)        # what marks the two sites
w.marks = {}
w.sounds = {"birds": (bed(("4-223127-A-14", "4-187769-A-14"), 61, 9, 1200, (9, 17)), True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True)}
for i, (wav, x, y, z, r_, v) in enumerate((("birds", 2700, 1500, 400, LARGE, 2), ("birds", 1300, 3000, 500, LARGE, 2), ("birds", 3900, 4800, 400, LARGE, 2), ("drip", 5180, 1900, 200, LARGE, 3), ("drip", 2470, 3420, 100, LARGE, 3), ("drip", 1500, 860, 60, MEDIUM, 3), ("drip", 4240, 790, 60, MEDIUM, 3))):
    w.sound(f"bed{i}", wav, (*w.P(x, y), z), r_, v)
w.meta["water"] = 0
w.meta["tight"] = 12                                                                                                    # corners the checker cannot leave but a real player does (lab/walks.py tries each)
