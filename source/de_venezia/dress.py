"""Everything that stands, floats, hangs and sounds in the town. Positions are in cells of 128 units, like in generate.py."""
import random
import shapely as _sh
import medina as M
import pirate as R_
import soviet as V
import venice as N
from medina import bed

rnd = random.Random(1500)
D_ = Dress(w, dict(well=88, well2=88, table=70, table2=70, sofa=82, couch=82, stall0=106, stall1=106, stall2=106, sign=60, workbench=60, bench=40, stove=90, cup=12, case=12, furnace=120, wood=46, counter=40, boxes=40))
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 260, 220, 640, 440
w.chop(300)
D_.frail = {"chair": (1, 15), "boxes": (1, 20), "sacks": (3, 20), "flour": (3, 20)}
w.loose = []                                                                          # small crates break
w.add("crate", M.pic("crate"), 1)
c_ = lambda v: v * 128  # noqa: E731


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def wall(name, mesh, x, y, deg, z, wide=40, tall=60, box=None, off=0):
    return D_.wall(name, mesh, x * 128, y * 128, deg, z, wide, tall, box, off)


def front(name, mesh, *p):
    """Wall piece that turns into a flat picture of itself in the distance."""
    if name not in FLAT:
        FLAT[name] = w.middle[name] = w.simple[name] = N.flat_view(mesh(), (128, 96) if name == "triple" else (64, 96))
    w.model(name, mesh, *p)


FLAT = {}


def crate(x, y, s=64, z=None):
    X, Y = w.P(x * 128, y * 128)
    w.crate(X, Y, s, s, w.ground(X, Y)[0] if z is None else z)


def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(c_(x0), c_(y0)), z0, *w.P(c_(x1), c_(y1)), z1, tex, m.detail if to is None else to)


# ------------------------------------------------------------ the water
w.add("!canal", R_.sea((46, 66, 54)), 1.5)
w.add("tarred", F_.dyed("old_planks_02", (58, 48, 42), 128, 128, contrast=1.1), .8)
S1 = 1152
_water = [a for a in w.areas2 if a.floor == "bed"]
for i in range(6):
    for j in range(6):
        x0, y0 = -3456 + i * S1, -3456 + j * S1
        if any(a.poly.intersects(_sh.box(x0, y0, x0 + S1, y0 + S1)) for a in _water):
            b = []
            m.box(x0, y0, SEA, x0 + S1, y0 + S1, WET, {"top": "!canal", "*": "NULL"}, b)
            w.water(b, amount=226, wave=0)

# ------------------------------------------------------------ bridges
BR = {}


def bridge(name, x0, y0, x1, y1, **kv):
    a, b = w.P(c_(x0), c_(y0)), w.P(c_(x1), c_(y1))
    N.bridge(w, *a, *b, **kv)
    BR[name] = (x0, y0, x1, y1)
    X, Y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    along = x1 - x0 >= y1 - y0
    q = (x1 - x0 if along else y1 - y0) * 64 + 96
    w.meta.setdefault("boards", []).append(((X - q, Y, 0), (X + q, Y, 0)) if along else ((X, Y - q, 0), (X, Y + q, 0)))


with w.drawn("bridges"):
    bridge("west", 9.1, 17, 10.3, 19.5), bridge("long", 16.4, 25, 17.6, 27.5), bridge("mid", 25.5, 17.15, 28, 18.35), bridge("east", 33.3, 14.5, 34.5, 17), bridge("south", 25.5, 7.6, 27.75, 8.7)
with w.drawn("small_bridges"):
    bridge("yard", 19.5, 27.65, 21.5, 28.85), bridge("north", 19.55, 35.05, 22.1, 36.15)

# ------------------------------------------------------------ boats and poles
gondola = lambda c=None: (lambda: N.gondola(400, c, seg=9))  # noqa: E731
import lofoten as LO  # noqa: E402
boat = LO.rowboat
for c in (None, 1):
    w.middle["gondola" + str(c or 0)] = w.simple["gondola" + str(c or 0)] = N.gondola(400, c, seg=5)
w.middle["rowboat"] = w.simple["rowboat"] = LO.rowboat(True)
for k_ in ("bookboat", "boat2"):
    w.middle[k_] = LO.rowboat(True)
