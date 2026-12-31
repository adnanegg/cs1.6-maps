"""Bridges, wind, and the few things that stand in the village. Positions are in cells of 128 units."""
import random
import medina as M
import sitemarks as K
import waysigns
from gadgets import LARGE
from medina import bed

rnd = random.Random(77)
D_ = Dress(w)
D_.frail = {"barrel": (2, 40), "sacks": (3, 30)}
w.loose = []
w.add("crate", M.pic("crate"), 1)
c2 = lambda p: (p[0] * 128, p[1] * 128)  # noqa: E731


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def crate(x, y, s=64, z=0):
    w.crate(*w.P(x * 128, y * 128), s, s, z)


def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(*c2((x0, y0))), z0, *w.P(*c2((x1, y1))), z1, tex, m.detail if to is None else to)


# ------------------------------------------------------------ across the chasm
S.ropebridge(w, c2((6.65, 20.95)), c2((7.15, 23.7)), 0)
S.coveredbridge(w, c2((14.3, 18.5)), c2((15.38, 21.29)), 0)
S.rockarch(w, c2((19.4, 11.4)), c2((22.9, 13.05)), LOW, wide=150)
S.stonebridge(w, c2((22.3, 5.08)), c2((25.6, 6.44)), 0, wide=180)
S.brink(w, [(*c2(p), r * 128) for *p, r in ((6.6, 20.9, .62), (7.4, 23.9, .62), (14.3, 18.5, 1), (15.7, 22, 1), (22, 5, 1.05), (25.6, 6.4, 1), (17.7, 15.7, 1.1), (19.7, 17.6, 1.5), (11, 20.3, .95), (11.2, 22.8, 1.7), (35.9, 4.75, .75), (36, 8.6, 1.6))])
S.updraft(w, *c2((17.95, 17.05)), 45, -300, 132, drift=130), S.updraft(w, *c2((11, 21.35)), 82, -300, 132, drift=60), S.updraft(w, *c2((36.4, 6.2)), 90, -300, 200, half=198, drift=60)
S.deadly(w)
for x, y in ((16.4, 16.5), (10, 19.9), (34.7, 4.2)):
    at("windsock", S.windsock, x, y, 0, rnd.randrange(360), (4, 4, 140))

# ------------------------------------------------------------ A: the dock. The balloon hangs beside it
B(3.4, 30.2, -16, 5.2, 32.6, 0, {"*": "timber", "top": "planks"})
X, Y = w.P(2.6 * 128, 31.4 * 128)
w.model("balloon", S.balloon, X, Y, -6, 90, lift=(0, 0, 60))
w.ghost(X - 38, Y - 52, -8, X + 38, Y + 52, 40)
for x, y, s in ((6.4, 29.2, 64), (6.9, 29.2, 48), (10.4, 33.6, 64), (10.4, 33.1, 64), (10.9, 33.6, 48), (9.6, 29.4, 64), (6.2, 33.8, 64), (7.9, 32.6, 64), (12, 29.6, 48)):
    crate(x, y, s)
crate(10.4, 33.35, 64, 64)

# ------------------------------------------------------------ B: the mill. Stones in the middle, a gallery round two sides, the sails outside
def octagon(x, y, r, z0, z1, tex, to=None):
    X, Y = w.P(x * 128, y * 128)
    m.hull([(round(X + r * math.cos(a)), round(Y + r * math.sin(a)), z) for a in np.arange(8) * math.pi / 4 + math.pi / 8 for z in (z0, z1)], tex, m.detail if to is None else to)


