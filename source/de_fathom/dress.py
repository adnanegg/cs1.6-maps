"""What stands in the station, in the sea and in the wreck. Positions are in cells of 128 units."""
import random
from shapely.ops import unary_union
import lofoten as N
import medina as M
import sitemarks as K
import waysigns

rnd = random.Random(11)
D_ = Dress(w)
D_.frail = {"chair": (1, 25)}
w.loose = []
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 300, 260, 900, 440
w.chop(320)
w.add("crate", M.pic("crate"), 1)



def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(x0 * 128, y0 * 128), z0, *w.P(x1 * 128, y1 * 128), z1, tex, m.detail if to is None else to)


def slab(pts, z0, z1, tex, to=None):
    m.hull([(*w.P(x * 128, y * 128), z) for x, y in pts for z in (z0, z1)], tex, m.detail if to is None else to)


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def crate(x, y, s=64, z=0):
    w.crate(*w.P(x * 128, y * 128), s, s, z)


def rail(x0, y0, x1, y1, z):
    """hand rail with posts: two bars, one can shoot through and not fall through"""
    L = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    t = 1.5 / 128
    for h in (18, 37):
        slab([(x0 + uy * t, y0 - ux * t), (x1 + uy * t, y1 - ux * t), (x1 - uy * t, y1 + ux * t), (x0 - uy * t, y0 + ux * t)], z + h, z + h + 3, "yellow")
    k = max(1, round(L / 1.1))
    for i in range(k + 1):
        x, y = x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k
        B(x - t, y - t, z, x + t, y + t, z + 40, "yellow")


def flight(x0, y0, x1, y1, z0, z1, wide, tex="plate"):
    """open steel stairs from (x0, y0, z0) up to (x1, y1, z1) between two cheeks; wide in units"""
    n = round((z1 - z0) / 8)
    L = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    h = wide / 256
    p = lambda t, s: (x0 + (x1 - x0) * t - uy * h * s, y0 + (y1 - y0) * t + ux * h * s)  # noqa: E731
    for i in range(n):
        a, b = i / n, (i + 1.02) / n
        slab([p(a, -.98), p(b, -.98), p(b, .98), p(a, .98)], max(z0, z0 + 8 * i - 1), z0 + 8 * (i + 1), {"*": "steel", "top": tex})
    for s in (-1, 1):
        g = [(*w.P(x * 128, y * 128), z) for q in (s, s * (1 + 8 / wide)) for t, zs in ((0, (z0, z0 + 10)), (.06, (z0, z0 + 10 + (z1 - z0) * .06)), (1, (z1 - 14, z1 + 10))) for x, y in (p(t, q),) for z in zs]
        m.hull(g, "steel", m.detail)


def wall(x0, y0, x1, y1, z1, tex, z0=0):
    """partition, 10 thick"""
    L = math.dist((x0, y0), (x1, y1))
    nx, ny = -(y1 - y0) / L * 5 / 128, (x1 - x0) / L * 5 / 128
    slab([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], z0, z1, tex)


def dresser(name, x, y, L, D, z1, seed, wide):
    """beams and pipes under a ceiling; L, D in cells"""
    a, b, yaw = (L, D, 0) if L >= D else (D, L, 90)
    w.model("trunk" + name, lambda: deep.trunking(a * 128 - 4, b * 128 - 4, seed, wide=wide), *w.P(x * 128, y * 128), z1 - .5, yaw)


def pane(pts, z0, z1, amount=40):
    """thick window glass that holds"""
    b = []
    slab(pts, z0, z1, "pane", b)
    m.ent("func_wall", b, rendermode=2, renderamt=amount, zhlt_lightflags=0)