w.middle["lantern"] = N.far_lantern()
HULL = ((-150, -20, 0, 150, 20, 24),)
for x, y, yaw, c in ((3.2, 17.4, 10, None), (3.4, 18.2, 190, 1), (12.6, 21.6, 90, 1), (22.5, 25.42, 0, None), (15.6, 27.08, 180, 1), (27.55, 20.4, 90, None), (39.2, 15.75, -14, None), (39.9, 13.8, -14, 1), (25.4, 3.6, 73, None), (20, 31.3, 90, 1), (21.1, 37.4, 74, None)):
    at("gondola" + str(c or 0), gondola(c), x, y, WET - 10, yaw, more=HULL)
for x, y, yaw in ((23.3, 27.15, 88), (35.4, 14.95, 88), (26, 13.7, 2), (12.85, 26.6, 6), (30.9, 10.95, 90), (12.2, 18.9, 95)):
    at("rowboat", boat, x, y, WET - 9, yaw, more=((-26, -84, 0, 26, 84, 22),))
for k, (x, y) in enumerate(((1.8, 17.8), (4.9, 17.75), (12.95, 20.2), (12.95, 23.2), (20.8, 25.15), (23.6, 25.3), (14, 26.85), (17.9, 26.85), (27.7, 19), (27.7, 22), (37.4, 16.45), (41, 15.55), (24.6, 1.5), (26.15, 6.2), (19.75, 29.7), (19.75, 33), (38.6, 14.6), (41.3, 13.7), (11.25, 23.4), (11.25, 27.3), (8.4, 19.2), (5.5, 17.25))):
    if not any(b[0] - .1 < x < b[2] + .1 and b[1] - .1 < y < b[3] + .1 for b in BR.values()):
        at("pole" + str(k % 3), lambda: N.pole(("red", "blue", "green")[k % 3], 182), x, y, SEA, rnd.randrange(360), (5, 5, 182))

# ------------------------------------------------------------ the barge on the slip: pull the winch and it is a bridge
hold = []
X0, Y0 = w.P(c_(7.1), c_(24.4))
st = [(0, 14), (50, 42), (110, 54), (290, 54), (350, 42), (400, 14)]
for (u0, h0), (u1, h1) in zip(st, st[1:]):
    lo0, lo1 = (14 if u0 == 0 else 0), (14 if u1 == 400 else 0)
    m.hull([(X0 + u, Y0 + s * h * k, z + 2) for u, h, lo in ((u0, h0, lo0), (u1, h1, lo1)) for s in (-1, 1) for k, z in ((.8, lo), (1, 24))], {"top": "planks", "*": "tarred"}, hold)
m.ent("func_door", hold, targetname="barge", angles=f"{math.degrees(math.atan2(42, 418)):.2f} 0 0", speed=90, wait=-1, lip=round(400 - math.hypot(418, 42)) - 2, dmg=0, spawnflags=0, movesnd=0, stopsnd=0)
w.meta["barge"] = (X0, Y0)
WX, WY = 6.65, 25.6


def winch():
    q = N.Mesh()
    k, i = N.use(q, "wood"), N.use(q, "iron")
    for s in (-1, 1):
        N.bar(q, k, s * 20 - 3, -14, 0, s * 20 + 3, -8, 44), N.bar(q, k, s * 20 - 3, 8, 0, s * 20 + 3, 14, 44), N.bar(q, k, s * 20 - 3, -14, 38, s * 20 + 3, 14, 44)
    q.tube(k, [(-18, 0, 34), (18, 0, 34)], 9, 8), q.tube(i, [(-30, 0, 34), (30, 0, 34)], 2, 5), q.tube(i, [(29, 0, 34), (29, 0, 52), (38, 0, 52)], 1.6, 4)
    return q


at("winch", winch, WX, WY, 0, 90, (30, 14, 40))
X, Y = w.P(c_(WX), c_(WY))
b = []
m.box(X - 12, Y - 16, 22, X + 12, Y + 16, 48, "NULL", b), m.ent("func_button", b, target="barge", wait=-1, speed=5, spawnflags=1)

