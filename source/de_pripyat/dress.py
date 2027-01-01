"""Everything that stands, hangs and sounds in the town. Positions are in cells of 128 units, like in generate.py."""
import random
import shapes as SH  # noqa: F401
from medina import bed

rnd = random.Random(86)
D_ = Dress(w)
D_.frail = {"chair": (1, 15), "chairw": (1, 15), "boxes": (1, 20)}
D_.lighter = {"mark_funfair": 200, "rink": 220, **{f"bumper_{c}": 100 for c in ("red", "blue", "yellow", "teal")}, **{f"car_{c}": 300 for c in ("gray", "blue", "green", "red")}, "desk": 110, "odesk": 160, "tv": 130, "piano": 200, "stove": 120, "radiator": 90, "bed": 180, "drawers": 90, "shopshelf": 160, "canteen": 90, "masks": 200, "sofa": 110, "table": 90}
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 210, 200, 440, 380
w.loose = []                                                                          # small crates break
w.add("crate", __import__("medina").pic("crate"), 1)
c_ = lambda v: v * 128  # noqa: E731


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def wall(name, mesh, x, y, deg, z, wide=40, tall=60, box=None, off=0):
    return D_.wall(name, mesh, x * 128, y * 128, deg, z, wide, tall, box, off)


def fill(x, y, z, v=110, rgb=(214, 222, 226)):
    """Grey daylight that comes in through the windows."""
    w.light(*w.P(x * 128, y * 128), z, v, rgb)


def far(name, mesh):
    w.middle[name] = w.simple[name] = mesh()


def crate(x, y, s=64, z=None):
    X, Y = w.P(x * 128, y * 128)
    w.crate(X, Y, s, s, w.ground(X, Y)[0] if z is None else z)


# ------------------------------------------------------------ trees: a town for forty years without gardeners
for i, (h, col) in enumerate(((330, "gold"), (290, "rust"), (360, "gold"), (240, "dull"))):
    far(f"birch{i}", lambda: V.birchtree(i + 1, h, col, far=True))
TREES = ((11, 4.4, 2), (15, 7.6, 0), (14.7, 4.3, 1), (9, 11.6, 0), (14.9, 11.4, 1), (18.6, 13.3, 0), (24.1, 11.5, 1), (27.3, 15.9, 0), (31, 12.2, 2), (27.4, 6.2, 1), (31.1, 1.9, 0), (5.8, 21, 3), (5.05, 13.4, 3), (4.7, 30.6, 0),
         (10.2, 24.8, 0), (15.7, 21.6, 1), (13.4, 25.2, 2), (16.2, 30.3, 1), (21.2, 30.3, 0), (27.8, 32.3, 2), (31.7, 28.1, 0), (36.4, 33.3, 1), (27.7, 28.6, 3), (28.6, 36, 1), (36.4, 6, 3), (12.8, 33, 3),
         (18.1, 24.2, 0), (19.2, 26.6, 2), (21, 24.6, 1), (22.1, 26.9, 0), (20.9, 26.0, 2), (24.4, 23.4, 3), (20.6, 27.1, 3))
for x, y, k in TREES:
    h, col = ((330, "gold"), (290, "rust"), (360, "gold"), (240, "dull"))[k]
    at(f"birch{k}", lambda: V.birchtree(k + 1, h, col), x, y, None, rnd.randrange(0, 360, 30), (8, 8, 150))
for x, y, col, r_ in ((17.6, 25.6, "dull", 40), (20, 25.6, "rust", 34), (21.8, 25.6, "dull", 44), (22.4, 23.3, "rust", 38), (24.6, 24.2, "dull", 36), (18.6, 23.4, "dull", 30), (15.7, 25.4, "rust", 38), (9.4, 21.2, "dull", 34), (10.4, 8.1, "dull", 34), (15.6, 5.2, "rust", 30),
                      (8.3, 12.1, "dull", 30), (22.7, 13.7, "dull", 30), (31.6, 16.6, "rust", 34), (27.3, 26.4, "dull", 32), (36.6, 27.4, "rust", 36), (6.2, 25.6, "dull", 34), (15.3, 36, "dull", 32), (35.3, 4.7, "rust", 30)):
    at(f"shrub_{col}{r_}", lambda: V.shrub(r_, col, r_), x, y, None, rnd.randrange(360))

# ------------------------------------------------------------ cars that nobody came back for
CAR = {"gray": 0, "blue": 1, "green": 2, "red": 3}
for col, x, y, yaw in (("gray", 28.2, 1.9, 8), ("red", 33.1, 5.6, 84), ("green", 21.6, 2.55, 92), ("blue", 29.5, 10.2, 172), ("red", 5, 22.3, 5), ("gray", 32.7, 13.4, 96), ("green", 16.2, 34.4, 176), ("blue", 24.6, 31.6, 86), ("blue", 36.3, 11, 176)):
    at("car_" + col, lambda: A.fit("sk_zhiguli", 760, 78, 186, 62, pick=CAR[col], size=256, at=(-39, -93, 0)), x, y, None, yaw, (37, 90, 38), more=((-32, -46, 38, 32, 58, 61),))

# ------------------------------------------------------------ street furniture
at("busstop", lambda: A.thing("sk_busstop", 420, 220), 30.2, 6.55, 0, 90, more=((-44, -110, 0, -36, 110, 150),))
for x, y, yaw in ((26.5, 3.2, 270), (13, 12.2, 180), (29, 16.6, 180), (18.3, 11.3, 0), (15.4, 32.6, 270), (32.4, 33.6, 180), (6.2, 18.2, 90), (12.4, 21, 0)):
    at("lamppost", V.lamppost, x, y, None, yaw, (6, 6, 300))
bench = V.bench
for x, y, yaw in ((11.9, 8.1, 180), (10.6, 10.9, 0), (14, 10.9, 0), (24.8, 13.7, 180), (27, 12.6, 270), (28, 32.6, 180), (32.8, 27.5, 0), (30.8, 26.7, 0)):
    at("bench", bench, x, y, None, yaw, (50, 17, 17))
