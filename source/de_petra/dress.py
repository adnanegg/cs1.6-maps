"""Everything that stands, hangs and works in the rock town. Plan positions in units, like in generate.py."""
import lofoten as N
import medina as M
import opal as O
import soviet as V
from ships import lump
from gadgets import EVERYWHERE, Gadgets, LARGE, MEDIUM
from medina import bed
from paint import liquid
from PIL import ImageEnhance

rnd = random.Random(1812)
D_, G = Dress(w, {"tent": 200, "tray": 50, "shelf": 80, "shelf2": 80, "jars0": 60, "jars1": 60, "standing170": 90, "standing120": 80, "standing210": 90, "drum": 40, "generator": 300, "finds": 90, "ute": 450, "fire": 120, "face0": 200, "facade": 90}), Gadgets(m, w.name)
D_.frail = {"stool": (1, 15), "jars0": (4, 10), "jars1": (4, 10)}
w.loose = []                                                                          # small crates break
w.add("crate", ImageEnhance.Brightness(M.pic("crate")).enhance(1.04), 1)
at = D_.at


def front(name, mesh, x, y, look, z=0, lift=60):
    """Facade whose wall is at the plan position and that looks to `look`."""
    X, Y = w.P(x, y)
    D_.simpler(name, mesh)
    w.model(name, mesh, X, Y, z, look - 90)
    return X, Y


# ------------------------------------------------------------ the Treasury and the street of facades
w.middle["treasury"] = w.simple["treasury"] = P_.treasury(far=True)
front("treasury", P_.treasury, 4400, 1860, 180)
for s_ in (-1, 1):
    for u in (258, 172, 92):
        X, Y = w.P(4400 - 34, 1860 + s_ * u)
        w.ghosthull([(round(X + 20 * math.cos(a)), round(Y + 20 * math.sin(a)), z) for a in np.arange(8) * math.pi / 4 + .39 for z in (0, 262)])


def along(p, q, t=.5):
    """Middle of a straight piece of the street wall and the way it looks."""
    x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
    return x, y, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) + 90


ST = [(2180, 2700), (2560, 2800), (3100, 2780), (3900, 2980), (3900, 3480), (3000, 3420), (2160, 3260)]
front("face0", lambda: P_.facade(330, 440, (72, 118), 0, True), *along(ST[4], ST[5], .56))
front("face1", lambda: P_.facade(290, 380, (72, 118), 2, True), *along(ST[4], ST[5], .92))
front("face2", lambda: P_.facade(300, 420, (72, 118), 0, True), *along(ST[5], ST[6], .24))
front("face3", lambda: P_.facade(250, 350, (70, 112), 1, True), *along(ST[2], ST[3], .2))
front("face4", lambda: P_.facade(230, 330, (84, 112), 2), 3900, 3300, 180)
front("face5", lambda: P_.facade(210, 320, (72, 112), 1, True), *along(ST[1], ST[2], .74))
# the columns of the old street, most of them broken
for i, (x, y, h) in enumerate(((2560, 3010, 170), (2760, 3040, 120), (2960, 3060, 210), (3180, 3110, 120), (3400, 3160, 170), (3600, 3210, 210), (2540, 3190, 120), (2960, 3260, 170), (3380, 3350, 120))):
    at(f"standing{h}", lambda h=h: P_.standing(h, 22, h != 210, h), x, y, None, i * 47, (20, 20, h))
for i, (x, y, yaw) in enumerate(((2690, 3150, 30), (3230, 3230, 80), (3500, 3060, 140), (3720, 1500, 20), (3400, 2200, 100))):
    at("drum", lambda: P_.drum(22, 34), x, y, None, yaw, (17, 20, 42))

# ------------------------------------------------------------ the people who live here: tents, fires, coffee
for i, (x, y, yaw) in enumerate(((2330, 3130, -80), (700, 940, -90))):
    X, Y = at("tent", P_.tent, x, y, None, yaw)
    for x0, x1, y0, y1, h in ((-168, 168, -90, -80, 58), (-170, -160, -85, 40, 70), (160, 170, -85, 40, 70)):
        w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(a, b, w.ground(X, Y)[0] + c) for a in (x0, x1) for b in (y0, y1) for c in (0, h)])])
