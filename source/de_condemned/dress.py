"""What stands, hangs, sounds and falls in de_condemned. Positions in cells of 128 units."""
import random
import estate as E
import medina as M
import silk as Z
import soviet as V
import venice as N
import waysigns
from gadgets import LARGE, MEDIUM, ONCE, SILENT
from medina import bed

rnd = random.Random(66)
D_ = Dress(w, dict(sofa=82, digger=520, boiler=120, loo=60, bench=40, sign=60, skip=40, bed=80, table=60))
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 300, 240, 640, 440
w.chop(300)
D_.frail = {"chair": (1, 15), "barrel": (2, 40)}
w.loose = []
w.add("crate", M.pic("crate"), 1)
c_ = lambda v: v * 128  # noqa: E731


def W(x, y):
    return w.P(c_(x), c_(y))


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, c_(x), c_(y), z, yaw, box, more)


def crate(x, y, s=64, z=None):
    X, Y = W(x, y)
    w.crate(X, Y, s, s, w.ground(X, Y)[0] if z is None else z)


def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*W(x0, y0), z0, *W(x1, y1), z1, tex, m.detail if to is None else to)


# ------------------------------------------------------------ the two blasts (blasts.py). horn -> five seconds -> boom -> it lands
K_ = blasts.Blasts(w, (*W(-1.5, 40), -280))
for i, sec in ((1, FIRST), (2, SECOND)):
    K_.after(sec - WARN, f"horn{i}")
    K_.relay(f"horn{i}", f"warn{i}"), K_.relay(f"warn{i}", f"boom{i}", WARN), K_.relay(f"boom{i}", f"land{i}", .85)
    K_.relay(f"warn{i}", f"lamp{i}"), K_.relay(f"boom{i}", f"lamp{i}")
K_.works()
taken = D_.taken


def panel(n, name, x0, x1, y, z, tall, out, skin, back, bits=1):
    """A piece of front from x0 to x1 that falls over its foot. y: the wall, out: 1 it falls north, -1 south. skin: outside, back: what one walks on afterwards. Returns the edges in the world"""
    X0, Y = W(x0, y)
    X1, _ = W(x1, y)
    b = []
    a, c = sorted((Y + out * 2, Y + out * 14))
    m.box(X0 - 8, a, z, X1 + 8, c, z + tall, {"south": skin if out < 0 else back, "north": skin if out > 0 else back, "*": "broken"}, b)
    taken.append(((X0 + X1) / 2, Y, (X1 - X0) / 2 + 12, z - 6, z + tall + 4))
    return X0, X1, Y, b


# 1. south wall of the middle block: becomes a ramp from the south yard up to flat 5
X0, X1, Y, b = panel(1, "ramp", 17, 19.2, 16.9, UP, 322, -1, "brick", "ghost")
K_.turning("boom1", b, ((X0 + X1) / 2, Y - 2, UP - 3), 116.4, "x")
b = []
m.hull([(x, *p) for x in (X0 - 8, X1 + 8) for p in ((Y, UP), (Y, UP - 14), (Y - 290, 0), (Y - 290, -12))], {"top": "ghost", "*": "broken"}, b)
K_.landed("land1", b, 170)
b = []
m.box(X0, Y + 4, UP, X1, Y + 16, UP + 108, {"north": "pyellow", "*": "NULL"}, b)
K_.crumbles("boom1", b)
m.box(X0 - 6, Y - 2, UP + 109, X1 + 6, Y, UP + 312, {"south": "ghost", "*": "NULL"}, m.detail)
K_.press("boom1", X0, Y - 280, X1, Y - 16, 0, HIGH - 8)
# the way up the stairs of the middle block is gone with it
b = []
a, c = W(22.9, 21.1), W(23.7, 22.1)
m.box(a[0], a[1] + 30, 0, c[0], c[1] - 20, 108, "broken", b)
K_.landed("land1", b, 124, closer=True)
# the chimney of the boiler house falls along the south yard, and takes a piece of the wall with it
CX, CY = W(21.75, 12.2)
CH, R0, R1 = 470, 44, 31
ring = lambda r, n=8: [(r * math.cos((i + .5) * math.tau / n), r * math.sin((i + .5) * math.tau / n)) for i in range(n)]  # noqa: E731
b = []
for z0, z1 in ((0, 235), (235, CH)):
    r = [R0 + (R1 - R0) * z / CH for z in (z0, z1)]
    m.hull([(round(CX + u), round(CY + v), z) for q, z in zip(r, (z0, z1)) for u, v in ring(q)], {"top": "broken", "bottom": "broken", "*": "stack"}, b)