at("kiosk1", lambda: V.kiosk(), 25.3, 11.45, 0, 0, (60, 44, 112)), at("kiosk2", lambda: V.kiosk("МОРОЖЕНОЕ", "yellow"), 29.3, 14.6, 0, 180, (60, 44, 112)), at("kiosk3", lambda: V.kiosk("КАССА", "red"), 32, 29.2, 128, 90, (60, 44, 112))
at("soda", lambda: A.fit("sk_soda", 260, 34, 34, 84, size=128, at=(-17, -17, 0)), 26.55, 14.6, 0, 90 + 180, (17, 17, 84)), at("soda", lambda: A.fit("sk_soda", 260, 34, 34, 84, size=128, at=(-17, -17, 0)), 9.3, 12.3, 0, 180, (17, 17, 84))
at("swings", lambda: A.thing("sk_swing", 700, 300), 12.7, 6.1, 0, 20), at("roundabout", lambda: A.thing("sk_carousel", 600, 130), 14.6, 5.9, 0, 0, (40, 40, 12)), at("dome", lambda: A.thing("sk_climbframe", 700, 130), 11, 6.9, 0, 0)
X, Y = w.P(11 * 128, 6.9 * 128)
for a in range(0, 360, 45):                                                                     # one can stand on the dome and climb it from any side
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, a, [(r_, j, z) for r_, z in ((60, 40), (66, 40), (40, 108), (46, 108)) for j in (-3, 3)])])
b_ = []
m.hull([(round(X + 70 * math.cos(a)), round(Y + 70 * math.sin(a)), z) for a in np.linspace(0, math.tau, 9)[:-1] for z in (0, 122)], "AAATRIGGER", b_)
m.ent("func_ladder", b_)
w.ghosthull([(round(X + 34 * math.cos(a)), round(Y + 34 * math.sin(a)), z) for a in np.linspace(0, math.tau, 9)[:-1] for z in (120, 128)])

# ------------------------------------------------------------ names on the houses, the way to the sites
import waysigns  # noqa: E402
wall("name_pool", lambda: V.letters("БАССЕЙН"), 11.6, 11, 90, 152, 250, 46), wall("name_shop", lambda: V.letters("ГАСТРОНОМ", 26), 36, 13, 90, 150, 250, 46), wall("name_school", lambda: V.letters("ШКОЛА № 3", 26, (60, 92, 116)), 21.4, 12.8, 90, 148, 200, 40)
wall("name_post", lambda: V.letters("ПОШТА", 28, (60, 92, 116)), 20, 35.375, 0, 128 + 140, 150, 40), wall("name_house", lambda: V.letters("ЭНЕРГЕТИК", 28), 29.5, 14, 90, 270, 210, 60)
POOL, FAIR, SCH, BUS = ("БАСЕЙН", "POOL", "A"), ("ПАРК", "FUNFAIR", "B"), ("ШКОЛА", "SCHOOL", ""), ("АВТОСТАНЦІЯ", "BUS STATION", "")
for x, y, deg, z, rows in ((29.9, 5.4, 60, 120, ((POOL, 180), (FAIR, 90))), (15, 7, 100, 110, ((POOL, 150),)), (26.2, 13.4, 90, 110, ((POOL, 180), (FAIR, 45))), (5.75, 19, 0, 110, ((POOL, 270),)), (31.6, 19.5, 0, 110, ((FAIR, 90),)), (36, 12, 0, 110, ((FAIR, 90), (POOL, 170))),
                           (16.6, 32, 180, 240, ((POOL, 270),)), (21.5, 32, 0, 240, ((FAIR, 0), (POOL, 250))), (5.4, 25, 180, 110, ((POOL, 270),)), (28, 27, 180, 240, ((POOL, 210),)), (14, 22, 270, 110, ((POOL, 250), (SCH, 0))), (27.6, 25.4, 90, 220, ((FAIR, 0),))):
    one = (x, y) in ((14, 22), (27.6, 25.4))
    for i, row in enumerate([rows] if one else [(r_,) for r_ in rows]):                                       # between two rows of windows there is room for one line: two arrows stand side by side
        o, dir_ = (i - (len(rows) - 1) / 2) * 92 * (not one), math.radians(deg)
        D_.sign(waysigns.make("pripyat"), x * 128 - math.sin(dir_) * o, y * 128 + math.cos(dir_) * o, deg, z if one else z + 28, [(*a, to) for a, to in row])

# ------------------------------------------------------------ every way in (finish.py): tiles for the public buildings, plain cast for the flats, painted wood inside, steel in the ducts
import finish  # noqa: E402
ST = finish.Style(V.cast((190, 184, 170)), F_.dyed("rough_wood", (168, 160, 138), 64, 128, keep=.12, contrast=.7), V.cast((150, 146, 138)))
STEEL_ = F_.dyed("rusty_painted_metal", (104, 100, 92), 64, 128, keep=.25, contrast=.7)
TILES = {"poolwall": (84, 122, 134), "brickW": (92, 116, 128), "shopwall": (134, 92, 66), "panelC": (134, 92, 66)}
TONE = {"panelA": (134, 131, 123), "baseA": (114, 112, 106), "panelB": (136, 134, 118), "panelC": (125, 128, 117), "baseC": (106, 110, 106), "brickW": (133, 131, 125), "poolwall": (133, 131, 125), "shopwall": (138, 136, 126)}
POSTED = [w.P(18.875 * 128, 6 * 128)]                                             # the entrance under the canopy on posts
import estate as E_  # noqa: E402


def deep(name, mesh):
    if name not in w.middle:
        w.middle[name] = w.simple[name] = mesh()
    return name, mesh