at("fire", P_.fire, 2480, 3110), at("fire", P_.fire, 1560, 2530), at("jars0", lambda: M.jars(0), 2300, 3060, None, 20, (22, 22, 40)), at("jars1", lambda: M.jars(1), 1850, 2450, None, 200, (22, 22, 40))
at("banquette", M.banquette, 1660, 2752, 0, 180, (-60, 0, 0, 60, 34, 18)), at("tray", M.tray, 1690, 2680, 0, 15, (18, 18, 20))
at("carpetf0", lambda: M.carpet(0, 150, False), 1690, 2660, .4, 90), at("carpetf1", lambda: M.carpet(1, 130, False), 1680, 2250, .4, 0)
D_.wall("carpetw2", lambda: M.carpet(2, 110), 1530, 2590, 270, 118, 110, 10), D_.wall("carpetw3", lambda: M.carpet(3, 100), 1680, 2260, 180, 112, 100, 10)
at("shelf", lambda: N.shelf(seed=3), 1862, 2540, 0, 90, (66, 15, 86)), at("jars1", lambda: M.jars(1), 1550, 2170, 0, 40, (22, 22, 40)), at("banquette", M.banquette, 1680, 2146, 0, 0, (-60, 0, 0, 60, 34, 18))
# ------------------------------------------------------------ the diggers: store, camp, tables of finds, scaffold at the ledge
for i, (x, y, yaw) in enumerate(((4240, 3490, 0), (4960, 4760, 20), (4980, 4180, 100), (4640, 2280, 0))):
    at("finds", P_.finds, x, y, None, yaw, (64, 22, 37))
at("shelf", lambda: N.shelf(seed=3), 4200, 3218, 0, 180, (66, 15, 86)), at("shelf2", lambda: N.shelf(seed=5), 4340, 3218, 0, 180, (66, 15, 86))


def crate(x, y, s=64, z=None):
    X, Y = w.P(x, y)
    w.crate(X, Y, s, s, w.ground(X, Y)[0] if z is None else z)


for x, y, s in ((4180, 2170, 64), (4120, 2180, 48), (4120, 3478, 48), (4440, 4420, 64), (5100, 4560, 64), (5030, 4560, 48), (4836, 2010, 40)):       # the diggers' boxes; the town itself gives its own cover
    crate(x, y, s)


def solids(name, mesh, x, y, yaw, parts, z=None):
    """Thing with several solid boxes, each turned in its own way: (x, y, z, length, depth, height, turn)."""
    X, Y = at(name, mesh, x, y, z, yaw)
    Z = w.ground(X, Y)[0] if z is None else z
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for u, v, h0, a, d, h, t in parts:
        w.ghosthull([tuple(map(round, p)) for p in w.turned(X + u * c - v * s, Y + u * s + v * c, yaw + t, [(i, j, Z + h0 + k) for i in (-a / 2, a / 2) for j in (-d / 2, d / 2) for k in (0, h)])])


for x, y, yaw, k in ((3600, 1610, 20, 0), (3850, 2110, 110, 2), (3560, 2160, 60, 1), (2010, 4000, 10, 0), (1560, 3610, 130, 1), (1830, 3560, 40, 2), (2420, 3200, 80, 0), (3260, 2960, 15, 1), (3300, 3300, 170, 2), (2620, 2420, 0, 1), (2900, 1920, 80, 0), (1390, 470, 100, 2), (3900, 4500, 60, 0), (2700, 4170, 20, 1)):
    solids(f"blocks{k}", lambda k=k: P_.blocks(k), x, y, yaw, P_.BLOCKS[k])
for x, y, yaw, L, k in ((900, 1780, 0, 150, 0), (1040, 2330, 70, 110, 1), (1260, 3110, 140, 100, 2), (640, 640, 30, 170, 0), (2330, 1040, 0, 90, 1), (2560, 1440, 50, 80, 2), (4350, 2580, 10, 110, 2), (4600, 3250, 80, 100, 1), (3320, 4330, 40, 140, 0), (2940, 4170, 0, 100, 2), (4260, 4740, 0, 160, 0), (5240, 4200, 90, 140, 2), (3760, 2660, 20, 110, 1), (1000, 3860, 0, 90, 1), (2480, 4650, 0, 80, 2)):
    X, Y = at(f"boulder{k}_{L}", lambda k=k, L=L: P_.boulder(L, k), x, y, None, yaw)
    q = w.shapes[f"boulder{k}_{L}"].bounds()
    r0, r1, h = min(-q[0][0], q[1][0]) * .86, min(-q[0][1], q[1][1]) * .86, q[1][2] * .92
    g = w.ground(X, Y)[0]
    pts = [(r0 * math.cos(a) * f, r1 * math.sin(a) * f, z) for a in np.arange(8) * math.pi / 4 + .39 for f, z in ((1, g - 8), (1, g + h * .5), (.6, g + h))]
    w.ghosthull(sorted({tuple(map(round, p)) for p in w.turned(X, Y, yaw, pts)}))