# ------------------------------------------------------------ the sea, its tunnels, its bells
O = deep.Sea(w, S_)
O.tube("west tunnel", [(x * 128, y * 128, z) for x, y, z in ((11.3, 7.82, 0), (11.75, 7.95, 0), (13.9, 9.3, -136), (17.6, 12.4, -136), (19.45, 14.12, -40), (20.95, 14.98, 0), (21.3, 15.15, 0))])
O.tube("south tunnel", [(x * 128, y * 128, z) for x, y, z in ((29.65, 12.68, 0), (30.05, 12.15, 0), (31.7, 11.5, -72), (33.4, 10.7, -128), (35.2, 9.6, -72), (36.4, 8.6, 0), (36.4, 8.2, 0))])
O.tube("east tunnel", [(x * 128, y * 128, z) for x, y, z in ((45, 12.8, 0), (45, 12.45, 0), (45, 10.55, -92), (45, 8.6, 0), (45, 8.2, 0))])
bell = lambda: deep.airbell()  # noqa: E731
w.middle["airbell"] = w.simple["airbell"] = deep.airbell(far=True)
for x, y, z in ((15.2, 17, -130), (25.4, 10.1, -120)):
    X, Y = w.P(x * 128, y * 128)
    w.model("airbell", bell, X, Y, z, 0)
    O.pocket([(X - 46, Y - 46), (X + 46, Y - 46), (X + 46, Y + 46), (X - 46, Y + 46)], [z] * 4, [z + 104] * 4)
    for i in range(8):
        a, b = i / 8 * math.tau, (i + 1) / 8 * math.tau
        w.ghosthull([(round(X + r * math.cos(t)), round(Y + r * math.sin(t)), z + h) for r in (70, 80) for t in (a, b) for h in (2, 104)])
    w.ghosthull([(round(X + 70 * math.cos(i / 8 * math.tau)), round(Y + 70 * math.sin(i / 8 * math.tau)), z + h) for i in range(8) for h in (104, 118)])
    w.light(X, Y, z + 80, 170, (255, 214, 140))
for a in w.areas2:
    n = a.name.rstrip("0123456789")
    if n in ("basin", "trench"):
        O.water(n, a.poly.buffer(3, join_style=2), a.z0, SKY)
    elif n in ("dock cave", "sea cave", "under the keel"):
        O.water(n, a.poly, a.z0, a.z1)
    elif n in ("dock pool", "pool", "hold pool"):
        O.water(n, a.poly, a.z0, BELOW, top=True)
O.pour()

# windows: frames and thick glass
for y0 in (18.4, 21.2):
    X = 10.62
    pane([(X, y0), (X + .05, y0), (X + .05, y0 + 1.7), (X, y0 + 1.7)], 34, 152)
    for y in (y0, y0 + .82, y0 + 1.62):
        B(X - .06, y, 34, X + .1, y + .08, 152, "yellow")
pane([(33.6, 13.1), (37.8, 13.1), (37.8, 13.15), (33.6, 13.15)], 30, 140)
for x in (33.6, 34.98, 36.38, 37.72):
    B(x, 13.02, 30, x + .08, 13.2, 140, "yellow")

# ------------------------------------------------------------ dock
box = lambda q, k=.86: (*[v * k for v in q.bounds()[0][:2]], 0, *[v * k for v in q.bounds()[1][:2]], q.bounds()[1][2] * .94)  # noqa: E731
bathy, ball = deep.unslab(A.thing("sk_bathysphere", 620, 150, size=512, light=1.15), 7), deep.unslab(A.thing("sk_divingbell", 520, 150, size=512, light=1.0), 7)
at("divingbell", lambda: ball, 7.4, 3, 0, 140, (54, 54, 78))
for x0, y0, x1, y1 in ((5.75, 4.35, 8.85, 4.5), (5.75, 7.1, 8.85, 7.25), (5.75, 4.5, 5.9, 7.1), (8.7, 4.5, 8.85, 7.1)):            # yellow kerb of the pool
    B(x0, y0, 0, x1, y1, 10, {"*": "yellow"})
w.rungs(7.3 * 128, 5.8 * 128, 180, -120, 0, 44)
for x, y, s, z in ((1.75, 7.9, 64, 0), (2.3, 7.95, 64, 0), (1.85, 7.9, 48, 64), (8.7, 1.8, 64, 0), (5.6, 1.75, 64, 0), (5.6, 2.3, 48, 0), (9, 8, 48, 0)):
    crate(x, y, s, z)
