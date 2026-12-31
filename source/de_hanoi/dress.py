"""Everything that stands, hangs, rolls and sounds in the town. Positions are in cells of 128 units, like in generate.py."""
import random
import hanoi as H
import medina as M
import soviet as V
import venice as N
from gadgets import EVERYWHERE, Gadgets, LARGE, MEDIUM
from medina import bed

rnd = random.Random(1945)
D_, G = Dress(w, dict(sign=60, lantern=34, lowtable0=34, lowtable1=34, lowtable2=34, table=70, tyres=70, signal=20, wallrack=110, rack=108, cart=400, stall0=140, stall1=140, stall2=140, sofa=90)), Gadgets(m, w.name)
D_.frail = {"barrel": (2, 60), "boxes": (1, 20), "plant": (4, 10), "rice": (4, 20)}
w.lod_near, w.lod_inner, w.lod_rooms, w.lod_far, w.sector_size = 150, 150, 360, 800, 340
w.loose = []                                                                          # small crates break
w.add("crate", M.pic("crate"), 1)
c_ = lambda v: v * 128  # noqa: E731


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def wall(name, mesh, x, y, deg, z, wide=40, tall=60, box=None, off=0):
    return D_.wall(name, mesh, x * 128, y * 128, deg, z, wide, tall, box, off)


def crate(x, y, s=64, z=None):
    X, Y = w.P(x * 128, y * 128)
    w.crate(X, Y, s, s, w.ground(X, Y)[0] if z is None else z)


def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(c_(x0), c_(y0)), z0, *w.P(c_(x1), c_(y1)), z1, tex, m.detail if to is None else to)


# ------------------------------------------------------------ the track. A person who is pushed along by the train is stopped by the next sleeper, and that is that
MID = 20.5
Y0, Y1 = w.P(0, 5.4 * 128)[1], w.P(0, 33 * 128)[1]
XT = w.P(MID * 128, 0)[0]
w.middle["track"], w.simple["track"] = H.track(256, step=64), H.track(256, step=128)
for i in range(13):
    w.model("track", lambda: H.track(256), XT, Y0 + 60 + i * 256, 0, 0)
for y in range(int(Y0) + 40, int(Y1) - 8, 64):
    w.ghost(XT - 43, y, 0, XT + 43, y + 12, 3)
for y, z in ((5.4, 0), (32.95, 0)):                                                                   # the tunnels go on in the dark
    B(19.4, y, 0, 21.6, y + .05, 156, "dark")

for y in range(int(Y0) + 256, int(Y1) - 100, 256):                                                        # the open street is one long cell for the engine, and whoever stands in it would get everything along it
    m.box(XT - 200, y, 0, XT + 200, y + 8, 420, {"south": "HINT", "*": "SKIP"}, m.world)                  # in full detail: cut it into short ones
# ------------------------------------------------------------ the train: an engine and three coaches on their way through, and back again a minute later
RUN, SPEED, TOP = 0, 400, 156
cars = [("engine", H.engine, 590), ("coach", H.coach, 342), ("coach", H.coach, 342), ("coach", H.coach, 342)]
LONG = sum(c[2] + 8 for c in cars)
START, END = Y1 + 8, Y0 - 8 - LONG                                                                  # where its southern end stands at both ends of the journey
w.meta["train"] = (XT, START, END, LONG, SPEED)


def rolls(i, half, z, brushes=None, **kv):
    """One part of the train; the paths of all parts have the same length, so they never come apart."""
    for k, (a, b) in enumerate(((START, f"rail{i}b"), (END, f"rail{i}a"))):
        m.ent("path_corner", targetname=f"rail{i}{'ab'[k]}", target=b, origin=(XT, round(a + half), z), spawnflags=1, speed=SPEED)
    m.ent("func_train", *([brushes] if brushes else []), targetname="train", target=f"rail{i}a", speed=SPEED, dmg=400 if brushes else 0, spawnflags=0 if brushes else 8, **kv)


b = []
m.box(XT - 58, START, 4, XT + 58, START + LONG, TOP - 4, "NULL", b)
rolls(0, LONG / 2, TOP / 2, b)
y = 0
for i, (n, mesh, L) in enumerate(cars):
    if not i or cars[i - 1][0] != n:
        w.model(n + "_s", lambda: H.centred(mesh()), XT, w.P(0, 18 * 128)[1], -200, 0, targetname="nobody")                    # writes and loads the model
    rolls(i + 1, y + L / 2 + 4, TOP / 2 + (4 if i else 6), model=f"models/{w.name}/{n}_s.mdl")
    y += L + 8
for y0, y1 in ((START + 270, START + LONG - 100), (END + 270, END + LONG - 100)):                       # the far ends of the journey lie outside the town: a sealed pipe round them, or the compiler takes them for leaks
    for x0, z0, x1, z1 in ((-16, 62, -8, 94), (8, 62, 16, 94), (-8, 62, 8, 70), (-8, 86, 8, 94)):
        m.box(XT + x0, y0, z0, XT + x1, y1, z1, "dark", m.world)
    for y in (y0, y1 - 8):
        m.box(XT - 8, y, 70, XT + 8, y + 8, 86, "dark", m.world)