# the camp of the diggers
kit.tent(*w.P(4420, 4640), 0), kit.tent(*w.P(4660, 4800), 40, 1)
at("generator", lambda: A.thing("portable_generator", 500, 66), 5180, 4400, None, 90, (22, 32, 40))
at("barrow", lambda: A.fit("sk_rwheelbarrow", 420, 32, 72, 34, at=(-16, -36, 0), size=128), 4480, 4200, None, 140, (14, 32, 26)), at("barrow", lambda: A.fit("sk_rwheelbarrow", 420, 32, 72, 34, at=(-16, -36, 0), size=128), 3960, 2280, None, 40, (14, 32, 26))
X, Y = at("ute", lambda: A.fit("sk_oldpickup", 1500, 84, 196, 82, at=(-42, -98, 0), size=256), 5080, 4800, None, 60)
for b_ in ((-40, -96, 8, 40, 96, 44), (-36, -30, 44, 36, 34, 78)):
    w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, 60, [(i, j, 64 + k) for i in (b_[0], b_[3]) for j in (b_[1], b_[4]) for k in (b_[2], b_[5])])])
ladder(w, 3336, 2060 - 1, 0, HI, 0)
# ------------------------------------------------------------ the water of the cistern. Either wheel lets it out for half a minute: the swim becomes a run, and the well a deep fall
b = []
w.add("!pool", liquid((66, 96, 84)), 2)
(x0, y0), (x1, y1) = w.P(1760, 1330), w.P(2900, 2620)
m.box(x0, y0, LOW - 4, x1, y1, FULL, {"top": "!pool", "*": "NULL"}, b)
m.ent("func_water", b, targetname="cistern", skin=-3, rendermode=2, renderamt=150, WaveHeight=1, speed=34, lip=8, wait=32, angles="0 -2 0", movesnd=0, stopsnd=0)
for x, y, deg, z in ((1520, 1130, 122, 47), (2400, 2700, 171, -31)):
    X, Y, yaw, n = D_.wall("sluice", P_.wheel, x, y, deg, z + 50, 56, 60)
    b = []
    m.hull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(i, j, z + k) for i in (-19, 19) for j in (0, 19) for k in (31, 69)])], "NULL", b)
    m.ent("func_button", b, target="cistern", wait=33, speed=5, spawnflags=1, sounds=21)
    w.meta.setdefault("wheels", []).append((X, Y, z + 50))
# ------------------------------------------------------------ boards of the park
N.BOARD = (92, 58, 36)
TR, TE, GA, HP, CA = ("", "TREASURY", "A"), ("", "THEATRE", "B"), ("", "GATE", ""), ("", "HIGH PLACE", ""), ("", "CAMP", "")
for x, y, deg, rows in ((1330, 900, 20, ((TR, 0), (TE, 110))), (2330, 1330, 70, ((TR, 20), (HP, 110))), (3820, 2660, 90, ((TR, 270), (TE, 160))), (2420, 2900, 300, ((HP, 0), (TE, 130))), (4420, 4200, 225, ((TR, 270), (TE, 170))), (3300, 4330, 180, ((TE, 190), (CA, 10))), (4560, 2900, 250, ((TR, 240), (CA, 70)))):
    N.signpost(D_, x, y, deg, [(*a, to) for a, to in rows])
w.meta["lead"] = {"TREASURY": "A", "THEATRE": "B", "GATE": "T", "CAMP": "CT"}


# ------------------------------------------------------------ the water of the cistern
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), haze=(226, 200, 176))
# ------------------------------------------------------------ light in the rock
for x, y, z in ((4560, 1860, 0), (4780, 1960, 0), (4620, 2210, 0), (5100, 2200, 14), (5060, 2780, 44), (4240, 3360, 0), (4530, 3420, 30), (1560, 2600, 0), (1760, 2560, 0), (1680, 2260, 0), (1700, 1300, -50), (2000, 1780, LOW), (2300, 2040, LOW), (2560, 2240, LOW), (2440, 2520, -90)):
    w.light(*w.P(x, y), z + 104, 180, (255, 200, 130))
w.marks = {}
w.sounds = {"fire": (bed(("1-17808-A-12", "1-17808-B-12"), 19, 6, 900, (.2, 1.2)), True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True)}
w.sound("fire0", "fire", (*w.P(2480, 3110), 30), MEDIUM, 2), w.sound("fire1", "fire", (*w.P(1560, 2530), 30), MEDIUM, 2), w.sound("drip0", "drip", (*w.P(2600, 2150), -30), MEDIUM, 3)
w.meta["tight"] = 12