K_.turning("boom1", b, (CX - R0, CY, 0), 90, "y", True)
b = []
HX = CX - R0
for z0, z1 in ((0, 150), (156, 330), (338, CH)):                                  # it breaks in three
    r = [R0 + (R1 - R0) * z / CH for z in (z0, z1)]
    m.hull([(round(HX - z), round(CY + u + (5 if z0 == 156 else 0)), round(q * .98 + v)) for q, z in zip(r, (z0, z1)) for u, v in ring(q)], {"east": "broken", "west": "broken", "*": "stack"}, b)
K_.landed("land1", b, 110, closer=True)
b = []
m.box(CX - 38, CY - 38, 0, CX + 38, CY + 38, CH - 10, "NULL", b)
K_.crumbles("boom1", b)
K_.press("boom1", HX - CH + 10, CY - 36, HX - 10, CY + 36, 0, HIGH - 8)
b = []
a, c = W(22.2, 11.4), W(23.5, 11.4)
m.box(a[0], a[1] - 18, 0, c[0], a[1], 120, {"north": "redbrick", "south": "bricks_in", "*": "NULL"}, b)
K_.crumbles("boom1", b)
taken.append(((a[0] + c[0]) / 2, a[1], (c[0] - a[0]) / 2 + 8, 0, 132)), taken.append((CX, W(0, 11.4)[1], 52, 0, 480))
# 2. the south wall of the gutted hall falls flat into the gap
X0, X1, Y, b = panel(2, "wall", 18.75, 22.25, 26.8, 0, 318, -1, "brick", "ghost")
K_.turning("boom2", b, ((X0 + X1) / 2, Y - 2, 9), 90, "x")
b = []
m.box(X0 - 8, Y - 318, 0, X1 + 8, Y - 2, 12, {"top": "ghost", "*": "broken"}, b)
K_.landed("land2", b, 40)
b = []
m.box(X0, Y + 2, 0, X1, Y + 16, 128, {"north": "ghost", "*": "NULL"}, b)
K_.crumbles("boom2", b)
m.box(X0 - 6, Y - 2, 129, X1 + 6, Y, 310, {"south": "ghost", "*": "NULL"}, m.detail)
K_.press("boom2", X0, Y - 310, X1, Y - 18, 0, HIGH - 8)
#    and the north wall of the middle block falls over the gap: a bridge from flat 4 to flat 7
X0, X1, Y, b = panel(2, "bridge", 16.7, 17.8, 24.2, UP, 333, 1, "brick", "ghost")
K_.turning("boom2", b, ((X0 + X1) / 2, Y + 2, UP - 3), 90, "x", True)
b = []
m.box(X0 - 8, Y, UP - 12, X1 + 8, W(0, 26.8)[1], UP, {"top": "ghost", "*": "broken"}, b)
K_.landed("land2", b, UP + 30)
K_.press("boom2", X0 - 8, Y + 16, X1 + 8, W(0, 26.8)[1] - 2, 0, HIGH - 8)
b = []
m.box(X0, Y - 16, UP, X1, Y - 4, UP + 108, {"south": "prose", "*": "NULL"}, b)
K_.crumbles("boom2", b)
m.box(X0 - 6, Y, UP + 109, X1 + 6, Y + 2, UP + 326, {"north": "ghost", "*": "NULL"}, m.detail)
taken.append((*W(17.25, 26.8), 84, UP - 20, UP + 130))
# what one hears and sees before
for i, spots, sound in ((1, ((18.1, 16.4, 300), (21.8, 11.7, 440)), (19.5, 14, 200)), (2, ((20.5, 26.4, 300), (17.2, 24.8, 330)), (20, 25.5, 200))):
    for x, y, z in spots:
        X, Y = W(x, y)
        m.ent("env_sprite", origin=(X, Y, z), targetname=f"lamp{i}", model="sprites/glow01.spr", rendermode=5, renderamt=190, rendercolor="255 130 40", renderfx=10, scale=.7, framerate=10, spawnflags=0)
        for k in range(3):                                                        # crumbs of mortar come down
            b = []
            q = (X - 60 + 60 * k, Y - 6, z - 60)
            m.box(q[0], q[1], q[2], q[0] + 12, q[1] + 12, q[2] + 12, "NULL", b)
            K_.crumbles(f"warn{i}", b)
    for nm, wav, vol in ((f"warn{i}", "horn", 4), (f"boom{i}", "fall", 8)):
        m.ent("ambient_generic", targetname=nm, origin=(*W(*sound[:2]), sound[2]), message=f"{w.name}/{wav}.wav", health=vol, pitch=100, spawnflags=LARGE | SILENT | ONCE)
    m.ent("env_shake", targetname=f"land{i}", origin=(*W(*sound[:2]), 40), amplitude=5, frequency=50, duration=.8, radius=1100)