octagon(33.4, 13.2, 86, 0, 30, {"*": "masonry", "top": "flags"}), octagon(33.4, 13.2, 62, 30, 52, "flags"), octagon(33.4, 13.2, 9, 52, 236, "timber")
B(29.8, 13.9, 120, 31.1, 16.4, 128, "planks"), B(29.8, 12.6, 120, 31.1, 13.9, 128, "planks"), B(34.4, 15.1, 120, 37, 16.4, 128, "planks"), B(35.8, 12.6, 120, 37, 15.1, 128, "planks")
B(31.1, 15.4, 120, 34.4, 16.4, 128, "planks")
for x0, y0, x1, y1 in ((31.04, 13.6, 31.1, 15.4), (31.1, 15.4, 34.4, 15.46), (34.4, 15.1, 35.8, 15.16), (35.8, 13, 35.86, 15.1)):
    B(x0, y0, 128, x1, y1, 162, "timber")
for i in range(10):
    B(36.2, 8.9 + i * .37, 0 if i > 7 else i * 12, 37, 8.9 + (i + 1) * .37 + .01, (i + 1) * 12, {"*": "timber", "top": "planks"})
for x, y in ((31.05, 14.6), (34.4, 15.4), (35.8, 12.8)):
    B(x - .05, y - .05, 0, x + .05, y + .05, 120, "timber")
for x, y, s, z in ((35.9, 14.6, 64, 0), (35.4, 14.6, 48, 0), (31.2, 13.0, 64, 0), (30.6, 9.4, 64, 0), (31.4, 15.6, 64, 0), (31.9, 15.7, 48, 0), (30.2, 15.9, 48, 128)):
    crate(x, y, s, z)
w.add("sail", F_.dyed("hessian_230", (214, 202, 176), 128, 128, (0, 0, .5, .5), contrast=.8), 1)
X, Y = w.P(30.4 * 128, 6.8 * 128)
b = []
for k in range(4):                                                            # sails on the south face
    c, s = math.cos(k * math.pi / 2 + .4), math.sin(k * math.pi / 2 + .4)
    f = lambda u, v, y: (round(X + c * u - s * v), round(Y - y), round(262 + s * u + c * v))  # noqa: E731,B023
    m.hull([f(u, v, y) for u in (0, 176) for v in (-4, 4) for y in (18, 24)], "timber", b), m.hull([f(u, v, y) for u in (40, 172) for v in (4, 40) for y in (20, 22)], "sail", b)
m.box(X - 4, Y - 25, 258, X + 4, Y - 17, 266, "ORIGIN", b)
m.ent("func_rotating", b, angles="0 0 0", speed=22, spawnflags=1 | 8 | 64, fanfriction=20, volume=0, zhlt_lightflags=2)          # turns from the start, about y, and lets people through

# ------------------------------------------------------------ cover in streets and courts
for x, y, s in ((9.4, 8.2, 64), (3.7, 8.8, 64), (3.7, 8.3, 48), (4.8, 11.5, 64), (5.0, 15.9, 48), (12.4, 14.5, 64), (12.9, 14.5, 64), (15.4, 12.4, 64), (13.6, 11.2, 48), (19.7, 8.2, 64), (17, 3.8, 64), (17.5, 3.8, 48), (18.6, 5.6, 64), (12.4, 3.5, 48), (15.6, 14, 64), (10.1, 17.6, 64),
                (5.4, 18.4, 64), (8.1, 26, 48), (19.2, 24.6, 64), (24.6, 27.6, 64), (24.1, 27.7, 48), (20, 28.8, 64), (28.2, 31.6, 64), (28.4, 35.2, 64), (28.4, 34.7, 48), (18, 35.2, 64), (15.8, 31, 48), (30.8, 32.6, 64), (35, 27.6, 48), (34.1, 22.4, 64), (30.6, 18.7, 64), (27.9, 16.6, 48),
                (25, 11.8, 64), (28.1, 8.6, 64), (25.8, 8, 64), (29.6, 5.9, 64)):
    crate(x, y, s)
for x, y, s in ((20.4, 20.7, 64), (23.2, 18.6, 64), (10.3, 24.2, 48)):
    crate(x, y, s, HI)