glow_ = []
from PIL import Image as _I
w.add("lampred", _I.new("RGB", (16, 16), (255, 58, 34)), 1)
for k, (x, y) in enumerate(((19.25, 13.95), (21.75, 15.75), (19.25, 20.2), (21.75, 23.8), (19.25, 27.2), (21.75, 9.6), (19.2, 8.3), (21.8, 29.75))):
    at("signal", H.signal, x, y, 0, 0, (4, 4, 118))
    X, Y = w.P(c_(x), c_(y))
    for u in (-8.5, 8.5):
        for v0, v1 in ((4, 6), (-5, -3)):
            m.hull([(X + u + 6 * a, Y + v, 101 + 6 * b_) for a, b_ in ((1, .4), (.4, 1), (-.4, 1), (-1, .4), (-1, -.4), (-.4, -1), (.4, -1), (1, -.4)) for v in (v0, v1)], "lampred", glow_)
m.ent("func_illusionary", glow_, targetname="lamps", rendermode=2, renderamt=0)                       # brushes in this mode are drawn without shade: they really glow
for n_, a_ in (("lamps_on", 255), ("lamps_off", 0)):
    m.ent("env_render", targetname=n_, target="lamps", origin=m.nowhere, rendermode=2, renderamt=a_, rendercolor="0 0 0", renderfx=0)
b = []
E_ = HALF - 64
for x0, y0, x1, y1 in ((-E_, -E_, E_, 1000), (-E_, 1480, E_, E_), (-E_, 1000, -800, 1480), (-128, 1000, E_, 1480)):      # not in the goods yard, where a team starts
    m.box(x0, y0, -260, x1, y1, 150, "AAATRIGGER", b)
m.ent("trigger_multiple", b, target="clock", wait=60)
G.plan("clock", rumble=15, lamps_on=15, train=21, lamps_off=37.5)
w.sounds = {"train": (H.rumble(), False)}
for y in (7, 19, 31):
    w.sound("rumble", "train", (XT, w.P(0, y * 128)[1], 60), LARGE | 32, 8)

# ------------------------------------------------------------ the footbridge, balconies
P_ = [w.P(c_(x), c_(y)) for x, y in ((18.98, 16.45), (22.02, 18.55), (22.02, 19.35), (18.98, 17.25))]
m.hull([(*p, z) for p in P_ for z in (R1 - 10, R1)], "steel", m.detail)
for p, q_ in ((P_[0], P_[1]), (P_[3], P_[2])):
    L = math.dist(p, q_)
    yaw = math.degrees(math.atan2(q_[1] - p[1], q_[0] - p[0]))
    w.model("bridgerail", lambda: H.railing(L), (p[0] + q_[0]) / 2, (p[1] + q_[1]) / 2, R1, yaw)
    n_ = np.array((p[1] - q_[1], q_[0] - p[0])) / L * 2
    w.ghosthull([(*(np.array(e) + n_ * s).round(), z) for e in (p, q_) for s in (-1, 1) for z in (R1, R1 + 40)])
w.meta["boards"] = [((*w.P(c_(18.6), c_(16.85)), R1), (*w.P(c_(22.4), c_(18.95)), R1))]
for x, y, yaw, gap in ((19, 9.55, 270, True), (19, 23.55, 270, False), (22, 13.05, 90, False), (22, 27.55, 90, True)):
    e = 0 if gap else 64
    at("balconygap" if gap else "balcony", lambda: H.balcony(gap=gap), x, y, R1, yaw, more=((-64, 0, -8, 64, 44, 0), (-64, 40, 0, e, 44, 38), (-64, 0, 0, -60, 44, 38), (60, 0, 0, 64, 44, 38)))
    D_.taken.append((*w.P(c_(x), c_(y)), 66, R1 - 14, R1 + 110))

# ------------------------------------------------------------ every way in, every window: moulded plaster in the tone of the house, dark wood on the inside, steel at the workshop and the market (finish.py)
import finish  # noqa: E402
TONE = {k: H.stucco(v[1]) for k, v in WASH.items()}
STY = {"yellow": ("green", "roll"), "ochre": ("teal", "wood"), "mint": ("brown", "wood"), "azure": ("blue", "roll"), "rose": ("green", "wood"), "grey": ("grey", "roll")}
tone = lambda t: t if t in TONE else t[:-1] if t[:-1] in TONE else "grey"  # noqa: E731
FI = finish.Finish(w, D_, finish.Style(F_.surface("concrete_wall_006", 128, 128, .8), F_.dyed("rough_wood", (92, 62, 42), 64, 128, keep=.2, contrast=.7), F_.surface("clay_roof_tiles", 256, 256, 1.1, (1.05, .92, .84), .8), slope=.5, out=12))


def frame(tex, L, h, level, out_, back):
    q, below, p, L_, z0 = FI.here
    k = tone(tex)
    if "tunnel" in q and below == "train street" or below in ("pit",) or q in ("gap", "pit", "drain", "drain west", "drain east") or q.startswith(("drain shaft", "skylight", "market light")) or below.startswith("drain"):
        return False
    if h < 60 or not level and h < 100 or not out_ and ("stairs" in below or "stairs" in q):                                  # the open side of a stair is no door
        return False
    if "tunnel" in below:
        return f"portal{L}x{h}", lambda: finish.stoneframe(FI.st, L, h, False, deep=4, wide=18, rise=4)
    s = f"{L}x{h}{'' if level else 's'}"
    if h >= 118 and out_ or q in ("workshop", "market hall") or tex == "brick":
        return f"gate{s}{'' if out_ else 'in'}", lambda: H.girders(L, h, outdoors=out_)
    if not out_:
        return f"lining{s}{'w' if h < 100 else ''}{'t' if 'tunnel' in q else ''}", lambda: H.lining(L, h, level == 1, col="grey" if "tunnel" in q else "brown", window=h < 100)
    if h < 100:
        near = min([math.dist(p, o[0]) - o[2] / 2 for o in FI.over if o[0] is not p and abs(o[3] - z0) < 60 and o[5].open] + [999]) - L / 2
        lv = L <= 100 and near > L * .44 + 22
        return f"casement_{k}{s}{'l' if lv else ''}", lambda: H.casement(TONE[k], L, h, STY[k][0], lv)
    return f"doorway_{k}{s}{'u' if level == 2 else ''}", lambda: H.doorway(TONE[k], L, h, level == 1)