def frame(tex, L, h, level, out_, back):
    q, below, p, _, z0 = FI.here
    s, t = f"{L}x{h}{int(level)}", tex[0] if isinstance(tex, tuple) else tex
    if h < 40 or {"archway"} & {q, below} or L > 200 and h < 90:
        return False
    if h < 76:                                                                    # a window whose frame has gone
        tone = TONE.get(t, (133, 131, 125)) if out_ else (174, 170, 154)
        return f"hole{L}x{h}{tone[0]}{int(out_)}", lambda: V.casing(tone, w=L, h=h, open_=True, outdoors=out_)
    if t == "duct" or z0 < -20:
        return f"angle{s}", lambda: E_.castframe(ST, L, h, level, 6, wide=7, out=4, outdoors=False, pic=STEEL_)
    if out_ and h > 150:                                                          # the tall windows of the pool hall
        return f"tall{s}", lambda: V.casing(TONE[t], w=L, h=h, open_=True)
    if out_:
        tile = TILES.get(t)
        slab = 30 if L < 140 and h < 125 and not any(math.dist(p, o) < 90 for o in POSTED) else 0
        return deep(f"portal_{t if tile else 'flat'}{s}{slab}", lambda: V.portal(tile, L, h, level, slab))
    return f"wood{s}", lambda: finish.timberframe(ST, L, h, bool(level), 6, False)


FI = finish.Finish(w, D_, ST, join=True)
FI.mouths(stone=(), make=frame, raised=True)


# ------------------------------------------------------------ house fronts: roof edges, balconies, entrances
count = [0, 0, 0]
for x, y, r_ in ((20.5, 11, 64), (12, 10.5, 120), (12, 8.5, 120), (18.9, 6, 70), (28.5, 19, 60)):
    D_.taken.append((*w.P(x * 128, y * 128), r_, 0, 400))
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(46), key=lambda f: (f[0][0], f[0][1], f[2])):
    if not q_.open or q_.z0 < -20:
        continue
    L, yaw, mid = math.dist(a, b), math.degrees(math.atan2(n[1], n[0])) - 90, (a + b) / 2
    if hi == q_.z1 or q_.rank == 0 and lo == q_.z0:
        l_ = round(L / 8) * 8
        if hi == q_.z1:
            w.model(f"edge{l_}", lambda: V.parapet(l_), *mid, hi, yaw), count.__setitem__(0, count[0] + 1)
print("house fronts: %d roof edges" % count[0])
for x, y, deg, col, z in ((13, 5, 270, "teal", 0), (16.8, 5.2, 90, "red", 0), (23, 3, 270, "blue", 0), (28, 5, 90, "teal", 0), (9, 6, 180, "blue", 0), (6, 21, 0, "red", 0), (11, 23, 180, "teal", 0), (13, 32.5, 90, "blue", 128), (25, 32, 270, "teal", 128), (36, 8, 180, "red", 0), (30, 9, 0, "teal", 0), (8, 31.5, 90, "red", 128)):
    d_ = D_.clear(x * 128, y * 128, deg, z, 46, 118)
    wall("entry_" + col, lambda: V.doors(col), x, y, d_, z, 90, 120)
    if x not in (6, 9, 36, 30):
        wall("canopy", lambda: V.canopy(150, 70, False), x, y, d_, z, 90, 140)
wall("canopy2", lambda: V.canopy(170, 86), 18.875, 5, 90, 0, 90, 140)
for x in (16.9, 18.5, 20.1):
    wall("firegate" + str(int(x)), lambda: V.gate("red", text="01" if x == 18.5 else ""), x, 35, 90, 128, 170, 140)
wall("garage", lambda: V.gate("green"), 36, 7, 0, 0, 170, 140), wall("garage", lambda: V.gate("green"), 36, 9, 0, 0, 170, 140), wall("garage2", lambda: V.gate("blue"), 36, 10.6, 0, 0, 170, 140)

# ------------------------------------------------------------ windows and balconies. Every front of a house gets an order of its own: columns of windows that run through all floors and lie the same from both ends;
# they follow the real openings where there are some. A front with room for two columns or less stays a blank end wall. From further off than lod_near a window is a picture, two triangles
GLASS = {"panelA": "baseA", "panelB": "panelB", "panelC": "baseC", "brickW": "brickW", "baseA": "baseA", "baseC": "baseC"}          # wall: its ground floor
planes, tally = {}, [0, 0, 0]
for a, b, lo, hi, tex, q_, home, n in FI.pieces:
    if tex in GLASS and q_.open and q_.z0 > -20:
        t = np.array((-n[1], n[0]))
        planes.setdefault((round(float(n[0]), 3), round(float(n[1]), 3), round(float(a @ n))), []).append((*sorted((float(a @ t), float(b @ t))), lo, hi, tex, q_.z0))


def covered(row, c, z):
    """How many of the 80 units round c have wall behind them at the height z."""
    got, end = 0, c - 40
    for u0, u1, lo, hi, *_ in sorted(row):
        if lo <= z <= hi and u1 > end and u0 < c + 40:
            got, end = got + min(u1, c + 40) - max(u0, end), min(u1, c + 40)
    return got