bottle = lambda: deep.unslab(A.thing("sk_oxytank", 300, 60, size=256, light=1.1), 5, 7)  # noqa: E731
genset = lambda: A.thing("portable_generator", 400, 64, size=256, light=1.2)  # noqa: E731
stack = lambda: deep.tanks()  # noqa: E731
chest = lambda: A.thing("metal_tool_chest", 500, 60, size=256)  # noqa: E731
w.middle["toolchest"] = w.simple["toolchest"] = A.thing("metal_tool_chest", 260, 60, size=128, body=("clump", 40))
rack = lambda: L.shelves()  # noqa: E731
import lunar as L  # noqa: E402
bench = lambda: A.thing("metal_office_desk", 500, 96, size=256, light=1.2)  # noqa: E731
w.middle["bench"] = w.simple["bench"] = A.thing("metal_office_desk", 200, 96, size=128, body=("clump", 26), light=1.2)
w.indoor = True
for x, y, z, yaw in ((2.5, 12.6, 0, 180), (3.3, 12.6, 0, 180), (6.9, 10.9, 0, 270)):
    at("shelves", rack, x, y, z, yaw, (24, 11, 92))
for x, y, yaw in ((5.4, 12.5, 30), (6.8, 12.2, 200), (1.8, 2.6, 80)):
    at("bottle", bottle, x, y, 0, yaw, (8, 8, 54))
# battery room and pipe way
at("tanks", stack, 17.9, 2.2, 0, 90, (64, 58, 84)), at("genset", genset, 16.6, 3.5, 0, 180, (32, 22, 42)), at("genset", genset, 18.9, 3.5, 0, 180, (32, 22, 42))
crate(19.6, 3.3, 64), crate(18.6, 1.2, 64)

# ------------------------------------------------------------ algae farm: glass columns to fight around
column = lambda: deep.algae(176, 34)  # noqa: E731
w.middle["algae"] = w.simple["algae"] = deep.algae(176, 34, far=True)
for x, y in ((3.6, 19.2), (5.4, 19.9), (7.2, 19.2), (3.4, 21.6), (5.6, 22.2), (7.3, 21.5)):
    at("algae", column, x, y, 0, rnd.randrange(360), (30, 30, 176))
    X, Y = w.P(x * 128, y * 128)
    w.light(X + 44, Y + 44, 70, 70, (170, 255, 150))
at("bench", bench, 2.9, 23.9, 0, 0, (46, 21, 29)), at("shelves", rack, 4.4, 24.15, 0, 180, (24, 11, 92)), crate(8.5, 17.9, 64), crate(2.6, 17.9, 64)

# ------------------------------------------------------------ A: moon pool, gallery, catwalk, bathysphere on the hook
P_ = {"*": "steel", "top": "plate"}
with w.drawn("gallery"):
    slab([(18.4, 25.6), (25.1, 25.6), (25.1, 26.95), (18.4, 26.95)], UP - 10, UP, P_)
    B(20.2, 26.95, UP - 8, 20.72, 33.2, UP, P_), B(19.3, 33.2, UP - 8, 21.7, 34.4, UP, P_)
    flight(16.35, 26.2, 18.4, 26.2, 0, UP, 100)
    for x, y in ((19.4, 26.8), (22.6, 26.8), (24.9, 26.8), (19.5, 33.4), (21.5, 33.4)):
        B(x - .06, y - .06, 0, x + .06, y + .06, UP - 8, "steel")
    rail(18.4, 26.92, 20.18, 26.92, UP), rail(20.74, 26.92, 25.1, 26.92, UP), rail(20.2, 27, 20.2, 33.2, UP), rail(20.72, 27, 20.72, 33.2, UP), rail(19.32, 33.22, 20.18, 33.22, UP), rail(20.74, 33.22, 21.68, 33.22, UP), rail(21.68, 33.25, 21.68, 34.35, UP)
    B(15.1, 30.1, 262, 25.9, 30.7, 288, "yellow"), B(21.6, 30.26, 236, 22.2, 30.54, 262, "steel")
D_.freeladder(19.28 * 128, 33.8 * 128, 0, UP, 180)
for i in range(8):                                                                 # kerb round the pool
    q = [(18, 29.2), (18.6, 28.6), (22.4, 28.6), (23, 29.2), (23, 31.6), (22.4, 32.2), (18.6, 32.2), (18, 31.6)]
    a, b = q[i], q[(i + 1) % 8]
    o = lambda p: (20.5 + (p[0] - 20.5) * 1.055, 30.4 + (p[1] - 30.4) * 1.075)  # noqa: E731
    slab([a, b, o(b), o(a)], 0, 10, "yellow")