crate(31.2, 9.4, 64, ROOF), crate(12.65, 14.5, 64, 64)
barrel = lambda: A.fit("wine_barrel_01", -10, 34, 34, 48, at=(-17, -17, 0), size=128)  # noqa: E731
for x, y in ((9.8, 3.2), (16.4, 8.6), (4.9, 28.4), (25, 23.6), (23.4, 35.7), (32.6, 31.9), (28, 6.3), (30.8, 24.4), (14.6, 26.4), (12.9, 8.4)):
    at("barrel", barrel, x, y, 0, rnd.randrange(360), (15, 15, 48))
octagon(21.6, 26, 54, 0, 34, {"*": "masonry", "top": "slate"})                                            # the well, closed with a slab
# ------------------------------------------------------------ rooms
w.indoor = True
table, stool = lambda: A.fit("wooden_table_02", 120, 84, 50, 38, at=(-42, -25, 0), size=128), lambda: A.thing("wooden_stool_01", 80, 26)  # noqa: E731
for x, y, yaw in ((13.6, 6.6, 0), (30.2, 27.4, 0)):
    at("table", table, x, y, 0, yaw, (42, 25, 38)), at("stool", stool, x + .1, y + .42, 0, 0, (9, 9, 22))
at("loom", M.loom, 15.7, 28.4, 0, 0, (44, 24, 60))
crate(16.9, 26.3, 48), crate(27.8, 24.4, 64), crate(28.3, 24.4, 64), crate(27.8, 24.4, 48, 64), crate(30.9, 25.6, 64), crate(14.6, 8.6, 48)
import soviet as V  # noqa: E402


def put(kind, x, y, deg):
    """Furniture against the wall that lies towards deg."""
    f, wide, tall, bx = {"cabinet": (lambda: A.fit("painted_wooden_cabinet", 0, 90, 28, 44, at=(-45, 0, 0), size=128), 90, 46, (45, 28, 44)), "stove": (lambda: A.fit("electric_stove", 0, 38, 36, 42, at=(-19, 0, 0), size=128), 40, 42, (19, 36, 42)),
                         "bed": (lambda: A.low(A.fit("vintage_day_bed", 500, 150, 62, 60, at=(-75, 0, 0), size=128), 140, "bed_near", 128), 150, 60, (75, 62, 26)), "rack": (lambda: V.wallrack(128, 76, 40, True, 3), 128, 80, (64, 40, 76))}[kind]
    D_.wall("wallrack" if kind == "rack" else kind, f, x * 128, y * 128, D_.clear(x * 128, y * 128, deg, 0, wide / 2, tall, 500), 0, wide, tall, bx)


FURNITURE = (("cabinet", 13.2, 7.4, 270), ("stove", 14.2, 7.2, 270), ("bed", 13.6, 8, 90), ("rack", 15.6, 27, 270), ("cabinet", 16.4, 28.4, 0), ("rack", 29.6, 27.4, 90), ("cabinet", 30, 24.8, 270))
w.indoor = False

# ------------------------------------------------------------ every way in: cushions of plaster round the doors, pine on the inside, dressed stone at the mill and the tunnels (finish.py)
import finish  # noqa: E402
RGB = {"lime": (208, 200, 184), "ochre": (204, 162, 104), "blue": (122, 152, 166)}
TONE = {k: S.limewash(v) for k, v in RGB.items()}
FI = finish.Finish(w, D_, finish.Style(F_.dyed("rustic_stone_wall", (158, 148, 132), 128, 128, keep=.3, contrast=.8), F_.dyed("rough_wood", (138, 104, 70), 64, 128, keep=.15, contrast=.8), F_.dyed("clay_roof_tiles", (112, 116, 122), 256, 256, keep=.12, contrast=.8), slope=.45, out=26))


def frame(tex, L, h, level, out_, back):
    q, below, *_ = FI.here
    if q.startswith(("door", "way ", "hopper")) or h < 90:
        return False
    s = f"{L}x{h}{'' if level else 's'}{'' if out_ else 'in'}"
    if below.startswith("way "):
        return f"cavemouth{s}", lambda: finish.stoneframe(FI.st, L, h, False, deep=4, wide=17, out=6)
    if L > 90:
        return f"millgate{s}", lambda: finish.stoneframe(FI.st, L, h, level, deep=4, outdoors=out_)
    if not out_:
        return f"pine{s}", lambda: S.pineframe(L, h, level)
    k = home_tone(FI.here[2])
    return f"portal_{k}{s}", lambda: S.portal(TONE[k], L, h, level)


