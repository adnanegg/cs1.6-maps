"""The sea, the floating bridges, and what stands about in the harbour. Positions are in cells of 128 units."""
import random
import medina as M
import pirate as R_
import sitemarks as K
import waysigns
from gadgets import LARGE
from medina import bed

rnd = random.Random(21)
D_ = Dress(w)
w.loose = []
w.chop(400)
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 300, 240, 640, 440
w.add("crate", M.pic("crate"), 1)

TIDE = tide.Tide(w, LOW, HIGH, G)
TIDE.timer((*w.P(-1 * 128, 40 * 128), -440), start=45, rise=25, stay=60)
for x0, x1 in ((8, 17), (17, 26), (26, 35.2)):
    for y0, y1 in ((9, 19), (19, 29.2)):                                         # under the fort and the mill too: the drain and the wheel pit fill with the rest
        TIDE.sea(*w.P(x0 * 128, y0 * 128), *w.P(x1 * 128, y1 * 128))


def bridge(a, b, n, ground=F):
    for i in range(n):
        p, q = ([a[k] + (b[k] - a[k]) * t for k in (0, 1)] for t in ((i + .01) / n, (i + .99) / n))
        TIDE.pontoon(*w.P(p[0] * 128, p[1] * 128), *w.P(q[0] * 128, q[1] * 128), ground)
bridge((18.6, 28.5), (21.4, 25.78), 3), bridge((9.72, 18.6), (16.3, 19.66), 5)
def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def crate(x, y, s=64, z=0):
    w.crate(*w.P(x * 128, y * 128), s, s, z)


def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(x0 * 128, y0 * 128), z0, *w.P(x1 * 128, y1 * 128), z1, tex, m.detail if to is None else to)


def gon(x, y, r, z0, z1, tex, r2=None, n=8):
    X, Y = w.P(x * 128, y * 128)
    m.hull([(round(X + q * math.cos((i + .5) * math.tau / n)), round(Y + q * math.sin((i + .5) * math.tau / n)), z) for i in range(n) for q, z in ((r, z0), (r if r2 is None else r2, z1))], tex, m.detail)