for (nx, ny, d_), row in sorted(planes.items()):
    n, t = np.array((nx, ny)), np.array((-ny, nx))
    runs = []
    for u0, u1 in sorted(r_[:2] for r_ in row):
        if runs and u0 <= runs[-1][1] + 8:
            runs[-1][1] = max(runs[-1][1], u1)
        else:
            runs.append([u0, u1])
    for U0, U1 in runs:
        part = [r_ for r_ in row if r_[0] >= U0 - 1 and r_[1] <= U1 + 1]
        base, top_ = int(min(r_[5] for r_ in part) // 128) * 128, max(r_[3] for r_ in part)
        floors, r = range(base, int(top_) - 100, 128), random.Random(f"{nx}{ny}{d_}{round(U0)}")
        bays = [k * 128 + 64 for k in range(int(U0 // 128), int(U1 // 128) + 1) if k * 128 + 23 >= U0 and k * 128 + 105 <= U1]
        real = {i for i, u in enumerate(bays) for z in floors if covered(part, u, z + 76) < 30 and covered(part, u, z + 20) > 70 and covered(part, u, z + 118) > 70}
        N, even = len(bays), {i for i in range(len(bays)) if min(i, len(bays) - 1 - i) % 2 == 0}
        if N <= 2 and not real:
            tally[2] += 1
            continue
        order = sorted(even if real <= even else set(range(N)) - even if not real & even else range(N))
        M_, tall = len(order), top_ - base >= 384
        balc = [i for i in range(M_) if min(i, M_ - 1 - i) % 2 == 1] if tall else []
        colour, glazed, shut = r.choice(("blue", "green", "teal", "white", "yellow")), r.random() < .3, r.random() < .4
        for i, b_ in enumerate(order):
            p = n * d_ + t * bays[b_]
            for z in floors:
                own = [r_ for r_ in part if r_[2] <= z + 76 <= r_[3] and r_[0] <= bays[b_] <= r_[1]]
                if not own or covered(part, bays[b_], z + 76) < 79 or covered(part, bays[b_], z + 36) < 79 or not w.air((*(p + n * 7), z + 76)):
                    continue
                if w.ground(*(p + n * 12), near=z + 44)[0] > z + 20:                # a flight of steps rises here
                    continue
                free = lambda r_, z0, z1: not any(math.dist(p, o[:2]) < r_ + o[2] and z0 < o[4] and z1 > o[3] for o in D_.taken)  # noqa: E731
                tex = own[0][4]
                if free(40, z + 36, z + 116):
                    tone = TONE[GLASS[tex] if z < own[0][5] + 128 else tex]
                    kind = "boards" if shut and z == base else "curtain" if r.random() < .3 else "broken" if r.random() < .15 else "glass"
                    near = z < base + 256
                    name = f"window_{kind}{tone[0]}" if near else "window_" + kind
                    if name not in w.middle:
                        w.middle[name] = w.simple[name] = V.window(tone, kind, False)
                    w.model(name, lambda: V.window(tone, kind, near), float(p[0]), float(p[1]), z + 44, FI.yaw(n))
                    tally[0] += 1
                if i in balc and z > base and tex != "brickW" and free(62, z - 8, z + 118) and w.air((*(p + n * 44), z + 60)):
                    name = f"balc_{colour}{int(glazed)}" + "u" * (z >= base + 384)
                    if name not in w.middle:
                        w.middle[name] = w.simple[name] = V.balcony(colour, glazed=glazed, far=True)
                    w.model(name, lambda: V.balcony(colour, glazed=glazed, far=z >= base + 384), float(p[0]), float(p[1]), z, FI.yaw(n))
                    tally[1] += 1
print("windows: %d, balconies: %d, blank end walls: %d" % tuple(tally))
FI.rooms(names={q_.name for *_, tex, q_, home, n in FI.pieces if tex != "duct"}, beams=False, skirt=6)          # no skirting in the heating ducts

# ------------------------------------------------------------ flats
w.indoor = True
sofa = V.couch
tv = lambda: A.join(A.fit("ClassicNightstand_01", 160, 44, 30, 34, at=(-22, 0, 0), size=128), A.fit("Television_01", 260, 34, 24, 28, at=(-17, 3, 34), size=128))  # noqa: E731
cup = V.wallunit
carpet = lambda k: (lambda: A.fit("sk_carpet_" + "abcd"[k], 40, 112, None, 72, at=(-56, 0, 0), size=128))  # noqa: E731
table = lambda: A.fit("wooden_table_02", 200, 84, 50, 38, at=(-42, -25, 0), size=128)  # noqa: E731
chair = V.chair
bed_ = lambda: A.fit("vintage_day_bed", 500, 150, 62, 60, at=(-75, 0, 0), size=128)  # noqa: E731
wall("sofa", sofa, 21, 9, 270, 128, 150, 60, (75, 48, 24)), wall("tv", tv, 20.6, 8.55, 0, 128, 44, 60, (22, 30, 62)), wall("cup", cup, 20, 8.6, 180, 128, 138, 90, (69, 22, 92))
at("rugfloor", lambda: A.fit("sk_rug", 60, 170, 110, None, at=(-85, -55, 0), size=128), 21.1, 9.4, 128)
wall("stove", lambda: A.fit("electric_stove", 0, 44, 42, 58, at=(-22, 0, 0), size=128), 18, 9, 180, 128, 44, 60, (22, 42, 58)), wall("cup2", lambda: V.wallunit(("doors", "drawers")), 18.4, 9, 270, 128, 92, 90, (46, 22, 92)), at("table", table, 18.4, 10.2, 128, 0, (42, 25, 38)), at("chair", chair, 18, 9.75, 128, 200, (11, 11, 24))
wall("piano", lambda: A.fit("sk_piano", 700, 104, 40, 82, at=(-52, 0, 0), size=128, pick=5), 24.4, 9.4, 0, 128, 104, 82, (52, 40, 82)), wall("sofa", sofa, 23.95, 9, 270, 128, 150, 60, (75, 48, 24))
wall("bed", bed_, 24.6, 5.4, 180, 128, 150, 60, (75, 62, 26)), wall("cup", cup, 25.2, 6.5, 90 - 30, 128, 138, 90, (69, 22, 92)), wall("tv", tv, 24, 7, 90 + 20, 128, 44, 60, (22, 30, 62))
wall("sofa", sofa, 20, 9.5, 180, 0, 150, 60, (75, 48, 24)), at("table", table, 20.7, 8.4, 0, 90, (25, 42, 38))
wall("bed", bed_, 29, 23.5, 0, 128, 150, 60, (75, 62, 26)), wall("cup", cup, 28.7, 23.6, 270, 128, 138, 90, (69, 22, 92)), wall("tv", tv, 28.4, 23.7, 180, 128, 44, 60, (22, 30, 62))
wall("sofa", sofa, 29.6, 25.2, 0, 128, 150, 60, (75, 48, 24)), at("table", table, 27.75, 25.4, 128, 90, (25, 42, 38)), at("chair", chair, 28.2, 25, 128, 30, (11, 11, 24))
post = lambda: A.fit("drawer_cabinet", 0, 40, 26, 60, at=(-20, 0, 0), size=128)  # noqa: E731

locker = lambda: A.join(*[A.fit("painted_wooden_cabinet_02", 0, 44, 26, 92, size=128, at=(-88 + 44 * i, 0, 0)) for i in range(4)])  # noqa: E731
wall("carpetA", carpet(0), 24.6, 5.4, 180, 196, 112, 60), wall("carpetB", carpet(2), 29, 23.5, 0, 196, 112, 60), at("table", table, 24.6, 9.3, 128, 0, (42, 25, 38)), at("chair", chair, 24.1, 9.3, 128, 100, (11, 11, 24)), at("chair", chair, 24.9, 9.75, 128, 200, (11, 11, 24))
at("carpetF", lambda: A.fit("sk_rug", 60, 170, 110, None, at=(-85, -55, 0), size=128), 24.6, 6, 128, 90), at("carpetF", lambda: A.fit("sk_rug", 60, 170, 110, None, at=(-85, -55, 0), size=128), 28.6, 23.6, 128, 90)
wall("cup", cup, 27.95, 25.2, 270, 128, 138, 90, (69, 22, 92)), at("chairw", chair, 18.28, 6.8, 0, 270, (11, 11, 24))

# ------------------------------------------------------------ school
desk = lambda: A.thing("sk_schooldesk", 300, 66, tag="desk")  # noqa: E731
for x, y, z, yaw in ((22.8, 18.8, 0, 90), (22.8, 19.7, 0, 90), (23.9, 18.9, 0, 84), (24, 19.8, 0, 96), (25, 19.4, 0, 90), (23.4, 21.5, 0, 90), (24.3, 21.4, 0, 80), (19.2, 15, 128, 0), (19.4, 16.1, 128, 8), (20.6, 15.2, 128, 0), (23.9, 16.2, 128, 20), (22.9, 15.6, 128, 95)):
    at("desk", desk, x, y, z, yaw, (31, 20, 32) if yaw % 180 < 45 or yaw % 180 > 135 else (31, 20, 32))
wall("board1", lambda: V.blackboard(("26 апреля", "Классная работа", "а² + b² = c²")), 23.6, 19.2, 180, 40, 160, 70), wall("board2", lambda: V.blackboard(("Дежурные: Оля, Саша", "Закрыть окна!")), 20, 15.5, 180, 168, 160, 70)
at("masks", lambda: V.masks(9), 23.9, 15.55, 128, 0), at("masks", lambda: V.masks(9), 22.75, 16.35, 128, 140)
shelf = lambda: V.wallunit(("glass", "glass"), 50, 94, 28)  # noqa: E731
wall("shelf", shelf, 23.4, 21.4, 180, 128, 100, 94, (50, 28, 94)), [wall("bookcase", lambda: V.wallunit(("glass", "glass", "glass")), x_, 21.5, d_, 128, 138, 92, (69, 22, 92)) for x_, d_ in ((23.9, 270), (24.9, 270))], at("litter1", lambda: V.litter(1, 66), 23.3, 21.9, 128, 40)
wall("odesk", lambda: A.fit("metal_office_desk", 300, 96, 46, 40, at=(-48, 0, 0), size=128), 23.4, 19, 180, 128, 96, 40, (48, 46, 40)), wall("shelf", shelf, 24.8, 19.4, 0, 128, 100, 94, (50, 28, 94)), at("sofa2", sofa, 23.6, 19.95, 128, 180, (-75, 0, 0, 75, 48, 24))
canteen = lambda: A.fit("dining_table", 260, 130, 54, 38, at=(-65, -27, 0), size=128)  # noqa: E731
at("canteen", canteen, 24, 16, 0, 0, (65, 27, 38)), at("canteen", canteen, 25.1, 15.9, 0, 90, (27, 65, 38) if False else (65, 27, 38)), at("chair", chair, 24.4, 15.5, 0, 70, (11, 11, 24))
wall("locker", locker, 21.2, 17.4, 90, 0, 176, 92, (88, 28, 92)), wall("locker", locker, 24.4, 17.4, 270, 128, 176, 92, (88, 28, 92)), wall("locker", locker, 19.2, 17.4, 270, 128, 176, 92, (88, 28, 92))
wall("shelf", shelf, 25.4, 21.2, 90, 0, 100, 94, (50, 28, 94)), wall("shelf", shelf, 20.6, 15.6, 0, 128, 100, 94, (50, 28, 94)), at("table", table, 25.1, 21.2, 0, 90, (25, 42, 38)), wall("shelf", shelf, 25.2, 21.4, 270, 0, 100, 94, (50, 28, 94))
wall("hoop", V.hoop, 20, 20, 90, 150, 70, 44), at("gymbench", bench, 18.6, 20.6, 0, 270, (50, 17, 17)), at("gymbench", bench, 21.4, 19.9, 0, 75, (50, 17, 17)), crate(20.6, 20.6, 64, 0)
wall("radiator", V.radiator, 22, 15.3, 0, 8, 52, 40), wall("radiator", V.radiator, 19.4, 15.5, 270, 136, 52, 40), wall("radiator", V.radiator, 25, 21.4, 90, 8, 52, 40)
w.rungs(c_(20.75), c_(19), 270, 0, 128, 150, "boards")

# ------------------------------------------------------------ food shop and post office
shopshelf = V.rack
counter = lambda: A.join(*[A.fit("painted_wooden_cabinet", 0, 62, 34, 42, size=128, at=(-93 + 62 * i, -17, 0)) for i in range(3)])  # noqa: E731
at("shopshelf", shopshelf, 34.4, 16.3, 0, 90, (64, 20, 76)), at("shopshelf", shopshelf, 34.4, 17.6, 0, 90, (64, 20, 76)), at("counter", counter, 36, 17.9, 0, 0, (93, 17, 42)), at("cans", lambda: A.fit("russian_food_cans_01", 200, 50, 24, 12, at=(-25, -12, 0), size=128), 35.7, 17.9, 42, 10)
wall("soda2", lambda: A.fit("sk_soda", 260, 34, 34, 84, size=128, at=(-17, 0, 0)), 34, 15.6, 180, 0, 40, 84, (17, 34, 84))
boxes = lambda: A.join(A.fit("cardboard_box_01", 60, 44, 40, 34, at=(-40, -20, 0), size=128), A.fit("cardboard_box_01", 60, 40, 36, 30, at=(6, -14, 0), size=128, turn=90), A.fit("cardboard_box_01", 60, 38, 34, 28, at=(-30, -16, 34), size=128, turn=0))  # noqa: E731
at("boxes", boxes, 33.8, 19.7, 0, 0, (42, 22, 36)), at("boxes", boxes, 35.4, 21.3, 0, 200, (42, 22, 36)), crate(36.2, 19.1, 64, 0), at("handtruck", lambda: A.fit("hand_truck", 260, 30, 34, 64, at=(-15, 0, 0), size=128), 34.6, 21.5, 0, 180)
wall("odesk", lambda: A.fit("metal_office_desk", 300, 96, 46, 40, at=(-48, 0, 0), size=128), 34.6, 26, 180, 128, 96, 40, (48, 46, 40)), at("table", table, 35.2, 25.4, 128, 90, (25, 42, 38)), at("chair", chair, 35.5, 25.2, 128, 80, (11, 11, 24)), at("chair", chair, 34.9, 25.7, 128, 250, (11, 11, 24)), wall("cup", cup, 36, 25.4, 0, 128, 138, 90, (69, 22, 92)), wall("drawers", post, 35.8, 24.7, 0, 128, 40, 60, (20, 26, 60)), wall("shelf", shelf, 34.5, 25.4, 270, 128, 100, 94, (50, 28, 94))
at("counter", counter, 23.7, 35.6, 128, 90, (93, 17, 42)), wall("drawers", post, 24.2, 35.9, 90, 128, 40, 60, (20, 26, 60)), at("boxes", boxes, 26, 35.9, 128, 20, (42, 22, 36)), at("boxes", boxes, 27.2, 34.7, 128, 100, (42, 22, 36)), wall("shelf", shelf, 26.6, 35.2, 90, 128, 100, 94, (50, 28, 94))

# ------------------------------------------------------------ A: the pool
wall("tower", V.tower, 15.5, 17.375, 0, 0, 90, 100), D_.solid(c_(14.875), c_(17.375) - 42, 100, c_(16), c_(17.375) + 42, 108)
for y in (17.375 - .27, 17.375 + .27):
    D_.solid(c_(15.56) - 6, c_(y) - 6, 0, c_(15.56) + 6, c_(y) + 6, 100)
D_.freeladder(c_(15.7), c_(17.375) - 42, 0, 108, 270)
for y in (16.1, 16.75, 17.4, 18.05, 18.7):
    at("startblock", V.startblock, 9.82, y, 0, 270, (14, 14, 18))
wall("clock", V.clock, 12, 17, 90 + 11, 150, 60, 60) if False else wall("clock", V.clock, 12, 17, 90, 176, 60, 60)
for x in (12.2, 14.6):
    wall("buoy", lambda: A.fit("lifebuoy", 300, 40, 10, 40, at=(-20, 0, 0), size=128), x, 14.6, 270, 48, 40, 40)
at("poolbench", bench, 12.4, 14.2, 0, 0, (50, 17, 17)), at("poolbench", bench, 14.4, 14.2, 0, 0, (50, 17, 17)), at("poolbench", bench, 9.52, 19.65, 0, 180, (50, 17, 17)), at("poolbench", bench, 12, 14.15, 128, 0, (50, 17, 17)), at("poolbench", bench, 14, 14.15, 128, 0, (50, 17, 17))
crate(13.2, 18.2, 64, -144), crate(13.3, 16, 48, -144), crate(14.7, 15.9, 64, -144)
wall("locker", lambda: A.join(*[A.fit("painted_wooden_cabinet_02", 0, 44, 26, 92, size=128, at=(-88 + 44 * i, 0, 0)) for i in range(4)]), 7.95, 17, 270, 0, 176, 92, (88, 28, 92)), at("poolbench", bench, 8, 17.2, 0, 90, (50, 17, 17))
m.box(*w.P(c_(9), c_(14.98)), 128, *w.P(c_(16), c_(15)), 134, "concrete", m.detail)
bars = lambda L=128: A.join(*[(lambda q: (q.tube(V.use(q, "blue"), [(-L / 2, 0, z), (L / 2, 0, z)], 1.6, 4), q.tube("blue", [(-L / 2, 0, 0), (-L / 2, 0, 40)], 1.6, 4), q)[2])(V.Mesh()) for z in (22, 40)])  # noqa: E731
for k in range(7):                                                                               # rail of the stand, open at its west end to jump down
    if k != 1:
        at("standrail", bars, 9.5 + k, 14.97, 128, 0, (64, 2, 40))
grate = []
m.hull([(*w.P(c_(x), c_(y)), z) for x in (15.5, 15.56) for y in (16.75, 17.375) for z in (-144, -64)], "steelfloor", grate)
w.smash(grate, None, 2, 40)                                                                       # the inlet between filter room and pool: loud
boards = []
m.hull([(c_(x) - 2560, c_(y) - 2432, z) for x in (20.25, 20.75) for y in (10.89, 10.92) for z in (0, 100)], "boards", boards)
w.smash(boards, None, 1, 30), wall("boarded", lambda: V.boarded(70, 96), 20.5, 12, 270, 4, 70, 100)
at("rackp", lambda: V.rack(128, 76, 40, False, 3), 26.3, 34.9, 128, 90, (64, 20, 76)), at("rackp", lambda: V.rack(128, 76, 40, False, 3), 26.3, 35.95, 128, 90, (64, 20, 76)), at("table", table, 23, 34.7, 128, 0, (42, 25, 38))
for x, y, z, v, rgb in ((9.6, 17, 190, 260, None), (12.5, 17.4, 190, 240, None), (15.4, 18.6, 190, 260, None), (14.2, 17.3, 0, 120, None), ):
    fill(x, y, z, v)

# ------------------------------------------------------------ grey daylight in all rooms, from the middle of the air so that floor, walls and ceiling get the same; rubbish on the floors
r_ = random.Random(12)
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.wall == "duct" or a.name in ("hall", "archway", "garden steps0", "gap", "roof light a") or min(x1 - x0, y1 - y0) < 80:
        continue
    nx, ny = max(1, round((x1 - x0) / 210)), max(1, round((y1 - y0) / 210))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            z = w.ground(x, y, a.z0)[0] if a.base else a.z0
            w.light(round(x), round(y), round(z + (110 if a.z1 - a.z0 > 200 and not a.base else 58)), 270 if a.z1 - a.z0 > 200 and not a.base else 165, (216, 222, 222))

            if not a.base and a.z0 > -20 and r_.random() < .6 and min(x1 - x0, y1 - y0) > 170:
                k = r_.randrange(4)
                w.model(f"litter{k}", lambda: V.litter(k, 66, "paper" if k % 2 else "plaster"), x + r_.uniform(-26, 26), y + r_.uniform(-20, 20), a.z0, r_.randrange(360))

# ------------------------------------------------------------ ducts
LAMP = (226, 206, 150)
for x, y, z in ((25, 5.5, 20), (23, 6.5, -60), (21.7, 9, -60), (20.8, 11.6, -60), (19.8, 14.5, -60), (18.4, 16.6, -60), (16.7, 17.1, -50), (20, 18, -60), (21.6, 22, -60), (24, 25.2, -60), (26.6, 26.8, -60), (28.8, 28, -60), (29.25, 29.8, 0), (28.9, 31.8, 90), (22.2, 24.5, -60)):
    fill(x, y, z, 190, LAMP)
wall("tank1", lambda: A.fit("barrel_stove", 300, 44, 44, 80, at=(-22, 0, 0), size=128) if False else A.fit("Barrel_01", -12, 38, 38, 52, at=(-20, 0, 0), size=128), 16.4, 17.6, 90, -144, 44, 60, (20, 40, 56)), wall("power", lambda: A.fit("power_box_01", 260, 40, 14, 56, at=(-20, 0, 0), size=128), 16.8, 17, 270, -110, 44, 56)
at("jerry", lambda: A.fit("Barrel_01", -12, 36, 36, 48, at=(-18, -18, 0), size=128), 28.6, 32.1, 0, 0, (17, 17, 48)), crate(28.4, 31.15, 48, 0)
for (x0, y0), (x1, y1) in (((21.98, 7.7), (21.55, 9.8)), ((21.4, 10.3), (20.1, 12.8)), ((19.6, 16.6), (20.4, 19.6)), ((20.7, 20.4), (22.5, 23.5))):
    L = round(math.dist((x0, y0), (x1, y1)) * 128)
    a_ = math.degrees(math.atan2(y1 - y0, x1 - x0))
    s_ = math.radians(a_ + 90)
    at(f"pipe{L}", lambda: V.pipe(L), (x0 + x1) / 2 + math.cos(s_) * .27, (y0 + y1) / 2 + math.sin(s_) * .27, -66, a_)
w.indoor = False

# ------------------------------------------------------------ covered way from the pool stand to the school
add("wayside", "painted_plaster_wall", 128, 1.2, .8)
(xa, ya), (xb, yb) = w.P(c_(17), c_(14.125)), w.P(c_(18), c_(14.75))
for q in ((xa, ya - 8, 120, xb, yb + 8, 128), (xa, ya - 8, 232, xb, yb + 8, 242), (xa, ya - 8, 128, xb, ya, 164), (xa, yb, 128, xb, yb + 8, 164), *((x, y, 164, x + 6, y + 8, 232) for x in (xa + 40, xa + 84) for y in (ya - 8, yb))):
    m.box(*q, {"*": "concrete" if q[2] in (120, 232) else "wayside"}, m.detail)
at("shrub_dull30", lambda: V.shrub(30, "dull", 30), 17.5, 21.6, 0)

# ------------------------------------------------------------ B: the funfair
far("ferris", lambda: V.ferris(far=True))
at("ferris", V.ferris, 29.5, 29.6, 128, 0)
FX, FY = 29.5 * 128, 29.6 * 128
for sx in (-1, 1):                                                                               # legs, and the fitter's platform halfway up
    for sy in (-1, 1):
        X, Y = w.P(FX, FY)
        w.ghosthull([(round(X + sx * x + i), round(Y + sy * y + j), z) for x, y, z in ((70, 132, 128), (51, 66, 275), (44, 44, 324)) for i in (-5, 5) for j in (-5, 5)])
(X, Y) = w.P(FX, FY)
m.box(X + 34, Y - 64, 271, X + 78, Y + 64, 275, "steelfloor", m.detail)
D_.freeladder(FX + 78, FY, 128, 275, 0)
rail_ = lambda L=128: A.join(*[(lambda q: (q.tube(V.use(q, "steel"), P, 1.4, 4), q)[1])(V.Mesh()) for P in ([(-L / 2, 0, 18), (L / 2, 0, 18)], [(-L / 2, 0, 36), (L / 2, 0, 36)], [(-L / 2, 0, 0), (-L / 2, 0, 36)], [(L / 2, 0, 0), (L / 2, 0, 36)])])  # noqa: E731
at("fitrail", lambda: rail_(44), (FX + 56) / 128, (FY + 63) / 128, 275, 0), at("fitrail", lambda: rail_(44), (FX + 56) / 128, (FY - 63) / 128, 275, 0)
RX, RY = 34.25, 30.75
X, Y = w.P(RX * 128, RY * 128)
m.box(X - 256, Y - 192, 128, X + 256, Y + 192, 136, {"top": "steelfloor", "*": "concrete", "bottom": "NULL"}, m.detail)
at("rink", V.rink, RX, RY, 136, 0)
for x in np.linspace(-246, 246, 5):
    for y in (-182, 182):
        w.ghosthull([(round(X + x + i), round(Y + y + j), z) for i in (-4, 4) for j in (-4, 4) for z in (136, 286)])
for k, (x, y, yaw) in enumerate(((-150, -90, 20), (-96, 60, 250), (-20, -110, 100), (30, 96, 170), (96, -40, 310), (160, 90, 60), (170, -120, 200), (-190, 110, 330), (56, -130, 80))):
    col = ("red", "blue", "yellow", "teal")[k % 4]
    at("bumper_" + col, lambda: V.bumper(col), RX + x / 128, RY + y / 128, 132, yaw, (34, 24, 36))
crate(32.1, 32.6, 64), crate(36.2, 28.6, 64), crate(36.2, 29.2, 48), crate(33.6, 28.2, 64), crate(30.6, 31.7, 64)
rim_ = [(q0 * 128, q1 * 128, q2 * 128, q3 * 128) for q0, q1, q2, q3 in ((21.94, 24.2, 22, 24.93), (21.5, 24.19, 22, 24.25), (21.5, 24.875, 22, 24.93))] + [(x0 * 128, y0 * 128, x1 * 128, y1 * 128) for x0, y0, x1, y1 in ((29.06, 31.8, 29.125, 32.5), (29.75, 31.8, 29.81, 32.5))]
for x0, y0, x1, y1 in rim_:
    z = 0 if y0 < 3500 else 128
    m.box(*w.P(x0, y0), z, *w.P(x1, y1), z + 16, "concrete", m.detail)

at("transdoor", lambda: V.gate("green", 70, 104), 23.4, 24.75, 0, 270 + 270) if False else wall("transdoor", lambda: V.gate("green", 70, 104), 23.4, 23.5, 90, 0, 90, 116)

# ------------------------------------------------------------ yards
for x, y, s in ((27, 5, 64), (33.2, 1.6, 64), (33.2, 2.2, 48), (14.9, 8, 48), (10.6, 3.9, 64), (4.3, 11.4, 64), (6, 16, 48), (9.2, 25.2, 64), (9.8, 25.3, 48), (15.3, 22.8, 64), (30.6, 11.4, 64), (30.8, 15.8, 64), (31.4, 15.9, 48), (28.8, 20, 48), (35.2, 13.8, 64), (31.2, 22, 48), (15.2, 30, 64), (21.3, 33.4, 64), (24.2, 32.4, 48), (6.5, 32.3, 64), (11.6, 32.9, 48)):
    crate(x, y, s)
for x, y in ((17.4, 23.1), (24.7, 22.9), (24.6, 27), (19, 27.2)):
    at("hazard", V.hazard, x, y, None, 90 if x < 20 else 270)
for x, y in ((9, 18.4), (15.4, 13.2), (15.8, 18.6), (18.6, 14.6), (25, 20), (23.5, 19)):                 # ventilation on the roofs: cover
    crate(x, y, 64, 256)

# ------------------------------------------------------------ the garden: it costs a little health, and everybody hears who is in it. Along the school wall the ground is clean
zone = (*w.P(c_(17.6), c_(23.3)), -8, *w.P(c_(24.9), c_(27.3)), 90)
m.zone("trigger_hurt", zone, dmg=2, damagetype=262144)
for i, (x0, x1) in enumerate(((17.6, 21.2), (21.2, 24.9))):
    m.zone("trigger_multiple", (*w.P(c_(x0), c_(23.3)), -8, *w.P(c_(x1), c_(27.3)), 90), target=f"dosimeter{i}", wait=1)
    w.sound(f"dosimeter{i}", "ticks", (*w.P(c_((x0 + x1) / 2), c_(24.4)), 50), LARGE | 32, 8)

# ------------------------------------------------------------ sound: a few birds far away, drops in the ducts
import sitemarks as K  # noqa: E402
D_.site("A", K.poolmosaic, 0, 18, 106, 104)
D_.site("B", K.funfair, at=(*(np.array(w.P(RX * 128, RY * 128)) + (61, 184)), 0), z=200)        # what marks the two sites
w.marks = {}
w.sounds = {"birds": (bed(("4-223127-A-14", "4-187769-A-14", "4-182795-A-14", "3-181132-A-14"), 48, 9, 1200, (3, 7)), True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True), "ticks": (V.ticks(), False)}
for i, (wav, x, y, z, r_, v) in enumerate((("birds", 21, 25, 300, LARGE, 3), ("birds", 13, 6, 300, LARGE, 3), ("birds", 33, 32, 400, LARGE, 3), ("birds", 5, 30, 300, LARGE, 2), ("drip", 14, 17, -60, LARGE, 3), ("drip", 21.6, 9.5, -80, MEDIUM, 4), ("drip", 21.6, 22, -80, MEDIUM, 4))):
    w.sound(f"bed{i}", wav, (*w.P(c_(x), c_(y)), z), r_, v)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_misty_morning_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=1.0, haze=(204, 204, 198))
w.meta["lead"] = {"SCHOOL": "school hall", "BUS STATION": "T"}