def home_tone(p):
    """Colour of the house that a spot of wall belongs to: the wall above its stone foot."""
    f = min((f for f in FI.pieces if f[4] in TONE and f[5].open), key=lambda f: finish.shapely.LineString([f[0], f[1]]).distance(Point(*p)))
    return f[4]


FI.mouths(stone=(), make=frame)
w.indoor = True
for q in FURNITURE:                                                           # after the frames: a cupboard keeps clear of a door
    put(*q)
at("sacks", lambda: M.bales(0), 16, 26.4, 0, 0, (50, 30, 50))
w.indoor = False

# ------------------------------------------------------------ marks and signs
D_.site("A", S.kite_a, 0, 70, 100, 122, eye=(0, 150)), D_.site("B", S.millstone_b, 180, 18, 96, 96)
AA, BB = ("", "DOCK", "A"), ("", "MILL", "B")
for x, y, deg, z, rows in ((7.6, 8.6, 60, 0, ((AA, 90), (BB, 0))), (4.2, 14.4, 60, 0, ((AA, 90),)), (12.4, 13, 60, 0, ((AA, 120), (BB, 320))), (18, 7.6, 0, 0, ((BB, 0),)), (22.6, 27.6, 200, 0, ((AA, 150), (BB, 300))), (25.4, 32, 200, 0, ((AA, 180), (BB, 350))),
                        (34.4, 24.6, 270, 0, ((BB, 270),)), (27.4, 20, 300, 0, ((BB, 270),)), (17.4, 35.4, 200, 0, ((AA, 190),))):
    try:
        D_.sign(waysigns.make("updraft"), x * 128, y * 128, deg, z + 100, [(*a, to) for a, to in rows])
    except (SystemExit, AssertionError) as e:
        print("WARNING, no sign:", x, y, e)

# ------------------------------------------------------------ house fronts: windows in rows under heavy roofs of slate, one front door for a house that nobody can enter
SHUT = {"lime": ((58, 96, 116), (150, 70, 46)), "ochre": ((74, 92, 70), (112, 74, 48)), "blue": ((196, 178, 140), (120, 84, 56))}
HOMES, inhabited, doors_at, n_ = {}, {repr(o[6]) for o in FI.over}, [], [0, 0]
free = lambda p, half, z0, z1: not any(math.dist(p, t[:2]) < half + t[2] + 6 and z0 < t[4] and z1 > t[3] for t in D_.taken)  # noqa: E731
crates = [P.mean(0) for _, P, *_ in w.placed]
for f in sorted(FI.pieces, key=lambda f: (f[0][0], f[0][1], f[2])):
    if f[5].open and not f[5].wall and f[4] in RGB and math.dist(f[0], f[1]) >= 70:
        HOMES.setdefault(repr(f[6]), []).append(f)