X, Y = w.P(21.9 * 128, 30.4 * 128)
w.model("bathysphere", lambda: bathy, X, Y, 34, 200)
w.ghosthull([(round(X + r * math.cos(i / 8 * math.tau)), round(Y + r * math.sin(i / 8 * math.tau)), z) for i in range(8) for r, z in ((46, 34), (62, 90), (30, 150))])
m.box(X - 2, Y - 2, 156, X + 2, Y + 2, 236, "steel", m.detail)
w.rungs(20.5 * 128, 30.4 * 128, 180, -120, 0, 44), w.rungs(20.5 * 128, 30.4 * 128, 0, -120, 0, 44)
cargo = lambda: A.thing("sk_cargocrate", 0, 74, size=256, light=1.3)  # noqa: E731
for x, y, z, yaw in ((16.2, 32.3, 0, 0), (24.9, 31.9, 0, 90), (25.2, 27.7, 0, 10), (16.9, 28, 0, 80)):
    at("cargo", cargo, x, y, z, yaw, box(cargo(), 1))
for x, y, s, z in ((17, 33.9, 64, 0), (17.55, 33.9, 64, 0), (17.2, 33.9, 48, 64), (23.6, 33.9, 64, 0), (24.2, 33.8, 64, 0), (25.4, 30.6, 64, 0), (15.5, 31.2, 64, 0), (22.8, 27.5, 64, 0), (19, 27.5, 48, 0)):
    crate(x, y, s, z)
at("shelves", rack, 22.6, 34.2, 0, 180, (24, 11, 92)), at("bottle", bottle, 24.9, 34, 0, 100, (8, 8, 54)), at("bottle", bottle, 15.4, 27.6, 0, 30, (8, 8, 54))
pump = lambda: A.thing("sk_rustypump", 400, 104, size=256, body=("clump", 30))  # noqa: E731
for x, y, yaw in ((19.9, 23.2, 0), (21.6, 23.4, 90), (21.3, 21.95, 0)):
    at("pump", pump, x, y, 0, yaw, (32, 16, 96))
at("toolchest", chest, 19.3, 21.8, 0, 90, (28, 15, 36))

# ------------------------------------------------------------ atrium: ring, stairs, dome
w.indoor = False
ring = lambda r: ngon(27, 17.5, r)  # noqa: E731
q0, q1 = ring(4.3), ring(3.15)
with w.drawn("ring"):
    for i in range(8):
        j = (i + 1) % 8
        slab([q0[i], q0[j], q1[j], q1[i]], UP - 10, UP, P_)
        c = [(27 + (q[0] - 27) * 1.01, 17.5 + (q[1] - 17.5) * 1.01) for q in (q1[i], q1[j])]
        if i != 5:
            rail(*c[0], *c[1], UP)
        x, y = (27 + (q1[i][0] - 27) * 1.03, 17.5 + (q1[i][1] - 17.5) * 1.03)
        B(x - .07, y - .07, 0, x + .07, y + .07, UP - 10, "steel")
    x0, x1, y = 27.95, 26.0, 15.0
    flight(x0 + .3, y, x1 + .3, y, 0, UP, 78)
    B(25.2, 14.55, UP - 10, 26.32, 15.32, UP, P_)
    rail(25.25, 15.3, 26.3, 15.3, UP)
rib = lambda: deep.domerib(4.28 * 128, 90, 0, 120)  # noqa: E731
for i in range(8):
    w.model("domerib", rib, *w.P(27 * 128, 17.5 * 128), 326, i * 45 + 22.5)
at("divehelp", lambda: A.thing("sk_coralreef", 520, 190, size=512, light=1.15), 27.2, 17.9, 8, 30, (62, 62, 120))
slab(ngon(27.2, 17.9, .95), 0, 26, {"*": "steel", "top": "seabed"})
for x, y, s in ((24.2, 19.4, 64), (29.6, 15.2, 64), (29.9, 19.2, 48)):
    crate(x, y, s)