FI.mouths(stone=(), make=frame, raised=True)

# ------------------------------------------------------------ the way to the sites
import waysigns  # noqa: E402
XU, CH, HA = ("XƯỞNG TÀU", "WORKSHOP", "A"), ("CHỢ", "MARKET", "B"), ("CẦU ĐI BỘ", "FOOTBRIDGE", "")
for x, y, deg, rows in ((11, 3, 90, ((XU, 90),)), (11.6, 8.2, 90, ((XU, 165),)), (20.5, 12.6, 180, ((XU, 180),)), (20.5, 16.2, 0, ((CH, 0),)), (20.5, 19.8, 180, ((XU, 180),)), (20.5, 23, 0, ((CH, 0),)), (20.5, 26.4, 180, ((XU, 180),)), (30.6, 3.8, 90, ((CH, 90),)), (28.8, 15.8, 0, ((CH, 60),)),
                        (28.8, 22.25, 290, ((CH, 280),)), (29.2, 31, 270, ((CH, 270),)), (11.6, 32.4, 270, ((XU, 270),)), (12.8, 24.2, 270, ((XU, 260),)), (10, 35.5, 180, ((XU, 260),)), (30.4, 35.5, 0, ((CH, 280),)), (20.5, 10.2, 0, ((CH, 0),))):
    D_.sign(waysigns.make("hanoi"), c_(x), c_(y), deg, 146 if (x, y) == (28.8, 22.25) else 116, [(*a, to) for a, to in rows])
for x, y, deg, z, t, s, col in ((20.3, 10, 180, 129, "CÀ PHÊ", "từ 1962", "green"), (20.3, 17.6, 180, 129, "NHÀ MAY", "áo dài - áo sơ mi", "blue"), (20.3, 22.6, 180, 129, "THUỐC NAM", "", "yellow"), (20.7, 12, 0, 129, "PHỞ BÒ", "số 24", "red"), (20.7, 19, 0, 128, "SỬA XE MÁY", "", "blue"), (20.7, 26.2, 0, 129, "TRÀ ĐÁ", "", "green"), (34.4, 11.8, 90, 190, "CHỢ", "", "red"), (6.2, 11, 90, 190, "XƯỞNG TÀU", "", "blue")):
    d_ = D_.clear(c_(x), c_(y), deg, z, 62, 32)
    wall("board" + s[:2] + str(len(t)) + col, lambda: H.board(t, s, col), x, y, d_, z, 124, 34)

# ------------------------------------------------------------ lamps
D_.simpler = (lambda f: lambda name, mesh: None if name == "lantern" else f(name, mesh))(D_.simpler)
w.middle["lantern"] = w.simple["lantern"] = H.brasslamp(44)
for x, y, deg in ((16, 29.6, 180), (17.6, 29.2, 270), (20.5, 11.2, 180), (20.5, 15.6, 0), (20.5, 20, 0), (20.5, 25.4, 180), (20.5, 29.6, 0), (12.2, 9, 0), (13, 16, 0), (12.8, 21, 180), (12.6, 26, 180), (11.6, 31, 0), (10, 3.4, 180), (9.8, 35, 90), (6, 11, 270), (6, 24, 90), (4.4, 7, 0), (30, 8, 0), (28.7, 14.4, 180), (28.7, 21, 180), (28.8, 26, 180), (29, 30, 0), (31.4, 3.6, 0), (31, 35, 0), (35, 11.4, 270), (35, 25.4, 90), (36.8, 7, 0), (34.6, 29, 0),
                  (24, 10.2, 270), (24, 16.7, 90), (25, 23, 90), (15.6, 13, 270), (15.6, 19.5, 90), (15.6, 26.8, 90)):
    try:
        d_ = D_.clear(c_(x), c_(y), deg, 150, 12, 40)
    except SystemExit:
        print("no lamp at", x, y)
        continue
    X, Y, _, n_ = wall("lantern", lambda: H.brasslamp(), x, y, d_, 176, 26, 12)
    w.light(round(X + n_[0] * 44), round(Y + n_[1] * 44), 146, 90, (255, 206, 140))
for y in (6.4, 32):
    w.light(round(XT), round(w.P(0, y * 128)[1]), 130, 90, (255, 206, 140))

# ------------------------------------------------------------ house fronts: one family, one house. Its windows stand in columns and rows, one shop below, a moulding between the shop and the flats, tiles on the edge of the roof
taken, shops, count = D_.taken, [], [0, 0, 0]
free = lambda p, half, z0, z1: not any(math.dist(p, t[:2]) < half + t[2] + 6 and z0 < t[4] and z1 > t[3] for t in taken)  # noqa: E731
inhabited, HOMES = {o[6] for o in FI.over}, {}
for f in sorted(w.fronts(24), key=lambda f: (f[0][0], f[0][1], f[2])):
    if f[5].open and (f[4] in TONE or f[4][:-1] in TONE) and f[3] - f[2] >= 100:
        HOMES.setdefault(repr(f[6]), []).append(f)