# the detonators
for i, x, y, yaw in ((1, 14.1, 16.3, 20), (2, 15.4, 25.9, -60)):
    X, Y = at("detonator", blasts.detonator, x, y, 0, yaw)
    b = []
    m.box(X - 14, Y - 14, 0, X + 14, Y + 14, 40, "NULL", b)
    m.ent("func_button", b, target=f"horn{i}", wait=3, speed=50, lip=0, sounds=0, spawnflags=1, angles="-90 0 0")

# ------------------------------------------------------------ the yards
digger = lambda: A.thing("sk_excavb", 2600, 430, size=256)  # noqa: E731
at("digger", digger, 13.4, 19.2, 0, 60, (60, 62, 100), more=((60, -30, 90, 150, 30, 150),))
for x, y, a, full in ((29.6, 17.6, 80, 1), (25.4, 24.9, 90, 0), (4.2, 32, 60, 1), (19.4, 16.0 - 2.7, 0, 1), (36.9, 12.8, 80, 0)):
    at(f"skip{full}", lambda: E.skip(full=bool(full)), x, y, 0, a, (62, 32, 40))  # noqa: B023
loo = lambda: A.fit("sk_loo", 300, 48, 48, 100, at=(-24, -24, 0), size=128)  # noqa: E731
for x, y, a in ((29.9, 18.7, 270), (29.9, 19.2, 270), (3, 23, 180), (38.2, 24, 180)):
    at("loo", loo, x, y, 0, a, (24, 24, 100))
barrel = lambda: A.fit("Barrel_01", 160, 34, 34, 48, at=(-17, -17, 0), size=128)  # noqa: E731
for x, y in ((10.8, 25.4), (25.4, 15.6), (24.9, 22), (13.9, 11.9), (21.7, 8), (29.1, 4), (35.6, 33.2), (12.6, 30.2), (12, 9), (24.4, .7), (8.4, 6)):
    at("barrel", barrel, x, y, None, 0, (15, 15, 48))


def barrier(x, y, deg, L=128):
    """concrete barrier: broad foot, narrow top"""
    X, Y = W(x, y)
    a = math.radians(deg)
    q = lambda u, v: (round(X + u * math.cos(a) - v * math.sin(a)), round(Y + u * math.sin(a) + v * math.cos(a)))  # noqa: E731
    z = round(w.ground(X, Y)[0])
    m.hull([(*q(u, v), z + h) for u in (-L / 2, L / 2) for v, h in ((-14, 0), (14, 0), (-14, 6), (14, 6), (-6, 44), (6, 44))], "plinth", m.detail)


for q in ((6.6, 20.2, 60), (11.6, 23.4, 100), (25.6, 20.9, 90), (29.6, 20.6, 100), (32.2, 21.5, 80), (3, 25.6, 10), (7.2, 34.9, 80), (30.8, 40, 95), (33.4, 9.4, 80), (4.4, 9.2, 40), (16.6, 6.3, 80), (14.7, 13.7, 10), (25.8, 13.6, 90), (24, 25.4, 80), (35.4, 22.6, 90), (2.6, 16.6, 20)):
    barrier(*q)