w.indoor = True
at("cargo", cargo, 24.1, 17.9, 0, 80, box(cargo(), 1)), at("cargo", cargo, 27.6, 20.7, 0, 5, box(cargo(), 1))

# ------------------------------------------------------------ canteen, bunks, workshop, control room
chair = lambda: A.thing("SchoolChair_01", 120, 38)  # noqa: E731
for x, y in ((34.2, 17.4), (37, 16.2)):
    at("bench", bench, x, y, 0, 0, (46, 21, 29))
    for dx, dy, yaw in ((-.2, -.42, 180), (.22, .42, 10)):
        at("chair", chair, x + dx, y + dy, 0, yaw, (10, 10, 20))
at("shelves", rack, 33.4, 18.95, 0, 180, (24, 11, 92)), crate(38.4, 18.8, 48), crate(33, 15.2, 64)
bunk = lambda: N.bunk()  # noqa: E731
for x, yaw in ((34, 180), (37.2, 0)):
    at("bunk", bunk, x, 22.9 if yaw else 20.3, 0, yaw, (-75, 0, 0, 75, 62, 100))
at("shelves", rack, 33.4, 20.4, 0, 0, (24, 11, 92))
for x, y, yaw in ((30, 27, 0), (32, 31, 180)):
    at("bench", bench, x, y, 0, yaw, (46, 21, 29))
at("toolchest", chest, 28.8, 27.2, 0, 90, (28, 15, 36)), at("shelves", rack, 29.6, 31.15, 0, 180, (24, 11, 92)), at("cargo", cargo, 31.2, 29.1, 0, 60, box(cargo(), 1)), crate(33.3, 27.1, 64), crate(33.4, 30.9, 64), crate(28.9, 30.9, 48)
with w.drawn("dais"):
    slab([(44.4, 24.7), (46.4, 24.7), (46.4, 30.9), (44.4, 30.9)], 0, 48, {"*": "command", "top": "plate"})
    for y0 in (25.2, 29.4):
        for i in range(5):
            B(44.4 - (5 - i) * .11, y0, 0, 44.4 - (4 - i) * .11, y0 + 1, 8 * (i + 1), {"*": "steel", "top": "plate"})
    rail(44.44, 26.25, 44.44, 29.35, 48)
desk = lambda: A.thing("sk_oldpanel", 340, 80, size=256, light=1.2)  # noqa: E731
w.middle["oldpanel"] = w.simple["oldpanel"] = A.thing("sk_oldpanel", 340, 80, size=128, light=1.2)      # with fewer it tears
for x, y, yaw in ((40, 31.55, 180), (40.9, 31.55, 180), (43.4, 31.55, 180)):
    at("oldpanel", desk, x, y, 0, yaw + 180, (32, 17, 46))
for y in (25.6, 26.3, 27, 28.6, 29.3, 30):                                         # the desks of the watch stand on a raised deck
    at("oldpanel", desk, 45.95, y, 48, 270, (32, 17, 46))
at("tanks", stack, 39.1, 25.6, 0, 90, (64, 58, 84))
at("bench", bench, 41.1, 24, 0, 0, (46, 21, 29)), crate(39, 24.2, 64), crate(39.1, 31.1, 64), crate(39.7, 24.1, 48)
crate(43.15, 18, 48), crate(44.2, 21.4, 48)

# ------------------------------------------------------------ partitions: no room is one bare box, no door looks straight into the next
wall(5.1, 1.4, 5.1, 2.7, 236, "dock"), wall(5.1, 6.4, 5.1, 8.4, 236, "dock")
wall(34, 14.8, 34, 16.1, 144, "galley"), wall(36.7, 17.5, 36.7, 19.2, 144, "galley"), wall(36.7, 17.5, 38, 17.5, 40, {"*": "galley", "top": "steel"})
wall(34.7, 21.8, 34.7, 23, 136, "teal"), wall(36, 20.2, 36, 21.4, 136, "teal")
wall(31, 28.15, 31, 31.4, 150, "galley")
wall(40.4, 23.4, 40.4, 25.2, 236, "command"), wall(42.3, 30.2, 42.3, 32, 236, "command")
at("stove", lambda: A.thing("electric_stove", 300, 46, size=256), 37.9, 18.95, 0, 270, (15, 17, 46))
w.middle["stove"] = w.simple["stove"] = A.thing("electric_stove", 200, 46, size=128, body=("clump", 30))
row = lambda: deep.lockers()  # noqa: E731
for x in (3.3, 3.87, 4.44, 5.01):
    for y, yaw in ((11.5, 0), (11.5, 180)):
        at("lockers", row, x, y, 0, yaw, (-36, 0, 0, 36, 20, 88))