for home, walls_ in sorted(HOMES.items()):
    r = random.Random(home)
    key = tone(walls_[0][4])
    (col, kind), low_row, late = STY[key], r.random() < .4, r.random()                                   # late: how many of the family still sleep
    look, bays = r.randrange(3), []
    for a, b, lo, hi, tex, q_, _, n in walls_:
        L, yaw, mid = math.dist(a, b), math.degrees(math.atan2(n[1], n[0])) - 90, (a + b) / 2
        z = q_.z0 + 164
        if L >= 24 and lo < z - 4 and hi > z + 60 and not q_.base and free(mid, 0, z, z + 8):
            nm = f"belt_{key}{round(L)}"
            w.middle[nm] = w.simple[nm] = H.belt(TONE[key], round(L), True)
            w.model(f"belt_{key}{round(L)}", lambda: H.belt(TONE[key], round(L)), float(mid[0]), float(mid[1]), z, yaw)
            count[2] += 1
        if L >= 84:
            K = max(1, round(L / 156))
            bays += [(a + (b - a) * (i + .5) / K, yaw, n, lo, hi, q_, L, L / K, abs(i - (K - 1) / 2), i) for i in range(K)]
    if not any(repr(h) == home for h in inhabited):
        can = [y for y in bays if y[3] <= y[5].z0 + 4 and not y[5].base and y[7] > 122 and free(y[0], 64, y[5].z0, y[5].z0 + 128) and min([math.dist(y[0], s) for s in shops] + [9999]) > 250]
        if can:
            p, yaw, n, lo, hi, q_, *_ = max(can, key=lambda y: min(y[6], 420) - 60 * y[8])
            base = q_.z0
            D_.front(f"shop_{kind}{key}", lambda: H.shopfront(kind, col, TONE[key]), *p, base, yaw, size=(128, 128))
            t = np.array((-n[1], n[0]))
            w.ghosthull([tuple(map(round, (*(p + t * i + n * j), base + h_))) for i in (-62, 62) for j in (0, 14) for h_ in (0, 6)])
            taken.append((*p, 66, base, base + 130)), shops.append(tuple(p)), count.__setitem__(0, count[0] + 1)
            if r.random() < .5 and free(p, 60, base + 132, base + 162):
                t = r.choice(("tin", "tin", "tarp_red", "tarp_blue"))
                D_.front("awn_" + t, lambda: H.awning(kind=t), *p, base + 162, yaw)
                taken.append((*p, 62, base + 126, base + 166))
    for p, yaw, n, lo, hi, q_, L, wide, _, i in bays:
        for fl, z in enumerate((q_.z0 + 46, q_.z0 + 206, q_.z0 + 350, q_.z0 + 490)):
            if z < lo + 4 or z + 92 > hi - 14 or not fl and (not low_row or q_.base) or not free(p, 40, z - 10, z + 92):
                continue
            shut = r.random() < late * .5
            D_.front(f"win_{key}{look if not shut else 'x'}{'h' * (fl > 1)}", lambda: H.window(col, look, open_=not shut, pic_=TONE[key], high=fl > 1), *p, z, yaw)
            taken.append((*p, 46, z - 8, z + 92)), count.__setitem__(1, count[1] + 1)
            if fl == 1 and look == 1 and i % 3 == 1 and q_.z0 == 0:
                D_.front("pots", lambda: H.pots(), *p, z - 26, yaw)
print("house fronts: %d shops, %d windows, %d mouldings" % tuple(count))
FI.roofs(tuple(TONE), low=90, high=900, deep=16, chimneys=0, all_=True, rafters=False)
FI.rooms(("cafe", "tailor", "back kitchen", "herb shop", "noodle kitchen", "noodle store", "bike shop", "tea house", "balcony cafe", "tailor flat", "herb flat", "bird flat", "roof flat", "tea room"), every=128, skirt=8, least=60000)