for x, y, s in ((3.6, 16.2, 64), (4.1, 16.2, 48), (4.4, 22, 64), (2, 27, 64), (5.6, 32.6, 48), (11.4, 34.9, 64), (9.6, 38, 64), (12.9, 34.5, 64), (15.4, 40, 64), (18, 42.4, 64), (18.5, 42.4, 64), (23.6, 41.6, 64), (26, 39.2, 64), (21, 39.1, 48), (28.8, 40.9, 64), (34, 35.6, 64), (36.8, 30.4, 64), (31.6, 33.4, 64),
                (34.4, 16.4, 64), (34.9, 16.4, 48), (34.6, 23.6, 64), (38.4, 17, 64), (35.2, 9.2, 64), (32.2, 8.3, 64), (32.7, 8.3, 48), (6.2, 8, 64), (9.6, 5.9, 64), (12.8, 6.4, 64), (18.4, 5.6, 64), (15.2, 3.4, 64), (19, 1.8, 64), (11.6, 10.4, 64), (12.6, 13.2, 48),
                (10.8, 17, 64), (15.4, 18, 64), (15.4, 17.5, 64), (12, 24.2, 64), (10.9, 21.8, 48), (15.4, 21, 64), (25.2, 19.3, 64), (28, 23.6, 64), (28.5, 23.6, 64), (27.4, 18.2, 64), (30, 16.4, 64), (24.9, 23, 64), (14, 15.2, 64), (16.2, 12, 64), (24.6, 15.8, 64), (27.4, 14.4, 64), (23, 24.8, 48), (16.2, 24.8, 64), (23.6, 24.7, 64),
                (19, 28.4, 64), (19.5, 28.4, 64), (23.6, 31.4, 64), (19.2, 33.4, 64), (22.4, 33.9, 64), (21.6, 29.4, 64), (21.6, 29.9, 48), (18.9, 35.9, 48), (21.4, 37.1, 64), (17.4, 30, 64),
                (22.2, 9.2, 64), (22.2, 4, 64), (22.7, 4, 48), (28.4, 7, 64), (28.9, 4.7, 64), (24.6, 7.4, 64), (25.4, 8.4, 64), (23.6, 2, 64), (17, 23, 64), (18.8, 20, 48), (20.2, 20.7, 64), (23.4, 18.1, 64)):
    crate(x, y, s)
for x, y in ((19, 28.4), (28, 23.6), (15.4, 18), (18, 42.4), (34.4, 16.4), (3.6, 16.2), (22.2, 4)):
    crate(x, y, 48, 64)
for i, (x, y) in enumerate(((16.6, 16.2), (20.2, 16.4), (23, 12), (23.4, 25.9), (24.3, 16.2), (12.6, 15.8), (10.8, 19.2), (27.2, 21), (20, 11.9), (18.8, 31.2), (22, 27.4), (23.4, 28.6), (26.2, 25.8), (3.7, 28.6), (7, 34.4), (3.6, 13), (12, 12), (36, 32), (34.4, 8.6), (25, 17.8))):
    at(f"stones{i % 3}", lambda: Z.stones(1 + i % 3), x, y, None if y < 27 else 0, i * 61)  # noqa: B023
hat = lambda: A.thing("sk_hardhat", 150, 15, size=64)  # noqa: E731
for i, (x, y, z) in enumerate(((14.4, 16.5, 0), (15.2, 25.5, 0), (21.6, 29.4, 64), (25.4, 8.4, 64))):
    at("hat", hat, x, y, z, i * 80)
for i, (x, y) in enumerate(((14.4, 42.2), (21.4, 42.6), (26.6, 42.2), (30, 40.9), (10, 37), (38.4, 24.3 - 8.4))):
    at(f"tree{i % 2}", lambda: V.birchtree(2 + i % 2, 420, "green"), x, y, None, i * 70, (12, 12, 120))  # noqa: B023
for i, (x, y) in enumerate(((13.9, 39), (16.8, 42.6), (24.6, 38.9), (9.4, 36.4), (32, 40), (4.8, 21), (39 - .4, 21), (28.6, 38.9 + .8), (3.2, 34 - 5))):
    at(f"shrub{i % 3}", lambda: V.shrub(1 + i % 3, "green", 34), x, y, None, i * 77)  # noqa: B023