at("tanks", stack, 20.9, 22.9, 0, 0, (64, 58, 84)), at("tanks", stack, 45, 5, 0, 0, (64, 58, 84)), at("genset", genset, 29.7, 26.95, 0, 0, (32, 22, 42))
for i, (x, y, L, D, z1) in enumerate(((5.4, 4.9, 8, 7, 236), (4.6, 11.45, 5.2, 2.9, 136), (5.6, 20.9, 6.8, 7, 196), (20.5, 30, 9, 8.8, 296), (21.15, 23, 4.5, 3.2, 140), (35.7, 17, 6.2, 4.4, 144), (35.3, 21.6, 5.4, 2.8, 136), (42.2, 27.7, 6.4, 8.6, 236), (31.1, 29, 5.4, 4.8, 150), (17.9, 2.35, 4.6, 3.1, 140))):
    long = max(L, D) * 128
    dresser(str(i), x, y, L, D, z1, i + 1, long / max(1, round(long / 400)))

# ------------------------------------------------------------ B: the hold, its lorry, its hole
for x0, y0, x1, y1 in ((38.45, 5.05, 40.95, 5.2), (38.45, 7, 40.95, 7.15), (38.45, 5.2, 38.6, 7), (40.8, 5.2, 40.95, 7)):
    B(x0, y0, 0, x1, y1, 10, {"*": "hull"})
w.rungs(39.7 * 128, 6.1 * 128, 180, -120, 0, 44)
lorry = lambda: deep.unslab(A.thing("sk_rusttruck", 700, 250, size=512, light=1.1), 30, flat=True)  # noqa: E731
q = lorry().bounds()
at("lorry", lorry, 35.9, 3.4, 0, 14, (q[0][0] * .95, q[0][1] * .8, 20, q[1][0] * .95, q[1][1] * .8, 58), [(q[0][0] * .93, q[0][1] * .7, 58, q[0][0] * .5, q[1][1] * .7, 104)])
for x, y, z, yaw in ((40.6, 1.95, 0, 0), (40.6, 2.55, 0, 0), (40.6, 2, 72, 0), (33.7, 4.6, 0, 90), (37.6, 7.1, 0, 0), (45.9, 6.7, 0, 0)):
    at("cargo", cargo, x, y, z, yaw, box(cargo(), 1))
for x, y, s, z in ((33.5, 1.9, 64, 0), (34.05, 1.9, 64, 0), (33.5, 1.9, 48, 64), (38.8, 1.8, 64, 0), (38.3, 1.8, 48, 0), (34.6, 7.1, 64, 0), (37.9, 4.4, 48, 0), (30.4, 6.2, 64, 0), (31.4, 4.5, 64, 0), (29.8, 2.4, 48, 0), (43.3, 6.9, 64, 0)):
    crate(x, y, s, z)
at("tanks", stack, 45.3, 2.5, 0, 90, (64, 58, 84)), at("genset", genset, 46.4, 6.6, 0, 270, (32, 22, 42)), at("pump", pump, 43.6, 5.2, 0, 90, (32, 16, 96)), at("pump", pump, 46.5, 4.4, 0, 90, (32, 16, 96))
with w.drawn("frames"):                                                            # ribs of the hull and beams under the deck
    for x in (34.6, 36.9, 39.4):
        B(x - .07, 1.4, 190, x + .07, 7.6, 208, "rustceil")
        for y0, y1 in ((1.4, 1.52), (7.48, 7.6)):
            if not (x == 36.9 and y0 > 5):
                B(x - .07, y0, 0, x + .07, y1, 190, "rustceil")
w.indoor = False