for home, walls_ in sorted(HOMES.items()):
    r = random.Random(home)
    tex = walls_[0][4]
    colour, low_row, style = r.choice(SHUT[tex]), r.random() < .45, r.randrange(3)
    bays = []
    for a, b, lo, hi, _, q_, _, n in walls_:
        L = math.dist(a, b)
        K = max(1, round(L / 165))
        bays += [(a + (b - a) * (i + .5) / K, n, lo, hi, q_, L, abs(i - (K - 1) / 2)) for i in range(K)]
    if home not in inhabited:
        can = [y for y in bays if not y[4].base and y[4].rank and y[5] > 104 and y[4].z0 > -10 and free(y[0], 50, y[4].z0, y[4].z0 + 124) and abs(w.ground(*(y[0] + y[1] * 30))[0] - y[4].z0) < 1
               and not any(math.dist(c, y[0] + y[1] * 40) < 84 for c in crates) and min([math.dist(y[0], p) for p in doors_at] + [9999]) > 420]
        if can:
            p, n, lo, hi, q_, *_ = max(can, key=lambda y: min(y[5], 420) - 60 * y[6])
            z = q_.z0
            D_.front(f"housedoor_{tex}{colour[0]}", lambda: S.housedoor(colour, TONE[tex]), *p, z, math.degrees(math.atan2(n[1], n[0])) - 90, size=(128, 128))
            t = np.array((-n[1], n[0]))
            w.ghosthull([tuple(map(round, (*(p + t * i + n * j), z + h_))) for i in (-44, 44) for j in (0, 19) for h_ in (0, 6)])
            D_.taken.append((*p, 48, z, z + 126)), doors_at.append(tuple(p))
            n_[1] += 1
    for p, n, lo, hi, q_, L, mid in bays:
        for row, z in ((1, q_.z0 + 166), (0, q_.z0 + 60)):
            if q_.base or z + 78 > hi - 8 or z < lo + 8 and row or not row and (not low_row or lo > z) or not free(p, 34, z - 12, z + 70):
                continue
            st = ("open", "half", "shut")[(style + (r.random() < .3)) % 3] if row else ("shut", "half")[r.random() < .5]
            D_.front(f"window_{tex}{colour[0]}{st}", lambda: S.window(colour, TONE[tex], st), *p, z, math.degrees(math.atan2(n[1], n[0])) - 90)
            D_.taken.append((*p, 34, z - 8, z + 68))
            n_[0] += 1
print("houses: %d, windows %d, doors %d" % (len(HOMES), *n_))
FI.roofs(("lime", "ochre", "blue", "fieldstone", "masonry"), low=190, high=340, deep=120, chimneys=.4)
for a, b, lo, hi, tex, q_, home, n in w.fronts(24):                                                         # walls that rise above the roofs: a coping of slate, seen from the front only
    if q_.open and hi == q_.z1 and hi - max(q_.z0, 0) >= 340 and tex in ("lime", "ochre", "blue", "fieldstone", "masonry", "rock"):
        L_ = round(math.dist(a, b))
        w.middle[f"coping{L_}"] = w.simple[f"coping{L_}"] = S.coping(L_)
        w.model(f"coping{L_}", lambda: S.coping(L_), *((a + b) / 2), hi, math.degrees(math.atan2(n[1], n[0])) - 90)
FI.rooms(("tea house", "weaver", "granary"), every=84, skirt=8, least=60000)

# ------------------------------------------------------------ lamps in rooms and tunnels
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.name in ("hopper", "door0"):
        continue
    nx, ny = max(1, round((x1 - x0) / 340)), max(1, round((y1 - y0) / 340))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            if not a.poly.buffer(-14).contains(Point(x, y)):
                x, y = a.poly.representative_point().coords[0]
            if any(z[2].open and z[0] <= a.z1 <= z[1] for z in w.heights(x, y)):
                continue
            w.light(round(x), round(y), round(a.z1 - (60 if a.name == "mill" else 30)), 200, (255, 214, 156))
            w.model("lamp", M.lantern, round(x), round(y), a.z1, 0) if False else None

# ------------------------------------------------------------ birds far away, and the sky
w.marks, w.meta["lead"] = {}, {}
w.sounds = {"birds": (bed(("4-187769-A-14", "4-223127-A-14"), 52, 6, 1100, (6, 12)), True)}
for i, (x, y, z) in enumerate(((6, 14, 240), (20, 24, 240), (34.4, 23, 240), (9, 31, 260))):
    w.sound(f"bed{i}", "birds", (*w.P(x * 128, y * 128), z), LARGE, 2)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
SUN = (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p))
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", SUN, light=1.02, haze=(226, 232, 238))
S.cloudsea(w.out / "gfx" / "env", w.sky, SUN)