for x, y in ((17, 39.6), (23, 39.8)):                                             # posts of the washing lines
    at("linepost", lambda: M.washing(200, 2, posts=92), x, y, 92, 90)
# garage roofs
w.rungs(c_(10.75), c_(15.2), 270, 0, 112)
w.rungs(c_(9), c_(6.6), 90, 0, 112)

# ------------------------------------------------------------ rooms
w.indoor = True
table = lambda: A.fit("wooden_table_02", 200, 84, 50, 38, at=(-42, -25, 0), size=128)  # noqa: E731
bed_ = lambda: A.fit("vintage_day_bed", 500, 150, 62, 60, at=(-75, 0, 0), size=128)  # noqa: E731
shelf = lambda: A.fit("wooden_bookshelf_worn", 300, 110, 28, 92, at=(-55, 0, 0), size=128)  # noqa: E731
KIND = {"case": (lambda: V.wallunit(("glass", "doors", "drawers")), 138, 92, (69, 22, 92)), "bed": (bed_, 150, 60, (75, 62, 26)), "sofa": (V.couch, 150, 60, (75, 48, 24)), "shelf": (shelf, 110, 92, (55, 28, 92)), "radiator": (V.radiator, 70, 50, None)}


def put(kind, x, y, deg, z=0):
    f, wide, tall, bx = KIND[kind]
    up = 0
    for turn_ in (0, 90, -90, 180):
        try:
            return D_.wall(kind, f, c_(x), c_(y), D_.clear(c_(x), c_(y), deg + turn_, z + up, wide / 2, tall, 500), z + up, wide, tall, bx)
        except SystemExit:
            continue
    print("WARNING, no wall for", kind, "at", (x, y, z))


for q in (("sofa", 21, 18.2, 270), ("case", 21.4, 20.6, 90), ("shelf", 17.8, 23, 0), ("radiator", 17.4, 18.6, 180), ("bed", 19.4, 22.2, 270, UP), ("case", 17.6, 19.8, 180, UP), ("radiator", 18.8, 19.6, 0, UP), ("sofa", 22.6, 18.4, 270, UP), ("shelf", 21.4, 20.4, 90, UP),
          ("bed", 16.6, 33.2, 0, UP), ("case", 17, 29.2, 0, UP), ("radiator", 15.8, 33.4, 90, UP), ("case", 25.6, 28.8, 270), ("sofa", 27.4, 31.4, 90), ("shelf", 28.4, 35.8, 0), ("bed", 27.6, 36, 90), ("radiator", 25.4, 36, 90), ("sofa", 26, 35.8, 90, UP), ("case", 28.2, 34.6, 0, UP), ("bed", 26.8, 31.6, 270, UP),
          ("shelf", 20.6, 36, 270), ("shelf", 24.6, .9, 270)):
    put(*q)
for x, y, z, a in ((18, 19.9, 0, 0), (22.8, 20.4, UP, 90), (27.4, 33.8, UP, 0), (17, 30.6, UP, 90), (22, 36.2, 0, 0), (26.2, 29.2, 0, 90)):
    at("table", table, x, y, z, a, (42, 25, 38))
for x, y, z, a in ((18.6, 20.4, 0, 160), (23.2, 19.6, UP, 30), (27, 34.3, UP, 200), (27.6, 33.6, 0, 80), (26.6, 28.8, 0, 270)):
    at("chair", V.chair, x, y, z, a, (11, 11, 24))
for i, (x, y, z) in enumerate(((17.6, 21, 0), (21.8, 19.6, 0), (18.4, 22.4, UP), (18, 18.8, UP), (21.6, 19, UP), (17, 32, UP), (27, 30, 0), (28, 34.4, 0), (26.4, 33, UP), (20.4, 32.2, 0), (21.6, 36.6, 0), (25.4, 1.6, 0))):
    at(f"litter{i % 2}", lambda: V.litter(1 + i % 2, 60, "paper"), x, y, z, i * 40)  # noqa: B023