for x, y, yaw in ((33.4, 5.4, 20), (43.6, 6.4, 80), (30, 3.4, 110)):
    at("cargo", cargo, x, y, DECK, yaw, box(cargo(), 1))
w.indoor = True
for x, y, yaw in ((35, 6.1, 70), (30.6, 4.1, 30), (3.2, 2.5, 80), (4.3, 2.3, 10)):
    at("cargo", cargo, x, y, 0, yaw, box(cargo(), 1))
at("tanks", stack, 29.1, 4.2, 0, 90, (64, 58, 84)), at("pump", pump, 40.9, 7.3, 0, 0, (32, 16, 96))
crate(37.9, 5.6, 64), crate(35.6, 6.5, 48), crate(31.2, 3.2, 48)
w.indoor = False
# ------------------------------------------------------------ on the bottom of the sea
reef = lambda: A.thing("sk_coralreef", 420, 170, size=512, light=1.2)  # noqa: E731
w.middle["reef"] = w.simple["reef"] = A.thing("sk_coralreef", 150, 170, size=256, light=1.2)
for x, y, yaw in ((12.7, 13.2, 0), (18.6, 9.2, 130), (18.8, 17.2, 240), (24, 9.4, 60), (29.6, 9.2, 200), (39.4, 12, 310), (42.4, 9.4, 90), (15.9, 6, 30), (13.4, 21.4, 70), (14.7, 21.9, 190), (12, 19.8, 300)):
    at("reef", reef, x, y, S_ - 24, yaw, (54, 54, 60))
at("anchor", lambda: A.thing("sk_anchor", 300, 120, size=256, light=1.1), 32.2, 9.3, S_ - 6, 60)
for i in (1, 2, 3):
    w.middle[f"kelp{i}"] = w.simple[f"kelp{i}"] = deep.weed(i, 250, far=True)
free = unary_union([a.poly for a in w.areas2 if a.name.startswith(("basin", "trench"))]).buffer(-34)
busy = unary_union([Polygon(d[0]).buffer(60) for d in O.dry])
kelps, n_ = [], 0
for _ in range(900):                                                               # weed along the foot of the rock, never in the middle
    x0, y0, x1, y1 = free.bounds
    p = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
    if not free.contains(Point(p)) or busy.contains(Point(p)) or free.boundary.distance(Point(p)) > 100 or any(math.dist(p, q) < 230 for q in kelps):
        continue
    kelps.append(p)
    i = 1 + n_ % 3
    w.model(f"kelp{i}", lambda i=i: deep.weed(i, 250), *p, S_, rnd.randrange(360))
    n_ += 1
print("kelp:", n_)
shoal = lambda: deep.swim(A.thing("sk_fishschool", 220, 170, size=128, light=1.2), 210, 26)  # noqa: E731
shark = lambda: deep.swim(A.thing("sk_reefshark", 260, 190, size=256, light=1.1), 330, 38, -1)  # noqa: E731
X, Y = w.P(15.6 * 128, 13.4 * 128)
w.model("shoal", shoal, *w.P(17 * 128, 15.6 * 128), 40, 0), w.model("shoalb", shoal, *w.P(27 * 128, 17.5 * 128), 392, 90), w.model("shoalc", lambda: deep.swim(A.thing("sk_fishschool", 220, 150, size=128, light=1.2), 150, 20), *w.P(39.6 * 128, 10.7 * 128), 40, 0)
w.model("shark", shark, X, Y, 170, 0)

# ------------------------------------------------------------ marks and signs
D_.site("A", deep.pipes_a, 0, 60, 108, 118, eye=(500, 0)), D_.site("B", deep.portholes_b, 180, 84, 84, 112)
AA, BB = ("", "POOL", "A"), ("", "HOLD", "B")
for x, y, deg, z, rows in ((8.2, 3.4, 0, 0, ((BB, 0),)), (3.4, 6.6, 90, 0, ((AA, 90),)), (6, 23, 90, 0, ((AA, 60),)), (27, 18.6, 90, 0, ((AA, 120), (BB, 290))), (40, 27.4, 200, 0, ((AA, 180), (BB, 290))), (36, 17.6, 270, 0, ((BB, 0),)), (43, 16.6, 0, 0, ((BB, 330),))):
    try:
        D_.sign(waysigns.make("fathom"), x * 128, y * 128, deg, z + 90, [(*a, to) for a, to in rows])
    except (SystemExit, AssertionError) as e:
        print("WARNING, no sign:", x, y, e)