# ------------------------------------------------------------ the way to the sites
import waysigns  # noqa: E402
SQ, VE, FO, TR = ("SQUERO", "GONDOLAS", "A"), ("VETRERIA", "GLASS", "B"), ("FORNO", "BAKERY", ""), ("CAMPO DEL POZZO", "", "")
for x, y, deg, z, rows in ((11.2, 5.5, 0, 110, ((SQ, 90), (VE, 0))), (16, 5.6, 45, 110, ((VE, 0), (TR, 90))), (24.6, 9, 90, 110, ((VE, 270),)), (18, 17, 90, 110, ((SQ, 120), (VE, 0))), (16.85, 23, 45, 110, ((SQ, 90),)), (34, 32, 200, 110, ((SQ, 180), (VE, 270))), (34, 24.4, 200, 110, ((VE, 270), (SQ, 180))),
                           (28.8, 28.6, 0, 110, ((SQ, 180), (VE, 270))), (35, 17.7, 90, 110, ((VE, 250),)), (24, 34.8, 100, 110, ((SQ, 180),)), (9, 35.4, 250, 110, ((SQ, 250),)), (28.6, 11.6, 0, 110, ((VE, 270),)), (8, 20.3, 90, 110, ((SQ, 150),)), (13, 28.2, 90, 110, ((SQ, 180), (VE, 0)))):
    D_.sign(waysigns.make("venezia"), c_(x), c_(y), deg, z, [(*a, to) for a, to in rows])

# ------------------------------------------------------------ house fronts
taken = D_.taken
count, doors_at = [0, 0, 0, 0], []
STY = {"rosso": ("green", "gothic"), "ocra": ("green", "square"), "rosa": ("brown", "gothic"), "giallo": ("brown", "round"), "crema": ("blue", "gothic"), "salvia": ("red", "square"), "mattone": ("brown", "round")}
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(46), key=lambda f: (f[0][0], f[0][1], f[2])):
    if not q_.open:
        continue
    L, yaw, mid = math.dist(a, b), math.degrees(math.atan2(n[1], n[0])) - 90, (a + b) / 2
    if hi == q_.z1:
        l_ = round(L / 8) * 8
        w.model(f"cornice{l_}", lambda: N.cornice(l_), *mid, hi, yaw), count.__setitem__(0, count[0] + 1)
    key = tex if tex in STY else tex[:-1]
    if key not in STY or L < 90 or hi - lo < 120:
        continue
    canal_ = q_.floor == "bed"
    r = random.Random(int(a[0] * 7 + a[1] * 3 + (0 if canal_ else 1)))
    slots = max(1, round(L / (138 if key != "mattone" else 210)))
    shut, kind = STY[key]
    base = max(0, q_.z0)
    near = min([math.dist(mid, p) for p in doors_at] + [9999])
    door_ = r.randrange(slots) if lo <= 0 and not canal_ and L > 110 and near > 520 and key != "mattone" else -1
    big = r.randrange(slots) if L > 230 and r.random() < .5 and hi - base > 330 else -1
    free = lambda p, half, z0, z1: not any(math.dist(p, t[:2]) < half + t[2] + 6 and z0 < t[4] and z1 > t[3] for t in taken)  # noqa: E731
    for i in range(slots):
        p = a + (b - a) * (i + .5) / slots
        if i == door_ and free(p, 40, 0, 126):
            col = r.choice(("green", "brown", "brown", "blue", "red"))
            front("door_" + col, lambda: N.door(col), *p, lo if lo > -20 else 0, yaw)
            taken.append((*p, 44, 0, 130)), doors_at.append(tuple(p)), count.__setitem__(1, count[1] + 1)
        for fl, z in enumerate((base + 44, base + 184, base + 324, base + 452)):
            if z < lo + 6 or z + 104 > hi - 24 or fl == 0 and (r.random() < .62) or r.random() < .34:
                continue
            if fl == 1 and i == big and free(p, 80, z - 30, z + 100):
                front("triple", N.triple_lite, *p, z - 8, yaw)
                taken.append((*p, 80, z - 30, z + 100)), count.__setitem__(3, count[3] + 1)
                continue
            if not free(p, 36, z - 8, z + 84):
                continue
            look, fl_ = r.choice((0, 1, 1, 2)), r.random() < .12 and fl > 0
            kind_ = kind if fl == 1 else "square"
            s_ = None if kind_ != "square" and fl == 1 else shut
            full = lambda: N.window(kind_, s_, 40, 72 if kind_ == "square" else 88, look, fl_)  # noqa: E731
            front(f"win_{kind_}{s_}{look}{int(fl_)}{int(fl > 0)}", full if fl == 0 or fl_ else lambda: N.upper(full(), 40, 72), *p, z, yaw)
            taken.append((*p, 36, z - 8, z + 90)), count.__setitem__(2, count[2] + 1)