# B: three boilers in a row, pipes along the wall, a steel deck
boiler = lambda: A.fit("sk_oldboiler", 700, 104, 104, 250, at=(-52, -52, 0), size=256)  # noqa: E731
for i, x in enumerate((23.8, 25.4, 27)):
    at("boiler", boiler, x, 5.7 - 1.2, 0, i * 90, (44, 44, 170))
for z in (196, 222):
    for x in (23.55, 27.45):
        at("mainpipe", lambda: V.pipe(499, 10), x, 10.6, z, 0)
at("ductpipe", lambda: V.pipe(700, 12), 25.6, 13.05, G + 80, -11.7), at("ductpipe", lambda: V.pipe(700, 12), 25.6, 13.05, G + 50, -11.7)
with w.drawn("deck"):
    B(21.45, 7.3, UP - 8, 22.35, 10.75, UP, {"*": "steelwork", "top": "steelwork"})
    for y in (7.36, 9, 10.66):
        B(22.29, y, 0, 22.35, y + .05, UP + 38, "steelwork")
    B(22.3, 7.3, UP + 34, 22.34, 10.7, UP + 38, "steelwork")
D_.freeladder(c_(21.9), c_(7.29), 0, UP, 270)
for x, y in ((21.8, 10.2),):
    crate(x, y, 48, UP)
# broken floors in the gutted hall
for x, deg in ((19.6, 90), (22.4, 90)):
    p = w.wall_at(c_(x), c_(32), 150, deg)
    w.model("joists", lambda: E.joists(330, 2), p[0], p[1], 130, math.degrees(math.atan2(p[2][1], p[2][0])) - 90)
def stump(x0, y0, x1, y1, hs, a, b, to=None):
    """what is left of a partition: steps down to nothing, wallpaper a on one side and b on the other"""
    n = len(hs)
    for i, h in enumerate(hs):
        p, q = [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in (i, i + 1)]
        if x0 == x1:
            B(p[0] - .05, min(p[1], q[1]), 0, p[0] + .05, max(p[1], q[1]), h, {"west": a, "east": b, "*": "broken"}, to)
        else:
            B(min(p[0], q[0]), p[1] - .05, 0, max(p[0], q[0]), p[1] + .05, h, {"south": a, "north": b, "*": "broken"}, to)


# what stands of a shed in the east yard: nobody looks from one site into the other
stump(24.9, 18.8, 26.9, 18.8, (150, 150, 150, 124, 84), "redbrick", "prose", m.world), stump(28, 16.2, 26.5, 16.2, (150, 150, 110, 72), "pblue", "redbrick", m.world)
# A: stumps of the flats' walls. B: columns, and the flue above the boilers
stump(18.4, 29.3, 20, 29.3, (150, 104, 60), "prose", "pblue"), stump(24.2, 30.4, 22.8, 30.4, (176, 118, 52), "pyellow", "pgreen"), stump(20.3, 34.6, 20.3, 33.3, (190, 130, 66), "pblue", "prose"), stump(22.1, 34.6, 22.1, 33.5, (120, 58), "pgreen", "pyellow"), stump(20.2, 31.9, 19.2, 31.9, (58, 40), "pgreen", "prose")
for x in (23.9, 27.1):
    for y in (6.1, 8.8):
        B(x - .09, y - .09, 0, x + .09, y + .09, 262, "steelwork")
        taken.append((*W(x, y), 14, 0, 262))
at("flue", lambda: V.pipe(720, 20), 25.4, 4.5, 226, 0)
# lamps and daylight
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.name == "gap" or min(x1 - x0, y1 - y0) < 70:
        continue
    hall = a.name in ("gutted hall", "boiler hall")
    k_ = 330 if hall else 240
    nx, ny = max(1, round((x1 - x0) / k_)), max(1, round((y1 - y0) / k_))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            if a.poly.buffer(-10).contains(Point(x, y)):
                z = w.ground(x, y, a.z0)[0] if a.base else a.z0
                w.light(round(x), round(y), round(z + (190 if hall else 84)), 290 if hall else 150, (255, 226, 186))
w.indoor = False