# ------------------------------------------------------------ lamps
w.add("lampcase", F_.dyed("rusty_painted_metal", (110, 114, 118), 32, 32), 1)
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    n = a.name.rstrip("0123456789")
    if a.open or n in ("door", "farm window", "canteen window", "dock pool", "pool", "hold pool", "canyon stub dock", "canyon stub west", "canyon stub south", "hull door west", "hull door east"):
        continue
    if a.base and int(a.name[-1]) % 3 != 1:
        continue
    if a.z0 < -200:                                                            # caves under water: one cool lamp each
        w.light(*map(round, a.poly.centroid.coords[0]), round(a.z1 - 30), 190, (120, 220, 230))
        continue
    nx, ny = max(1, round((x1 - x0) / 400)), max(1, round((y1 - y0) / 400))
    old = n in ("hold", "engine room", "forepeak", "bow way", "ballast way")
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            if not a.poly.buffer(-34).contains(Point(x, y)):
                x, y = a.poly.centroid.coords[0]
            if any(z[2].open and z[0] <= a.z1 <= z[1] for z in w.heights(x, y)) or a.base and i + j:
                continue
            X, Y = round(x), round(y)
            w.light(X, Y, round(a.z1 - (30 if not a.base else a.base / 2 + 30)), (150 if a.base else 235) + 40 * (a.z1 - a.z0 > 200), (255, 196, 132) if old else (255, 236, 206))
            if not a.base:
                m.box(X - 40, Y - 9, a.z1 - 5, X + 40, Y + 9, a.z1, {"*": "lampcase", "bottom": "glow"}, m.detail)
for i in range(8):                                                             # round the atrium, under the ring and above it
    a = i * math.tau / 8
    X, Y = w.P((27 + 3.6 * math.cos(a)) * 128, (17.5 + 3.6 * math.sin(a)) * 128)
    w.light(X, Y, UP - 34, 130, (255, 232, 196))
    if i % 2:
        w.light(X, Y, 250, 170, (255, 232, 196))
for pts in ([(12.8, 8.6, -20), (15.7, 10.9, -46), (18.6, 13.4, 10)], [(31.2, 12, 40), (33.4, 10.7, -36), (35.8, 9, 40)], [(45, 11.6, 40), (45, 9.6, 30)]):          # in the tunnels: warm light behind the glass
    for x, y, z in pts:
        w.light(*w.P(x * 128, y * 128), z, 190, (255, 220, 160))
for x, y, z in ((13.2, 14.6, -150), (17.6, 7.6, -120), (24, 9.6, -20), (28.2, 10.6, -160), (41.6, 10.8, -140), (15.4, 20, -90)):
    w.light(*w.P(x * 128, y * 128), z, 240, (90, 190, 210))

for x, y in ((33.3, 15.6), (37.9, 18.2), (33.6, 22.4), (30, 30.6), (39.6, 24.6), (45, 24.2), (7.4, 7.7)):                # corners behind partitions
    w.light(*w.P(x * 128, y * 128), 110, 150, (255, 236, 206))
for x, y in ((10.4, 7.55), (22.3, 15.7), (29.3, 13.1), (36.4, 7.9), (45, 7.8)):      # the mouths of the tunnels
    w.light(*w.P(x * 128, y * 128), 84, 150, (255, 226, 170))
# ------------------------------------------------------------ sound: drops in the pools, water that rushes in
w.marks, w.meta["lead"] = {}, {}
w.meta["water"], w.meta["tight"] = -60, 12
w.meta["allowed"] = 5600                                                        # through the glass one looks along the whole canyon
w.sounds = {"drip": (M.bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True)}
for i, (x, y, z) in enumerate(((7.3, 5.8, 60), (20.5, 30.4, 60), (39.7, 6, 60), (20.2, 23, 60))):
    w.sound(f"bed{i}", "drip", (*w.P(x * 128, y * 128), z), 4, 2)
deep.seasky(w.out / "gfx" / "env", w.sky)