# ------------------------------------------------------------ over the street: wires, silk lanterns; washing in the alleys
def over(name, mesh, x, y, z, yaw, far=None):
    p, q = w.wall_at(c_(x), c_(y), z, yaw, 300), w.wall_at(c_(x), c_(y), z, yaw + 180, 300)
    if not p or not q or math.dist(p[:2], q[:2]) > 480:
        print(f"WARNING, nothing to tie {name} to at {(x, y, z)} yaw {yaw}")
        return
    L = round(math.dist(p[:2], q[:2]))
    if far:
        w.middle[f"{name}{L}"] = w.simple[f"{name}{L}"] = far(L)
    w.model(f"{name}{L}", lambda: mesh(L), (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z, math.degrees(math.atan2(p[1] - q[1], p[0] - q[0])))


for y, z, yaw in ((9.2, 360, 6), (12.2, 372, -8), (15.4, 380, -3), (20.6, 366, -5), (24.2, 372, 8), (28.6, 360, -4)):
    over("cable", lambda L: H.cable(L), 20.5, y, z, yaw)
for y, k in ((11, 0), (15.4, 1), (22.6, 0)):
    c = ("red", "gold", "red", "blue", "gold") if k else ("gold", "red", "blue", "red", "gold")
    over(f"lamps{k}", lambda L: H.lampstring(L, c, sides=5), 20.5, y, 300, 0, lambda L: H.lampstring(L, c, sides=3))
for x, y, yaw, k in ((12.7, 13.6, 0, 1), (12.7, 24.4, 0, 2), (11.8, 29.6, 20, 3), (28.6, 14.6, 0, 4), (28.7, 24.6, 0, 5), (24.6, 16.6, 90, 6), (15.4, 19.5, 90, 7), (5.2, 27.4, 0, 8), (36.7, 8.4, 0, 9), (34.6, 28.8, 0, 1)):
    over(f"wash{k}", lambda L: M.washing(L, k), x, y, 236, yaw)

# ------------------------------------------------------------ on the ground
stool = H.stool
barrel = lambda: A.fit("Barrel_01", -12, 34, 34, 48, at=(-17, -17, 0), size=128)  # noqa: E731
from wild import potted as plant  # noqa: E402
rice = lambda: M.goods(4, 2)  # noqa: E731
tyres = lambda: A.join(A.fit("old_tyre", 60, 38, 38, 12, at=(-19, -19, 0), size=128), A.fit("old_tyre", 60, 38, 38, 12, at=(-17, -20, 12), size=128), A.fit("old_tyre", 60, 38, 38, 12, at=(-20, -18, 24), size=128))  # noqa: E731
boxes = lambda: A.join(A.fit("cardboard_box_01", 60, 44, 40, 34, at=(-40, -20, 0), size=128), A.fit("cardboard_box_01", 60, 40, 36, 30, at=(6, -14, 0), size=128, turn=90))  # noqa: E731
table = lambda: A.fit("wooden_table_02", 200, 84, 50, 38, at=(-42, -25, 0), size=128)  # noqa: E731
bed_ = lambda: A.low(A.fit("vintage_day_bed", 500, 150, 62, 60, at=(-75, 0, 0), size=128), 140, "bed_near", 128)  # noqa: E731
drawers = lambda: V.wallunit(("drawers", "drawers", "drawers"))  # noqa: E731
glass = lambda: V.wallunit(("glass", "glass", "glass"))  # noqa: E731
cart = lambda: A.fit("sk_banhmi", 1200, 90, 44, 84, at=(-45, -22, 0), size=256)  # noqa: E731

w.middle["bed"] = w.simple["bed"] = A.fit("vintage_day_bed", 150, 150, 62, 60, at=(-75, 0, 0), size=128)
w.middle["birdcage"] = w.simple["birdcage"] = H.cage(150)
w.middle["scooter"], w.simple["scooter"] = H.scooter(180), H.scooter(90)
w.middle["rice"] = w.simple["rice"] = A.low(rice(), 70, "low_rice", 64)
w.middle["chest"] = w.simple["chest"] = A.fit("metal_tool_chest", 0, 60, 30, 48, at=(-30, 0, 0), size=128)


def sit(x, y, z=None, seed=1, n=3):
    """Low table with stools round it."""
    w.middle[f"lowtable{seed % 3}"] = w.simple[f"lowtable{seed % 3}"] = H.lowtable(0, seed)
    at(f"lowtable{seed % 3}", lambda: H.lowtable(2 + seed % 3, seed), x, y, z, 0, (17, 13, 20))
    r = random.Random(seed)
    for k in range(n):
        a = math.radians(360 * k / n + r.uniform(-20, 20))
        at("stool", stool, x + .24 * math.cos(a), y + .22 * math.sin(a), z, r.randrange(90), (8, 8, 15))


for x, y, yaw in ((14.8, 30.2, 80), (19.3, 12.5, 0), (21.7, 20.4, 180), (12.2, 7.6, 20), (31, 4.4, 100), (28.45, 20.09, 2), (34.2, 12.8, 250), (10.4, 36.4, 40), (26.6, 23.1, 95), (13.2, 25.4, 170)):
    at("scooter", lambda: H.scooter(), x, y, 0, yaw, (12, 34, 40))
at("cart", cart, 32.2, 11, 0, 200, (45, 22, 60)), at("cart", cart, 30.2, 34.4, 0, 80, (45, 22, 60))
at("bales", lambda: M.bales(0), 15.4, 31.4, 0, 0, (50, 30, 50)), sit(19.35, 10.9, 0, 1, 2), sit(21.65, 25.9, 0, 2, 2), sit(9.4, 2.4, 0, 3), sit(31.8, 36.6, 0, 4)
for x, y in ((13.3, 9.5), (11.3, 30.6), (29.6, 26.4), (28, 16.9), (14.7, 31.3), (33, 31.4), (3.3, 5.9), (36, 5.0), (12.5, 18.4)):
    at("plant", plant, x, y, 0, rnd.randrange(360), (9, 9, 20))
for x, y, s in ((11.2, 4.6, 64), (9, 4.8, 64), (9.1, 4.35, 48), (4, 12.4, 64), (9.2, 12.3, 64), (9.7, 12.35, 48), (3.4, 24.8, 64), (3.9, 24.9, 48), (8.9, 22.6, 64), (8.6, 36.6, 64), (11.4, 33.6, 64), (30.4, 1.8, 64), (32.9, 5, 64), (31.8, 13, 64), (31.8, 12.5, 48), (38.6, 10.4, 64), (38, 26.2, 64), (37.6, 25.9, 48), (32.3, 23.7, 64), (29.6, 36.9, 64), (32.2, 32.4, 64), (15, 1.3, 64), (25.9, 1, 64), (16, 4.8, 64), (24.9, 4.4, 64),
                (15, 37.8, 64), (15.5, 38, 48), (25.5, 37.4, 64), (16, 34, 64), (24.6, 34, 64), (14.7, 28.6, 64), (14.7, 29.15, 64), (15.2, 28.6, 48), (16.45, 31.3, 64), (13.2, 23.6, 48), (28.2, 27, 48), (24, 17.0, 48)):
    crate(x, y, s)
for x, y in ((14.8, 4.9), (26.6, 5), (14.6, 34), (26, 33.8), (3.7, 9.2), (9.4, 24.9), (38.6, 23.6), (10.9, 14.0)):
    at("barrel", barrel, x, y, None, rnd.randrange(360), (15, 15, 48))
coach_ = lambda: H.onwheels(H.coach(342, 150, 3200, 1.1))  # noqa: E731
w.middle["coach"] = H.onwheels(H.coach(342, 150, 700, 1.1))
at("siderails", H.rails, 7.2, 10.6, 0, 82), at("coach", coach_, 7.2, 10.6, 5, 82, more=((-56, -170, 12, 56, 170, 150),))                                # waits on the siding for new windows
at("tyres", tyres, 21.7, 17.9, 0, 0, (19, 19, 36)), at("tyres", tyres, 3.2, 12.6, 0, 50, (19, 19, 36))

for k, (x, y) in enumerate(((9.9, 2.45), (10.6, 35.2), (32.4, 2.0), (31.6, 33.2), (18.6, 4.65), (22.4, 1.4), (17.2, 38), (23.8, 34.2), (38.2, 12.6), (33, 26.6), (4.4, 23), (4.15, 11.4), (15.2, 36.6))):
    j = k % 3
    w.middle[f"tree{j}"] = w.simple[f"tree{j}"] = H.streettree(j + 1, 300 + 20 * j, (0, 26, 0)[j], True)
    at(f"tree{j}", lambda: H.streettree(j + 1, 300 + 20 * j, (0, 26, 0)[j]), x, y, None, rnd.randrange(360), (10, 10, 160))
for k, (x, y, yaw) in enumerate(((9.6, 36.9, 180), (31.6, 32.2, 200), (32.6, 3.6, 270), (17.2, 1.2, 0), (23.4, 37.4, 180), (34, 25.2, 90), (36.4, 26.3, 180), (18.6, 37.9, 180))):
    at(f"stall{k % 3}", lambda: M.stall(120, 54, ("band_red+sand", "band_indigo+white", "band_green+sand")[k % 3], k % 3 + 3), x, y, None, yaw, more=((-60, 4, 0, 60, 54, 40),))
for x, y, yaw in ((17.4, 4.6, 90), (24.6, 1.2, 0), (22.4, 37.7, 90), (24.4, 36.8, 190), (8.4, 34.2, 30)):
    at("scooter", lambda: H.scooter(), x, y, None, yaw, (12, 34, 40))

# ------------------------------------------------------------ inside
w.indoor = True


def put(kind, x, y, deg, z):
    """Furniture against the wall that lies towards deg."""
    f, wide, tall, bx = {"glass": (glass, 138, 92, (69, 22, 92)), "drawers": (drawers, 138, 92, (69, 22, 92)), "bed": (bed_, 150, 60, (75, 62, 26)), "rack": (lambda: V.wallrack(128, 76, 40, True, 3), 128, 80, (64, 40, 76)), "chest": (lambda: A.fit("metal_tool_chest", 260, 60, 30, 48, at=(-30, 0, 0), size=128), 60, 48, (30, 30, 48)),
                         "stove": (lambda: A.fit("electric_stove", 0, 38, 36, 42, at=(-19, 0, 0), size=128), 40, 42, (19, 36, 42)), "cabinet": (lambda: A.fit("painted_wooden_cabinet", 0, 90, 28, 44, at=(-45, 0, 0), size=128), 90, 46, (45, 28, 44)), "sofa": (V.couch, 150, 60, (75, 48, 24))}[kind]
    for turn_ in (0, 90, -90, 180):
        try:
            return wall({"rack": "wallrack"}.get(kind, kind), f, x, y, D_.clear(c_(x), c_(y), deg + turn_, z, wide / 2, tall, 500), z, wide, tall, bx)
        except SystemExit:
            continue
    print("WARNING, no wall for", kind, "at", (x, y, z))


# cafe, with a balcony over the rails
put("cabinet", 17, 9.4, 270, 0), sit(16.6, 10.9, 0, 5), sit(17.9, 11.4, 0, 6, 2), sit(16.4, 9.8, 0, 7, 2), put("glass", 16.6, 11.2, 90, 0), sit(17.4, 10.4, R1, 8), sit(16.6, 11.6, R1, 9), put("glass", 16.4, 9.4, 270, R1), put("sofa", 16.2, 10.6, 180, R1)
# tailor
at("table", table, 17.3, 16.9, 0, 0, (42, 25, 38)), put("glass", 16.4, 16.6, 180, 0), at("bales", lambda: M.bales(0), 18.3, 15.9, 0, 0, (50, 30, 50)), at("loom", M.loom, 16.6, 15.8, 0, 90, (44, 30, 60)), put("stove", 14.2, 15.6, 180, 0), put("cabinet", 14.2, 15.4, 270, 0)
put("bed", 16, 17.6, 90, R1), put("drawers", 16.4, 16.2, 180, R1), at("table", table, 17.7, 15.9, R1, 0, (42, 25, 38)), at("stool", stool, 17.7, 16.2, R1, 0, (8, 8, 15))
# herbs in a hundred drawers
put("drawers", 17, 23, 270, 0), put("drawers", 17.6, 24.6, 90, 0), at("counter", lambda: A.fit("painted_wooden_cabinet", 0, 96, 34, 42, size=128, at=(-48, -17, 0)), 17.3, 22.9, 0, 90, (48, 17, 42)), at("sacks", lambda: M.bales(0), 16, 24.8, 0, 90, (50, 30, 50))
put("bed", 16.4, 24.4, 90, R1), put("glass", 17.4, 22, 270, R1), sit(17.4, 22.6, R1, 11), put("sofa", 16, 22.8, 180, R1)
# noodle kitchen: benches, pots
put("stove", 25.6, 12.9, 0, 0), put("cabinet", 25.8, 12.8, 90, 0), sit(23.4, 12.9, 0, 12), sit(24.5, 12.7, 0, 13, 2), put("rack", 24, 14.6, 270, 0), crate(22.6, 14.9, 48, 0), at("sacks", lambda: M.bales(0), 24.6, 14.9, 0, 0, (50, 30, 50))
put("bed", 25.6, 14.4, 0, R1), put("glass", 24.6, 14.2, 90, R1), sit(23.6, 14.2, R1, 14, 2)
for x, y in ((23.2, 12.7), (24.6, 13.2), (25.8, 12.8)):
    w.model("birdcage", lambda: H.cage(), *w.P(c_(x), c_(y)), R1 + 86, 0)
# scooters in pieces
at("scooter", lambda: H.scooter(), 24.2, 19.2, 0, 70, (30, 30, 40)), at("scooter", lambda: H.scooter(), 25.3, 20.2, 0, 120, (30, 30, 40)), put("rack", 26, 19.2, 0, 0), at("tyres", tyres, 26.6, 18.2, 0, 0, (19, 19, 36)), at("tyres", tyres, 22.7, 20.6, 0, 20, (19, 19, 36))
put("bed", 25.6, 19.4, 270, R1), put("drawers", 23.6, 19.6, 90, R1), at("table", table, 24.6, 19.1, R1, 90, (42, 25, 38)), put("sofa", 23.4, 18.4, 270, R1)
# tea house
for k, (x, y) in enumerate(((23.4, 25.6), (24.8, 25.4), (23.3, 28.8), (24.8, 28.6))):
    sit(x, y, 0, 20 + k)
at("counter", lambda: A.fit("painted_wooden_cabinet", 0, 96, 34, 42, size=128, at=(-48, -17, 0)), 26, 26.6, 0, 90, (48, 17, 42)), put("glass", 26, 28.8, 90, 0)
sit(23.2, 26, R1, 30), sit(24.6, 27.4, R1, 31), sit(23.4, 28.8, R1, 32), put("glass", 24.6, 25.4, 270, R1), put("drawers", 24.8, 28.6, 90, R1)
# what stands in the middle of the rooms, so that nobody crosses them in a straight line
for x, y, z, yaw in ((18, 9.6, 0, 90), (23.6, 27, 0, 0), (25.2, 27.2, 0, 90), (17.2, 24, 0, 0), (24.6, 13.0, R1, 0), (17, 21.4, R1, 90), (24.2, 25.6, R1, 0)):
    at("screen", H.screen, x, y, z, yaw, (50, 5, 72))
for x, y, z in ((14.6, 12.2, 0), (18.4, 14.9, R1), (18.4, 25.1, 0), (26.2, 21.2, 0), (22.7, 29.1, 0), (27.1, 28.9, 0), (18.4, 12.1, R1), (22.6, 15, R1), (22.6, 18, R1), (15.7, 25.1, R1)):
    at("plant", plant, x, y, z, rnd.randrange(360), (9, 9, 20))
crate(23, 18.6, 64, 0), crate(26.6, 19.6, 48, 0), crate(18.3, 17.4, 48, 0), crate(22.7, 24.7, 48, 0), crate(18.4, 21.0, 48, 0)
rug = lambda: A.fit("sk_rug", 60, 170, 110, None, at=(-85, -55, 0), size=128)  # noqa: E731
for x, y, yaw in ((17, 11, 0), (17.2, 17.3, 0), (17.4, 23.6, 90), (23.8, 13.8, 0), (24.8, 18.8, 90), (24, 27.6, 90)):
    at("rugfloor", rug, x, y, R1, yaw)
for x, y, z in ((16.2, 10.4, 152), (17.8, 11, 152), (17, 10.4, R1 + 144), (16.6, 23, 152), (17.2, 24.4, R1 + 144), (17, 16.6, R1 + 144), (23.4, 12.8, 152), (24.8, 12.2, 152), (23.6, 25.6, 152), (24.8, 27.8, 152), (23.4, 27.6, 152), (24, 25.8, R1 + 144), (23.4, 28.4, R1 + 144), (24.4, 18.8, R1 + 144)):
    k = ("red", "gold", "blue")[int(x * 7 + y * 3) % 3]
    w.middle["silk_" + k] = w.simple["silk_" + k] = H.silklamp(k, 24, True, 6)
    w.model("silk_" + k, lambda: H.silklamp(k, 24), *w.P(c_(x), c_(y)), z - 42, 0)
# signal room and pump room beside the tunnels
put("rack", 16.4, 7, 90, 0), put("chest", 17.4, 6.8, 270, 0), at("table", table, 15.4, 7.3, 0, 0, (42, 25, 38)), put("rack", 24, 31.4, 270, 0), crate(25.1, 32.3, 64, 0), at("barrel", barrel, 23, 32.4, 0, 30, (15, 15, 48))

# ------------------------------------------------------------ A: a coach over the inspection pit, a catwalk along the wall
at("pitrails", lambda: H.rails(636, 8, 72), 6.1, 17.25, 0, 0)
for s_ in (-1, 1):                                                                                                      # it stands on rails over the pit
    X, Y = w.P(c_(6.1), c_(17.25))
    w.ghost(round(X + s_ * 37 - 3), round(Y - 318), 0, round(X + s_ * 37 + 3), round(Y + 318), 8)
    for y_ in np.linspace(-294, 294, 5):
        w.ghost(round(X + s_ * 37 - 4), round(Y + y_ - 4), -72, round(X + s_ * 37 + 4), round(Y + y_ + 4), 0)
at("coach", coach_, 6.1, 17.2, 8, 0, more=((-56, -170, 6, 56, 170, 150),))
B(2, 13.25, 152, 3.2, 21.75, 160, "steel"), [B(3.1, y, 0, 3.2, y + .1, 152, "steel") for y in (15.4, 17.4, 19.6)]
D_.freeladder(c_(3.2) + 12, c_(20.6), 0, 160, 0)
for x, y, d_, k in ((9.6, 14.6, 0, "rack"), (9.4, 16, 0, "chest"), (3.6, 21, 90, "rack"), (8.6, 20.6, 90, "rack"), (2.8, 15, 180, "chest"), (9.4, 14.2, 270, "cabinet")):
    put(k, x, y, d_, 0)
for x, y, s, z in ((9.6, 18.9, 64, 0), (9.65, 19.4, 48, 0), (7.6, 14.4, 64, 0), (4, 16.4, 64, 0), (8.2, 16.2, 64, 0), (4.3, 19.0, 64, 0), (2.6, 14, 48, 160), (2.5, 18.6, 64, 160)):
    crate(x, y, s, z)
at("tyres", tyres, 8.3, 20.3, 0, 0, (19, 19, 36)), at("barrel", barrel, 9.9, 16.6, 0, 0, (15, 15, 48)), at("barrel", barrel, 4.2, 14.1, 0, 60, (15, 15, 48)), at("generator", lambda: A.thing("portable_generator", 500, 60), 7.7, 18.9, 0, 20, (28, 20, 36))

# ------------------------------------------------------------ B: stalls under the lantern roof, a gallery for the storekeepers
for x, y in ((33, 16), (37.5, 16), (33, 20.5), (37.5, 20.5)):
    B(x - .14, y - .14, 0, x + .14, y + .14, 292, "concrete")
B(31, 21.75, 144, 39.5, 22.75, 152, "concrete"), [B(x, 21.75, 0, x + .12, 21.87, 144, "concrete") for x in (32.6, 34.2, 36.2, 37.9)]
D_.freeladder(c_(31.6), c_(21.75) - 12, 0, 152, 270)
for k, (x, y, yaw) in enumerate(((32.2, 15.6, 90), (32.2, 17.6, 90), (34.6, 15.2, 0), (36.4, 15.2, 0), (38.5, 16.6, 270), (38.5, 19.2, 270), (35.2, 20.7, 180))):
    at(f"stall{k % 3}", lambda: M.stall(120, 54, ("band_red+sand", "band_indigo+white", "band_green+sand")[k % 3], k % 3 + 3), x, y, 0, yaw, more=((-60, 4, 0, 60, 54, 40),))
for k in range(3):                                                             # seen from the other end of the hall, over the other stalls and past the pillars
    w.shapes[f"stall{k}"].eyes = [(u, v, h) for u in (-74, 0, 74) for v in (-44, 70) for h in (50, 112)]
for x, y, yaw in ((33.6, 17.4, 10), (36.9, 18.6, 80), (36.6, 19.2, 0), (38.9, 14.4, 30), (32.6, 21.0, 0), (34.9, 25.6, 40), (36.6, 24, 90)):
    at("rice", rice, x, y, 0, yaw, (25, 14, 30))
for x, y, s, z in ((33.7, 18.6, 64, 0), (36.6, 17, 64, 0), (39, 21, 64, 0), (38.9, 22.2, 48, 152), (33.4, 22.4, 48, 152), (36.6, 22.3, 64, 152)):
    crate(x, y, s, z)
at("boxes", boxes, 38.2, 14.5, 0, 0, (42, 22, 36)), at("sacks", lambda: M.bales(0), 35.4, 22.35, 152, 0, (50, 30, 50))

# daylight and lamps in the rooms
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.name in ("gap", "skylight a", "skylight b", "market light", "south tunnel", "north tunnel") or min(x1 - x0, y1 - y0) < 70 or a.name.startswith("drain shaft"):
        continue
    nx, ny = max(1, round((x1 - x0) / 220)), max(1, round((y1 - y0) / 220))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            z = w.ground(x, y, a.z0)[0] if a.base else a.z0
            big = a.name in ("workshop", "market hall")
            w.light(round(x), round(y), round(z + (210 if big else 70)), 230 if big else 90 if a.floor == "drain" else 150, (255, 236, 212))
w.indoor = False

# ------------------------------------------------------------ sound: birds of the gardens behind the houses. The train is the loud one here
import sitemarks as K  # noqa: E402
D_.site("A", K.castplate, 90, 116, 108, 66)
D_.site("B", K.silkpair, 0, 136, 96, 80)        # what marks the two sites
w.marks = {}
w.meta["lead"] = {"FOOTBRIDGE": "tailor flat"}
w.sounds["birds"] = (bed(("4-187769-A-14", "4-223127-A-14", "3-181132-A-14") if (A.STORE / "sound" / "3-181132-A-14.wav").exists() else ("4-187769-A-14", "4-223127-A-14"), 46, 9, 1200, (4, 8)), True)
for i, (x, y, z, r_, v) in enumerate(((12.7, 15.6, 300, LARGE, 3), (28.6, 16.8, 300, LARGE, 3), (9, 34, 300, LARGE, 2), (31, 4, 300, LARGE, 2))):
    w.sound(f"bed{i}", "birds", (*w.P(c_(x), c_(y)), z), r_, v)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=.96, haze=(214, 212, 200))