# ------------------------------------------------------------ the lighthouse on the mole; its gallery can be climbed
LX, LY = 14.45, 21.8
w.add("whitewash", F_.dyed("white_rough_plaster", (228, 224, 214), 256, 256, keep=.1, contrast=.4), 1.5), w.add("redwash", F_.dyed("white_rough_plaster", (168, 56, 42), 256, 256, keep=.1, contrast=.5), 1.5)
w.add("lampglass", F_.dyed("blue_metal_plate", (250, 226, 160), 64, 64, contrast=.2), 1), w.add("iron", F_.dyed("rusty_painted_metal", (60, 66, 70), 64, 64, contrast=.6), 1)
with w.drawn("lighthouse"):
    gon(LX, LY, 90, 0, 60, "whitewash", 85), gon(LX, LY, 85, 60, 104, "redwash", 81), gon(LX, LY, 81, 104, 144, "whitewash", 78)
    gon(LX, LY, 130, 144, 152, {"*": "iron", "top": "flags"}), gon(LX, LY, 62, 152, 214, "whitewash", 58), gon(LX, LY, 66, 214, 220, "iron"), gon(LX, LY, 48, 220, 256, "lampglass"), gon(LX, LY, 58, 256, 282, "redwash", 6)
    X, Y = w.P(LX * 128, LY * 128)
    P = [(X + 127 * math.cos((i + .5) * math.tau / 8), Y + 127 * math.sin((i + .5) * math.tau / 8)) for i in range(9)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if i not in (1, 2):                                                          # open to the north, where the ladder comes up
            m.hull([(round(p[0] + s_ * (a[1] - b[1]) / 97 * 2), round(p[1] + s_ * (b[0] - a[0]) / 97 * 2), z) for p in (a, b) for s_ in (-1, 1) for z in (180, 184)], "iron", m.detail)
        m.box(round(a[0]) - 2, round(a[1]) - 2, 152, round(a[0]) + 2, round(a[1]) + 2, 184, "iron", m.detail)
D_.freeladder(LX * 128, LY * 128 + 132, 0, 152, 90)
D_.freeladder(21.2 * 128 - 1, 5.01 * 128 - 5, 48, 176, 254.4), D_.freeladder(17.4 * 128, 32.91 * 128 - 5, 0, 152, 270)                    # the two roofs

# ------------------------------------------------------------ A: the fort. Merlons on the rampart, guns that nobody needs any more
X, Y = w.P(FX * 128, FY * 128)
R = [(X + 5.5 * 128 * math.cos((i + .5) * math.tau / 8), Y + 5.5 * 128 * math.sin((i + .5) * math.tau / 8)) for i in range(9)]
for a, b in zip(R, R[1:]):
    a, b = np.array(a), np.array(b)
    L = math.dist(a, b)
    d = (b - a) / L
    n_ = np.array((-d[1], d[0]))
    for t0, t1 in ((0, .16), (.29, .44), (.57, .71), (.84, 1)):
        p, q = a + (b - a) * t0, a + (b - a) * t1
        m.hull([(*(v + n_ * o).round().astype(int), z) for v in (p, q) for o in (0, 22) for z in (WALL, WALL + 46)], {"*": "fort", "top": "flags", "bottom": "NULL"}, m.detail)
for ang in (270, 202, 338):
    a = math.radians(ang)
    at("gun", R_.cannon, FX + 4.45 * math.cos(a), FY + 4.45 * math.sin(a), WALL, ang, (44, 24, 46))
w.add("shellwall", stone, 1)
B(22.5, 22.5, 0, 23.5, 23.5, 92, {"*": "fort", "top": "slate"}), B(22.4, 22.4, 92, 23.6, 23.6, 100, "slate")                            # the powder store
for x, y, s_ in ((19.2, 18.7, 64), (19.7, 18.7, 64), (19.2, 19.2, 48), (23.3, 18.6, 64), (20.6, 23.2, 64), (22.4, 20.4, 64), (18.9, 20.1, 48)):
    crate(x, y, s_)
crate(19.45, 18.7, 64, 64)
WX, WY = 19.7, 21.7
for x0, y0, x1, y1 in ((-.55, -.62, .55, -.39), (-.62, -.62, -.46, .55), (.46, -.62, .62, .55)):
    B(WX + x0, WY + y0, 0, WX + x1, WY + y1, 24, {"*": "fort", "top": "flags"})
w.rungs(WX * 128, WY * 128, 90, G + 4, 24, 40)

# ------------------------------------------------------------ B: the tide mill
wheel = lambda: A.thing("sk_millwheel", 520, 236, size=256, squash=(1, .42, 1))  # noqa: E731
at("millwheel", wheel, 33.5, 11.72, -146, 0, (-112, -26, 62, 112, 26, 170), more=[(-72, -26, 4, 72, 26, 62), (-72, -26, 170, 72, 26, 232)])
w.rungs(34.3 * 128, 9.9 * 128, 270, G + 4, 0, 44)
with w.drawn("millstones"):
    for x, y in ((37, 12.9), (37, 10.3)):
        gon(x, y, 62, 0, 28, {"*": "seawall", "top": "flags"}), gon(x, y, 46, 28, 50, "flags"), gon(x, y, 5, 50, 216, "timber")
B(32.85, 12.6, 0, 33.2, 13.4, 216, "seawall")                                      # the pier that carries the axle; also ends the view through the sea door
B(35.7, 8, 116, 38.4, 9.4, 124, {"*": "timber", "top": "planks"}), B(35.7, 9.36, 124, 37.5, 9.4, 156, "timber"), B(35.68, 9.3, 0, 35.78, 9.4, 116, "timber")
D_.freeladder(37.95 * 128, 9.4 * 128 + 4, 0, 124, 90)
with w.drawn("millrail"):
    for x0, y0, x1, y1 in ((32.2, 12.4, 35.06, 12.46), (35, 10.6, 35.06, 12.4)):
        B(x0, y0, 26, x1, y1, 34, "timber"), B(x0, y0, 0, x0 + .06, y0 + .06, 26, "timber"), B(x1 - .06, y1 - .06, 0, x1, y1, 26, "timber")
for x, y, s_, z in ((35.2, 13.3, 64, 0), (35.7, 13.3, 48, 0), (34.4, 13.9, 48, 0), (38, 11.6, 48, 0), (36.2, 8.4, 64, 124), (35.3, 8.6, 64, 0), (33.6, 8.4, 64, 0), (36.8, 8.7, 48, 0)):
    crate(x, y, s_, z)
crate(35.2, 13.3, 48, 64)

S.brink(w, [], tex="seawall", cap="flags"), S.deadly(w, -60)                   # the open sea: a low wall, and who jumps over it is gone
# ------------------------------------------------------------ boats and gear
B(18.2, 30.1, 0, 19.6, 30.9, 100, "seawall"), B(18.12, 30.02, 100, 19.68, 30.98, 108, "slate")                    # the harbour master's net store: cover on the square, and the end of the view from the dunes
trawler = lambda: tide.whole(A.thing("sk_trawl1", 900, 420, size=512, light=1.05, body=("clump", 60)))  # noqa: E731
at("trawler", trawler, 25.2, 27.55, F, 80, (-88, -100, 25, 88, 204, 46), more=[(-60, -178, 25, 60, -100, 116), (-93, -100, 46, -80, 204, 82), (80, -100, 46, 93, 204, 82), (-80, 192, 46, 80, 204, 82), (-48, -126, 46, 48, 30, 205)])
row = lambda: A.thing("sk_rowboat2", 560, 170, size=256, body=("clump", 42))  # noqa: E731
at("rowboat", row, 3.7, 7.6, 0, 60, (30, 82, 38)), at("rowboat", row, 7.3, 3.9, 0, 140, (30, 82, 38)), at("rowboat", row, 9.3, 6.1, 0, 20, (30, 82, 38))
w.indoor = True
at("rowboat", row, 21.3, 7.2, 16, 60, (30, 82, 38))
for x in (20.95, 21.65):
    B(x - .05, 6.95, 0, x + .05, 7.45, 18, "timber")
w.indoor = False
anchor = lambda: A.thing("sk_anchor", 260, 88, size=128)  # noqa: E731
D_.wall("anchor", anchor, 16.6 * 128, 31 * 128, D_.clear(16.6 * 128, 31 * 128, 185, 0, 46, 96), 0, 88, 86, (42, 14, 84), 5)
D_.wall("anchor", anchor, 7 * 128, 6 * 128, D_.clear(7 * 128, 6 * 128, 80, 0, 46, 96), 0, 88, 86, (42, 14, 84), 5)
for x, y, z in ((10.1, 18.0, F), (17.8, 28.2, F), (30.2, 19.4, F), (21.6, 10.1, F)):
    at("gauge", tide.gauge, x, y, z, 0, (5, 5, 170))
barrel = lambda: A.fit("wine_barrel_01", -10, 34, 34, 48, at=(-17, -17, 0), size=128)  # noqa: E731
D_.frail = {"barrel": (2, 40)}
for x, y, z in ((4.4, 12.9, 0), (5.1, 22.5, 0), (14, 32.8, 0), (20, 29.2, 0), (31.8, 33.9, 0), (37.2, 25.2, 0), (37.8, 15.6, 0), (17.2, 5.4, 32), (26, 3.8, 48), (30.8, 3.4, 8), (11.2, 29.8, 0)):
    at("barrel", barrel, x, y, None, 0, (15, 15, 48))
for x, y, s_ in ((8.4, 4.9, 64), (3, 6.3, 64), (3.1, 12, 64), (4.7, 16, 64), (4.9, 15.5, 48), (3.8, 20, 64), (5.2, 24.2, 64), (8.6, 30, 64), (10, 28.8, 64), (13.4, 29.2, 64), (13.9, 29.2, 64), (17.8, 31.6, 64), (18.3, 31.6, 48), (16, 29, 48),
                (22.6, 31, 64), (26.4, 30.1, 64), (29.4, 31.4, 64), (29.4, 30.9, 48), (32.4, 28.8, 64), (36.6, 28.6, 64), (37, 32.8, 64), (32.2, 33.6, 64), (36.8, 26.4, 64), (35.2, 22.6, 48), (34, 21.3, 64), (35.8, 18.9, 64), (34, 17.6, 64), (37.5, 16.2, 64), (32.2, 27, 64), (34.6, 23.4, 48),
                (12.6, 3, 64), (13.1, 3, 48), (32.4, 4.4, 64), (35.2, 5.4, 64), (6.6, 18.4, 64), (12.2, 25.4, 48), (13, 21.2, 48)):
    crate(x, y, s_)
crate(13.65, 29.2, 64, 64)
for x, y, s_ in ((19.4, 4.1, 64), (24.6, 3.6, 64), (25.1, 3.6, 48)):
    crate(x, y, s_, 48)
for x, y, s_ in ((12.4, 13, 64), (12.8, 18, 64), (13.3, 18, 48), (17.2, 14.6, 64), (24.8, 14.4, 64), (25.3, 14.4, 64), (29.8, 18.4, 64), (28, 23.6, 64), (28.5, 23.6, 48), (22.6, 27.4, 64), (17.6, 26.8, 64), (10.4, 23.4, 64), (26.6, 10.6, 64)):
    crate(x, y, s_, F)
for x, y, s_, z in ((19.1, 7.4, 64, 0), (23.5, 8.4, 48, 0), (19.2, 6.6, 48, 0), (26.6, 6.7, 64, 0), (29.6, 6.8, 64, 0), (28.5, 6.6, 48, 0), (24.3, 34.2, 64, 0), (24.8, 34.4, 48, 0)):
    crate(x, y, s_, z)
w.indoor = True
table = lambda: A.fit("wooden_table_02", 120, 84, 50, 38, at=(-42, -25, 0), size=128)  # noqa: E731
at("table", table, 25.6, 33.7, 0, 0, (42, 25, 38)), at("table", table, 27.8, 7.4, 0, 90, (42, 25, 38))
w.indoor = False

# ------------------------------------------------------------ marks and signs
D_.site("A", tide.shell_a, 140, 24, 100, 112), D_.site("B", tide.sack_b, 0, 40, 84, 104)
AA, BB = ("", "FORT", "A"), ("", "MILL", "B")
for x, y, deg, rows in ((7.6, 7.2, 60, ((AA, 45), (BB, 330))), (4.6, 17, 60, ((AA, 20),)), (7.2, 27.6, 60, ((AA, 330), (BB, 0))), (14.2, 30.4, 90, ((AA, 300), (BB, 0))), (25, 30, 60, ((AA, 230), (BB, 0))), (33.6, 29.4, 200, ((AA, 200), (BB, 280))), (35.6, 23.2, 250, ((AA, 200), (BB, 270))),
                         (13.6, 3.6, 40, ((BB, 10),)), (23.4, 4, 90, ((AA, 110), (BB, 0)))):
    try:
        D_.sign(waysigns.make("tidemark"), x * 128, y * 128, deg, w.ground(*w.P(x * 128, y * 128))[0] + 100, [(*a, to) for a, to in rows])
    except (SystemExit, AssertionError) as e:
        print("WARNING, no sign:", x, y, e)

# ------------------------------------------------------------ house fronts
SHUT, n_win = {"lime": (52, 92, 128), "butter": (72, 104, 78), "rose": (222, 214, 196)}, 0
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(70), key=lambda f: (f[0][0], f[0][1], f[2])):
    if not q_.open or (q_.wall and q_.wall[0]) or tex not in SHUT:
        continue
    L, d = math.dist(a, b), (b - a) / math.dist(a, b)
    if hi == q_.z1 and 200 < hi - max(q_.z0, 0) < 360 and not q_.base and q_.rank:                      # eaves
        with w.drawn("eaves"):
            m.hull([(*(p + n * o).round().astype(int), h) for p in (a + d * 2, b - d * 2) for o, h in ((0, hi - 20), (0, hi), (24, hi - 24), (24, hi - 18))], {"*": "slate"}, m.detail)
    yaw = math.degrees(math.atan2(n[1], n[0])) - 90
    k = int(L // 200)
    for i in range(k):
        p = a + (b - a) * (i + .5) / k
        z = max(q_.z0, 0) + 150
        if q_.base or rnd.random() < .15 or z + 70 > hi or z < lo + 8 or any(math.dist(p, t[:2]) < t[2] + 46 and z < t[4] + 8 and z + 62 > t[3] for t in D_.taken):
            continue
        D_.front("window_" + tex, lambda: S.window(SHUT[tex]), *p, z, yaw), D_.taken.append((*p, 36, z, z + 60))  # noqa: B023
        n_win += 1
print("windows:", n_win)
for x, y, deg, t in ((4, 12, 180, "lime"), (4.4, 22.4, 0, "butter"), (8.6, 29.4, 135, "lime"), (16, 32, 90, "lime"), (36.6, 24.4, 0, "lime"), (35, 32, 90, "lime"), (14.6, 3.4, 270, "lime"), (30, 4.4, 270, "butter")):
    try:
        D_.wall("housedoor_" + t, lambda: S.housedoor(SHUT[t]), x * 128, y * 128, D_.clear(x * 128, y * 128, deg, 0, 38, 118), 0, 76, 118)  # noqa: B023
    except (SystemExit, AssertionError) as e:
        print("no door", x, y, e)
# ------------------------------------------------------------ light in rooms and tunnels
for a in w.areas2:
    if a.open or a.name in ("door0",):
        continue
    x0, y0, x1, y1 = a.poly.bounds
    nx, ny = max(1, round((x1 - x0) / 340)), max(1, round((y1 - y0) / 340))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            if not a.poly.buffer(-14).contains(Point(x, y)):
                x, y = a.poly.representative_point().coords[0]
            if any(z[2].open and z[0] <= a.z1 <= z[1] for z in w.heights(x, y)):
                continue
            w.light(round(x), round(y), round(a.z1 - (60 if a.name == "mill" else 26)), 120 if a.z0 < F else 200, (255, 214, 156))

w.marks, w.meta["lead"] = {}, {}
w.meta["allowed"] = 4000                                                        # one peephole of 3979: from the net lane over the bay down into the wheel pit
w.sounds = {"birds": (bed(("4-187769-A-14", "4-223127-A-14"), 58, 12, 1100, (9, 17)), True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True)}
for i, (n, x, y, z) in enumerate((("birds", 4, 14, 230), ("birds", 16.6, 31, 230), ("birds", 36, 24, 230), ("drip", 19.7, 20.4, G + 60), ("drip", 33.4, 10.4, G + 80))):
    w.sound(f"bed{i}", n, (*w.P(x * 128, y * 128), z), 4 if n == "drip" else LARGE, 2)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
SUN = (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p))
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", SUN, light=1.02, haze=(206, 220, 228))
tide.seasky(w.out / "gfx" / "env", w.sky, SUN)