print("house fronts: %d cornices, %d doors, %d windows, %d balconies" % tuple(count))

# ------------------------------------------------------------ squares: the well, market, cafe chairs without a cafe
at("well", lambda: A.thing("sk_vwell", 600, 112), 17.6, 16.6, 0, 0, (50, 50, 24), more=((-34, -34, 24, 34, 34, 62),))
at("well2", lambda: A.thing("sk_vwell", 600, 112), 9, 14.2, 0, 20, (50, 50, 24), more=((-34, -34, 24, 34, 34, 62),)), at("well2", lambda: A.thing("sk_vwell", 600, 112), 8.2, 35.2, 0, 50, (50, 50, 24), more=((-34, -34, 24, 34, 34, 62),))
for k, (x, y, yaw) in enumerate(((34.6, 24.7, 0), (36.4, 23.3, 180), (38.3, 24.9, 0))):
    at(f"stall{k}", lambda: M.stall(120, 54, ("band_red+sand", "band_indigo+white", "band_green+sand")[k], k + 3), x, y, 0, yaw, more=((-60, 4, 0, 60, 54, 40),))
flour = lambda: M.goods(5, 2)  # noqa: E731
for x, y, yaw in ((33.4, 24.9, 10), (37.4, 23, 80), (39, 23.4, 200)):
    at("flour", flour, x, y, 0, yaw, (25, 14, 30))
for x, y, deg in ((5, 6, 90), (11, 10, 180), (16, 6, 100), (16.1, 10, 0), (22, 7.2, 100), (17, 15, 0), (16.8, 21, 180), (8, 14, 270), (8, 20.4, 90), (6.4, 32, 180), (8, 35, 90), (15, 35.6, 90), (24, 34.6, 0), (28, 34, 90), (34, 32, 90), (34.8, 28, 0), (36, 24, 90), (36.8, 20, 0), (34, 17.8, 90), (31, 13.8, 270), (41.4, 10, 180), (41, 6, 0), (14, 28.3, 90), (22, 24.2, 270), (24.8, 21, 180), (28.8, 24, 0), (28.6, 5, 0), (24.7, 9, 180)):
    d_ = D_.clear(c_(x), c_(y), deg, 150, 12, 40)
    X, Y, _, n_ = wall("lantern", lambda: M.lantern(), x, y, d_, 176, 26, 12)
    w.light(round(X + n_[0] * 44), round(Y + n_[1] * 44), 146, 80, (255, 200, 130))
bench = V.bench
for x, y, yaw in ((15.2, 19.1, 180), (19.6, 14.6, 0), (6.4, 13.4, 0), (15.4, 4.4, 10), (23.2, 32.9, 0), (32.1, 33.6, 270), (9.6, 36.4, 175)):
    at("bench", bench, x, y, None, yaw, (50, 17, 17))
for x, y, s in ((6.8, 3.6, 64), (6.8, 4.15, 48), (3, 7.6, 64), (12, 13.3, 64), (17.9, 6.7, 64), (14.5, 15.2, 64), (20.4, 17.9, 64), (20.45, 18.4, 48), (19.75, 23.8, 48), (9.6, 29.4, 64), (4.6, 23.5, 64), (5.15, 23.5, 48), (10.4, 26.4, 64), (6, 36.5, 64), (10.6, 33.6, 48), (25.2, 36, 64), (22.1, 34.2, 48), (32, 30.2, 64),
                (36.4, 34.2, 64), (35.8, 34.3, 48), (39.4, 25.5, 64), (32.5, 22.3, 64), (29.1, 25.6, 48), (28.4, 4.9, 48), (42, 7.9, 64), (39.8, 8, 64), (40.3, 8.1, 48), (24.4, 11.9, 64), (41.8, 12.0, 48), (18.4, 28.7, 48), (33.2, 34.6, 48), (2.6, 20.0, 64), (2.2, 15.7, 48)):
    crate(x, y, s)