# ------------------------------------------------------------ marks and signs
D_.site("A", E.boardmark, 90, 84, 100, 112), D_.site("B", E.pipemark, 90, 100, 84, 112)
AA, BB = ("", "FLATS", "A"), ("", "BOILERS", "B")
for x, y, deg, rows in ((4, 19, 0, ((AA, 45), (BB, 270))), (4.6, 32.4, 60, ((AA, 0),)), (3.6, 10.4, 250, ((BB, 330),)), (14, 25, 60, ((AA, 0),)), (14, 13.4, 200, ((BB, 0),)), (13, 6, 270, ((BB, 0),)), (28.6, 20, 0, ((AA, 120), (BB, 250))),
                        (34.6, 19.8, 180, ((AA, 100), (BB, 270))), (35.6, 32, 60, ((AA, 180),)), (36.4, 11.6, 300, ((BB, 235),)), (25, 40.4, 270, ((AA, 230),)), (18, 21.4, 0, ((BB, 290),))):
    try:
        D_.sign(waysigns.make("condemned"), c_(x), c_(y), deg, 104, [(*a, to) for a, to in rows])
    except (SystemExit, AssertionError) as err:
        print("WARNING, no sign:", x, y, err)

# ------------------------------------------------------------ house fronts
count, doors_at = [0] * 3, []
free = lambda p, half, z0, z1: not any(math.dist(p, t[:2]) < half + t[2] + 6 and z0 < t[4] and z1 > t[3] for t in taken)  # noqa: E731
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(60), key=lambda f: (f[0][0], f[0][1], f[2])):
    if not q_.open or tex not in ("brick", "redbrick", "render", "bluewall") or hi - lo < 90:
        continue
    L, yaw, r = math.dist(a, b), math.degrees(math.atan2(n[1], n[0])) - 90, random.Random(int(a[0] * 7 + a[1] * 3))
    d = (b - a) / L
    if hi == q_.z1 and hi != HIGH and L > 40:                                                  # edge of the flat roof; not on the blocks round the yard, one would see it over the lower houses
        m.hull([(*(p + n * o).round().astype(int), h) for p in (a + d * 2, b - d * 2) for o, h in ((0, hi - 12), (0, hi), (9, hi - 12), (9, hi))], {"*": "frames"}, m.detail)
    slots = max(1, round(L / 168))
    if L / slots < 100:
        continue
    near = min([math.dist((a + b) / 2, p) for p in doors_at] + [9999])
    door_ = r.randrange(slots) if lo <= 0 and L > 160 and near > 700 and tex != "brick" else -1
    for i in range(slots):
        p = a + (b - a) * (i + .5) / slots
        if i == door_ and free(p, 40, 0, 126):
            col = r.choice(("green", "brown", "blue"))
            D_.front(f"door_{col}", lambda: N.door(col, kind="square"), *p, 0, yaw)  # noqa: B023
            taken.append((*p, 44, 0, 130)), doors_at.append(tuple(p)), count.__setitem__(0, count[0] + 1)
        for z in range(44, int(hi) - 100, 144):
            if z < lo + 6 or not free(p, 46, z - 8, z + 84) or r.random() < (.35 if z < 100 else .1):
                continue
            st = r.choice(("dark", "dark", "nailed", "cross") if tex == "brick" else ("pane", "pane", "dark", "nailed")) if z > 100 else r.choice(("nailed", "nailed", "dark"))
            D_.front(f"cas_{st}{r.randrange(2)}", lambda: E.casement(st, seed=1), *p, z, yaw)  # noqa: B023
            taken.append((*p, 46, z - 8, z + 86)), count.__setitem__(1, count[1] + 1)
print("house fronts: %d doors, %d windows" % tuple(count[:2]))

w.marks, w.meta["lead"] = {}, {}
w.sounds = {"birds": (bed(("4-223127-A-14", "4-187769-A-14", "4-182795-A-14"), 48, 5, 1200, (5, 10)), True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True), "horn": (blasts.horn(), False), "fall": (blasts.thud(), False)}
for i, (wav, x, y, z, r_, v) in enumerate((("birds", 20, 41, 220, LARGE, 2), ("birds", 1, 19, 220, LARGE, 2), ("birds", 37, 11, 220, LARGE, 2), ("drip", 25.6, 13.2, -80, MEDIUM, 3))):
    w.sound(f"bed{i}", wav, (*W(x, y), z), r_, v)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=.92, haze=(214, 212, 206))