# ------------------------------------------------------------ cloth over the calli
def over(name, mesh, x, y, z, yaw):
    p, q = w.wall_at(c_(x), c_(y), z, yaw, 260), w.wall_at(c_(x), c_(y), z, yaw + 180, 260)
    if not p or not q or math.dist(p[:2], q[:2]) > 330:
        print(f"WARNING, nothing to tie {name} to at {(x, y, z)} yaw {yaw}")
        return
    L = round(math.dist(p[:2], q[:2]))
    w.model(f"{name}{L}", lambda: mesh(L), (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z, math.degrees(math.atan2(p[1] - q[1], p[0] - q[0])))


for x, y, z, yaw, k in ((11.5, 8.4, 230, 0, 1), (16.1, 9.4, 260, 0, 2), (21.2, 6.6, 240, 90, 3), (16.6, 20.6, 300, 0, 4), (7.1, 31.2, 300, 0, 5), (13.6, 35.7, 250, 90, 6), (28.4, 33.9, 240, 80, 7), (34.8, 28.4, 230, 0, 8), (36.7, 20, 250, 0, 9), (41.3, 10, 240, 0, 1)):
    over(f"wash{k}", lambda L: M.washing(L, k), x, y, z, yaw)

# ------------------------------------------------------------ inside
w.indoor = True
table = lambda: A.fit("wooden_table_02", 200, 84, 50, 38, at=(-42, -25, 0), size=128)  # noqa: E731
chair = V.chair
bed_ = lambda: A.fit("vintage_day_bed", 500, 150, 62, 60, at=(-75, 0, 0), size=128)  # noqa: E731
case = lambda: V.wallunit(("glass", "glass", "glass"))  # noqa: E731
cup = V.wallunit
rug = lambda: A.fit("sk_rug", 60, 170, 110, None, at=(-85, -55, 0), size=128)  # noqa: E731
stove = lambda: A.fit("sk_smallfurnace", 260, 34, 34, 104, at=(-17, 0, 0), size=128)  # noqa: E731
sofa = V.couch
boxes = lambda: A.join(A.fit("cardboard_box_01", 60, 44, 40, 34, at=(-40, -20, 0), size=128), A.fit("cardboard_box_01", 60, 40, 36, 30, at=(6, -14, 0), size=128, turn=90))  # noqa: E731
books = lambda: V.litter(2, 40, "paper")  # noqa: E731


w.middle["glass"] = w.simple["glass"] = N.shelf(n=3)


def put(kind, x, y, deg, z):
    """Furniture against the wall that lies towards deg."""
    f, wide, tall, bx = {"case": (case, 138, 92, (69, 22, 92)), "cup": (cup, 138, 92, (69, 22, 92)), "bed": (bed_, 150, 60, (75, 62, 26)), "sofa": (sofa, 150, 60, (75, 48, 24)), "stove": (stove, 34, 104, (17, 34, 60)), "glass": (lambda: N.shelf(), 120, 84, (60, 22, 84))}[kind]
    for turn_ in (0, 90, -90, 180):
        try:
            return wall(kind, f, x, y, D_.clear(c_(x), c_(y), deg + turn_, z, wide / 2, tall, 500), z, wide, tall, bx)
        except SystemExit:
            continue
    print("WARNING, no wall for", kind, "at", (x, y, z))


# bookshop that has given up fighting the tide: the shelves stand on a wet floor, an old boat is full of books
put("case", 19.6, 22, 90, -16), put("case", 20, 21.4, 270, -16), put("case", 19, 21.8, 180 - 80, -16), at("bookboat", boat, 21.4, 21.75, -14, 80, None, more=((-30, -88, 0, 30, 88, 30),)), at("table", table, 19, 20.6, -16, 0, (42, 25, 38)), at("litterb", books, 21.3, 21.75, 4, 40)
put("case", 22.4, 22, 0, -16), put("cup", 20, 22, 270, UP), put("sofa", 19.4, 22.2, 180, UP), at("rugfloor", rug, 20.6, 22.2, UP), at("table", table, 21.6, 22.6, UP, 0, (42, 25, 38)), at("chair", chair, 21.6, 22.05, UP, 80, (11, 11, 24)), put("stove", 22.2, 22.4, 270, UP)
put("sofa", 14.6, 21.4, 270, UP), put("cup", 15, 22.3, 0, UP), at("table", table, 14.3, 21.8, UP, 90, (42, 25, 38)), at("chair", chair, 14.85, 21.9, UP, 170, (11, 11, 24))
# houses of the south
put("stove", 14, 9.8, 270, 0), put("cup", 14, 9.8, 90, 0), at("table", table, 14, 9.55, 0, 90, (42, 25, 38)), at("chair", chair, 14.55, 9.8, 0, 190, (11, 11, 24)), put("sofa", 14.4, 12, 270, UP), at("rugfloor", rug, 14.4, 12.4, UP, 90), put("cup", 14.4, 12.4, 180, UP)
for x, y, d_ in ((18.2, 12, 270), (20, 12, 270), (19, 12, 180), (20, 12.2, 0)):
    put("case", x, y, d_, UP)
at("table", table, 19, 12.2, UP, 0, (42, 25, 38)), at("chair", chair, 19.1, 11.7, UP, 90, (11, 11, 24)), at("rugfloor", rug, 19, 12.1, UP), at("table2", table, 20.2, 10.9, UP, 90, (42, 25, 38))
# bakery
at("counter", lambda: A.fit("painted_wooden_cabinet", 0, 96, 34, 42, size=128, at=(-48, -17, 0)), 30.3, 22.2, 0, 0, (48, 17, 42))
put("stove", 30.3, 20.4, 180, 0), at("sacks", lambda: M.bales(0), 30.2, 23.35, 0, 180, (30, 20, 30))
put("bed", 30.3, 22, 180, UP), put("cup", 30.3, 20.4, 0, UP), at("table", table, 30.35, 23.4, UP, 0, (42, 25, 38))
# net house, weaver, captain
at("boat2", boat, 17.9, 30.7, 0, 90, more=((-28, -88, 0, 28, 88, 34),)), crate(18.8, 29.7, 48, 0), at("boxes", boxes, 14.6, 33, 0, 90, (42, 22, 36)), at("table", table, 16.6, 33.5, 0, 0, (42, 25, 38)), put("cup", 17, 33.5, 0, 0), crate(14.5, 34.3, 64, 0)
at("bales", lambda: M.bales(1), 14.7, 33.6, UP, 90, (30, 40, 40)), at("loom", M.loom, 16.6, 33.5, UP, 0, (44, 30, 60)), put("cup", 18, 33.6, 0, UP), at("rugfloor", rug, 17.9, 30.9, UP, 90), put("sofa", 18.4, 30, 270 - 45, UP)
put("cup", 23.4, 31, 90, UP), put("bed", 24, 30.6, 270, UP), at("table", table, 23.6, 30.4, UP, 0, (42, 25, 38)), at("chair", chair, 23.6, 30.8, UP, 270, (11, 11, 24)), at("rugfloor", rug, 23.4, 30.7, UP)
# A: a gondola on trestles in the shed, planks, the new one in the yard
at("bare", lambda: N.gondola(380, bare=True), 5.6, 27.9, 30, 95, more=((-140, -20, -30, 140, 20, 24),)), [at("trestle", N.trestle, 5.6 + k * .1, 27.9 + s * 1, 0, 95 - 90, (30, 6, 30)) for k, s in ((-1, .9), (1, -.9))]
at("bareup", lambda: N.gondola(380, 1), 8.6, 28.4, 26, 172, more=((-150, -20, -26, 150, 20, 24),)), [at("trestle", N.trestle, 8.6 + s * .9, 28.4 - s * .12, 0, 82, (30, 6, 30)) for s in (-1, 1)]
at("wood", lambda: V.rack(128, 76, 40, True, 3), 1.35, 24.2, 0, 90, (64, 20, 76)), crate(3.3, 23.6, 64, 0), crate(3.35, 29.4, 48, 0), at("boxes", boxes, 2.8, 25.8, 0, 80, (42, 22, 36)), crate(3.3, 28.0, 64, UP), at("bales", lambda: M.bales(1), 1.7, 31.7, UP, 0, (30, 40, 40)), crate(3.2, 31.9, 48, UP)

# ------------------------------------------------------------ B: the furnaces
for k, (x, y, yaw) in enumerate(((33.1, 7.9, 300), (36.9, 7.9, 240), (35, 3.75, 0))):
    X, Y = at("furnace", N.furnace, x, y, 0, yaw, more=((-46, -58, 0, 46, 58, 100), (-60, -34, 0, 60, 34, 90)))
    a_ = math.radians(yaw + 90)
    w.light(round(X + 92 * math.cos(a_)), round(Y + 92 * math.sin(a_)), 52, 190, (255, 146, 62))
for x, y, yaw in ((33.4, 5.6, 0), (36.8, 5.5, 90), (35.2, 6.0, 0)):
    at("workbench", N.bench, x, y, 0, yaw, (55, 22, 38))
for x, y, d_ in ((32, 8.4, 180), (38, 8.6, 0), (38, 5.6, 0), (32, 4, 180), (37.6, 4, 270)):
    put("glass", x, y, d_, 0)
crate(31.4, 9.6, 64, 0), crate(38.5, 9.5, 64, 0), crate(31.4, 9.1, 48, 0), crate(34.6, 9.1, 48, 0)
B(39.25, 3.03, 0, 39.76, 4.75, UP, "stone"), B(37, 3, UP - 10, 39, 5.4, UP, "planks"), [B(37.03, y, 0, 37.13, y + .1, UP - 10, "beams") for y in (5.25,)]                # gallery on the coal side
for x, y in ((40.4, 4.3), (41.9, 5.6)):
    at("coal", lambda: M.bales(2), x, y, 0, 30, (30, 30, 34))

# daylight and lamps in the rooms
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.name in ("gap", "sky light") or min(x1 - x0, y1 - y0) < 70:
        continue
    nx, ny = max(1, round((x1 - x0) / 220)), max(1, round((y1 - y0) / 220))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            z = w.ground(x, y, a.z0)[0] if a.base else a.z0
            z = max(z, WET)
            hall = a.name == "glass hall"
            w.light(round(x), round(y), round(z + (190 if hall else 64)), 230 if hall else 150, (255, 214, 164) if not a.floor == "bed" else (190, 214, 206))
w.indoor = False

# ------------------------------------------------------------ roofs far above: chimneys
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(150), key=lambda f: (f[0][0], f[0][1], f[2])):
    if q_.open and hi == q_.z1 and random.Random(int(a[0] + a[1] * 5)).random() < .4:
        p = (a + b) / 2 - n * 40
        w.model("chimney", N.chimney, *p, hi - 8)

# ------------------------------------------------------------ sound: a few birds, water against the stones
import sitemarks as K  # noqa: E402
D_.site("A", K.mooringposts, 90, 0, 112, 150)
D_.site("B", K.roundel, 180, 76, 102, 102)        # what marks the two sites
w.marks = {}
w.meta["lead"] = {"BAKERY": "bakery", "": "campo del pozzo"}
w.sounds = {"birds": (bed(("4-223127-A-14", "4-187769-A-14", "4-182795-A-14"), 48, 5, 1200, (4, 8)), True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True)}
for i, (wav, x, y, z, r_, v) in enumerate((("birds", 17, 17, 300, LARGE, 3), ("birds", 6, 6, 300, LARGE, 3), ("birds", 35, 25, 400, LARGE, 3), ("birds", 8, 34, 300, LARGE, 2), ("drip", 31, 11.6, -20, MEDIUM, 3), ("drip", 20.5, 21.6, 20, MEDIUM, 2))):
    w.sound(f"bed{i}", wav, (*w.P(c_(x), c_(y)), z), r_, v)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=1.0, haze=(222, 220, 214))
