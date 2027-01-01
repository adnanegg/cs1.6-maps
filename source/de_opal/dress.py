"""Everything that stands, hangs and works in the town. Positions are in cells of 128 units, like in generate.py."""
import hanoi as H
import medina as M
import soviet as V
from ships import lump
from gadgets import EVERYWHERE, Gadgets, LARGE, MEDIUM
from medina import bed
from PIL import ImageEnhance

rnd = random.Random(1915)
D_, G = Dress(w, dict(sofa=90, bed=140, table=90, oldute=500, wreck=500, blower=600, caravan=420, cart=240, barrow=160, wallrack=110, rack=110, grinder=120, generator=300, television=60, stove=60)), Gadgets(m, w.name)
D_.frail = {"barrel": (2, 60), "chair": (1, 15)}
w.loose = []                                                                          # small crates break
w.add("crate", ImageEnhance.Brightness(M.pic("crate")).enhance(1.04), 1)


STAND = []


def top(x, y):
    """Height of the open ground at a plan position; under the hill there are rooms, and w.ground would take their floor."""
    X, Y = w.P(x * 128, y * 128)
    return max((h[0] for h in w.heights(X, Y) if h[2].open), default=None) if any(h[2].open for h in w.heights(X, Y)) else w.ground(X, Y)[0]


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    z = top(x, y) if z is None else z
    if box or more:
        STAND.append(w.P(x * 128, y * 128))
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def wall(name, mesh, x, y, deg, z, wide=40, tall=60, box=None, off=0):
    return D_.wall(name, mesh, x * 128, y * 128, deg, z, wide, tall, box, off)


def crate(x, y, s=64, z=None):
    X, Y = w.P(x * 128, y * 128)
    STAND.append((X, Y))
    w.crate(X, Y, s, s, w.ground(X, Y)[0] if z is None else z)


def far(name, mesh):
    w.middle[name] = w.simple[name] = mesh()


# ------------------------------------------------------------ the ceilings of all that is cut into the hill are round at the edges, as the machine leaves them
def arches():
    inner = [a for a in w.areas2 if not a.open]
    n, why = 0, {}
    for top in sorted({a.z1 for a in inner}):
        same = [a for a in inner if a.z1 == top]
        u = shapely.union_all([a.poly for a in same])
        more = [a.poly for a in w.areas2 if a.z1 > top and any(a.z0 < q.z1 and q.z0 < a.z1 and a.poly.intersects(q.poly) for q in same)]
        if more:
            u = u.difference(shapely.union_all(more))
        for g in getattr(u, "geoms", [u]):
            if g.geom_type != "Polygon" or g.area < 900:
                continue
            for outer, ring in enumerate((*g.interiors, g.exterior), -len(g.interiors)):
                q = [np.array(p) for p in shapely.simplify(ring, 3).coords[:-1]]
                if (sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0) != (outer == 0):
                    q = q[::-1]                                              # the room lies to the left
                k = len(q)
                nrm = [np.array((-(q[(i + 1) % k] - q[i])[1], (q[(i + 1) % k] - q[i])[0])) / max(1e-6, np.linalg.norm(q[(i + 1) % k] - q[i])) for i in range(k)]
                wide, high = (30, 24) if top - min(a.z0 for a in same) > 130 else (22, 15)
                over = [top - h[1] for i in range(k) for t in (.08, .5, .92) for h in w.heights(*(q[i] + (q[(i + 1) % k] - q[i]) * t - nrm[i] * 4)) if h[0] < top - 70 and top - 32 < h[1] < top - 8]
                high = min([high, *over])                                        # low enough to run on over the doors
                air = [any(w.air((*(q[i] + (q[(i + 1) % k] - q[i]) * t - nrm[i] * 4), top - high - 2)) for t in (.08, .5, .92)) for i in range(k)]
                mit = []
                for i in range(k):
                    if air[i - 1] != air[i]:                                 # at the mouth it ends straight
                        mit.append(nrm[i] if air[i - 1] else nrm[i - 1])
                        continue
                    s = nrm[i - 1] + nrm[i]
                    s = s / max(1e-6, np.linalg.norm(s))
                    mit.append(s / max(.5, float(s @ nrm[i])))
                for i in range(k):
                    a, b = q[i], q[(i + 1) % k]
                    L = np.linalg.norm(b - a)
                    if L < 26:
                        why['short'] = why.get('short', 0) + 1
                        continue
                    if air[i]:
                        why['air'] = why.get('air', 0) + 1
                        continue
                    c, d = a + mit[i] * wide, b + mit[(i + 1) % k] * wide
                    if (d - c) @ (b - a) <= 8 or not g.buffer(2).contains(shapely.LineString([c, d])):
                        why['line'] = why.get('line', 0) + 1
                        continue
                    pts = [(*a, top), (*b, top), (*a, top - high), (*b, top - high), (*c, top), (*d, top)]
                    m.hull([tuple(round(float(v)) for v in p) for p in pts], {"*": "cutceil", "top": "NULL"}, m.detail)
                    n += 1
    print("arches:", n, why)


arches()

# ------------------------------------------------------------ every opening in the rock is finished: rendered and whitewashed where people live, with a tin awning against the sun on the street side, timber where the mine begins
import finish  # noqa: E402
ST = finish.Style(F_.surface("sandstone_cracks", 64, 64, 1), F_.surface("weathered_brown_planks", 64, 128, .8), F_.surface("sandstone_cracks", 64, 64, 1))
HOME, SETS = {"cut": (255, 206, 156), "cutpink": (255, 212, 172)}, []


def frame(tex, L, h, level, out_, back):
    q, below, p, _, z0 = FI.here                                                # names
    t, lv = tex[0] if isinstance(tex, tuple) else tex, int(bool(level))
    print("mouth", q, "<", below, [round(v) for v in p], z0, t, L, h, out_)
    if {"big hole", "light well"} & {q, below} or any("shaft" in n or "breather" in n for n in (q, below)) or h > 175:
        return False
    mine = z0 < -20 or any(n.rstrip("0123456789") in ("adit", "decline") for n in (q, below))
    if mine:
        if L < 100 or q == "cutters incline0" and below == "windlass chamber" or any(math.dist(p, o) < 130 for o in SETS):                  # one frame for a mouth that the rock divides into pieces
            return False
        SETS.append(p)
        return f"set{L}x{h}", lambda: O.timberset(L, h)
    if out_:
        return f"door{L}x{h}{lv}", lambda: O.mouth(L, h, (255, 220, 178), 17, 8, lv, 46)
    rgb = HOME["cutpink" if "showroom" in (q, below) or "lobby" in (q, below) else "cut"]
    return f"lip{L}x{h}{lv}{rgb[0]}", lambda: O.mouth(L, h, rgb, 11, 4, lv)


FI = finish.Finish(w, D_, ST, join=True)
FI.mouths(stone=(), make=frame)


# ------------------------------------------------------------ heaps of white stone beside every hole
def heap(x, y, r, h, z=None, turn=0, n=8):
    X, Y = w.P(x * 128, y * 128)
    z = w.ground(X, Y)[0] if z is None else z
    q = random.Random(int(x * 100 + y))
    a = [turn + math.tau * i / n for i in range(n)]
    k = [q.uniform(.86, 1.12) for _ in a]
    ring = lambda f, u, o=0.: [(X + math.cos(t + o) * r * f * g, Y + math.sin(t + o) * r * f * g, z + u) for t, g in zip(a, k)]  # noqa: E731
    lump(w, ring(1, -14) + ring(.56, h * .62) + [(X, Y, z + h)], "heap", q, flat=True)      # broken stone runs out at the foot and is round on top


for x, y, r, h in ((13.6, 15.4, 110, 66), (17.6, 11.4, 120, 72), (18.6, 15.8, 170, 104), (12.1, 12.7, 90, 52), (15.6, 18.0, 90, 54), (25.2, 12, 130, 80), (28.6, 17.4, 170, 104), (34.6, 11.9, 130, 80), (35.2, 16.6, 120, 72), (29.4, 11.2, 90, 54),
                   (19.2, 25.4, 170, 104), (27.4, 25.2, 120, 74), (22.8, 22.8, 80, 50), (34, 24.6, 120, 74), (37, 30, 130, 80), (33.4, 31.2, 90, 54), (14.0, 33.3, 95, 60), (20.4, 35.2, 120, 74)):
    heap(x, y, r, h, HI, rnd.random())
heap(32.1, 14.7, 190, 120, MINE, .3, 9)                                                             # below the big hole: whoever jumps lands softly


def tor(x, y, r, h, seed, HI=HI):
    """Weathered rocks that the machines left standing: a tall one and two that fell off it."""
    q = random.Random(seed)
    X, Y = w.P(x * 128, y * 128)
    for k, (dx, dy, s_, t_) in enumerate(((0, 0, 1, 1), (.95, .5, .6, .42), (-.6, .95, .5, .3))):
        t0 = q.random() * 6
        ring_ = lambda n, f, z, o: [(X + (dx + math.cos(t0 + math.tau * (i + o) / n) * f * s_ * q.uniform(.9, 1.1)) * r, Y + (dy + math.sin(t0 + math.tau * (i + o) / n) * f * s_ * q.uniform(.9, 1.1)) * r, z) for i in range(n)]  # noqa: E731
        lump(w, ring_(5, .9, HI - 16, 0) + ring_(5, 1.08, HI + h * t_ * .45, .5) + ring_(3, .42, HI + h * t_, 0), "rock", q, flat=True)


for i, (x, y, r, h) in enumerate(((30.5, 17.1, 88, 225), (21.2, 27.9, 96, 215), (17.0, 14.4, 60, 150), (35.4, 28.6, 66, 170), (17.6, 34.9, 56, 150))):
    tor(x, y, r, h, 40 + i)
tor(22.6, 4.5, 54, 140, 54, 0), tor(6.0, 20.9, 58, 135, 53, 0)                                                                     # breaks the long look up the west gully
for x, y, r, h in ((5.0, 6.8, 110, 66), (37.4, 4.4, 120, 74), (42.4, 8.8, 120, 74), (43.4, 23, 90, 54), (6.6, 32.4, 100, 60), (28, 41.6, 90, 54)):
    heap(x, y, r, h, 0, rnd.random())

# ------------------------------------------------------------ pillars that hold the ballroom
for x, y, r in ((29.2, 13.4, 74), (34.8, 13.1, 70), (34.9, 17.0, 66), (29.7, 17.4, 78), (24.9, 24.9, 0)):
    if r:
        X, Y = w.P(x * 128, y * 128)
        k = random.Random(int(x * 10))
        a = [math.tau * i / 8 + k.random() * .3 for i in range(8)]
        z0, z1 = MINE - 8, MINE + 180
        b_ = [(round(math.cos(t) * r / 10), round(math.sin(t) * r / 10)) for t in a]                 # whole numbers times 10, 8 and 12: the sides stay flat, or the compiler leaves cracks
        X, Y = round(X), round(Y)
        for k0, k1, u0, u1 in ((10, 8, z0, z0 + 94), (8, 12, z0 + 94, z1)):
            m.hull([(X + c * f, Y + d * f, z) for c, d in b_ for f, z in ((k0, u0), (k1, u1))], "cutdark", m.world)

# ------------------------------------------------------------ ladders in the shafts, the winch over the big one
for n_, x, y, z0, z1, yaw, half in SHAFTS:
    r = half * 128 * math.cos(math.pi / 8) - 7
    a = math.radians(yaw)
    D_.freeladder(x * 128 - math.cos(a) * r, y * 128 - math.sin(a) * r, z0, 0 if z1 == 126 else z1, yaw)
at("winch", lambda: O.winch(150), 24.4, 24.8, HI, 0, more=((-80, -30, 0, -70, 30, 110), (70, -30, 0, 80, 30, 110)))
for x, y, yaw in ((16.3, 13.8, 210), (23, 25.7, 30), (30, 15.9, 140), (31.9, 33.2, 20), (11.4, 5.6, 60), (29.7, 11.9, 200)):
    at("warning", O.warning, x, y, None, yaw, (36, 3, 84))
for x, y in ((12.4, 14.2), (12.3, 17.9), (19.8, 24), (18.2, 27.4), (13.6, 35.6), (17.8, 35.4), (21.4, 34.8), (36.4, 25), (36.6, 28), (32.4, 30.6), (35.6, 13.8)):
    at("vent", O.vent, x, y, HI, rnd.randrange(360), (7, 7, 62))

# ------------------------------------------------------------ the generator shed on the hill. Its button stops the lamps of the mine for 25 seconds
sx, sy = 24.0, 14.6


def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(x0 * 128, y0 * 128), z0, *w.P(x1 * 128, y1 * 128), z1, tex, m.detail if to is None else to)


def shed(x0, y0, x1, y1, z, h, door, tex="tin", roof="tinrust"):
    """Tin shed with one open side: n, s, e or w."""
    t = .05
    for s_, b in (("w", (x0, y0, x0 + t, y1)), ("e", (x1 - t, y0, x1, y1)), ("s", (x0, y0, x1, y0 + t)), ("n", (x0, y1 - t, x1, y1))):
        if s_ != door:
            B(b[0], b[1], z, b[2], b[3], z + h, tex)
    for x, y in ((x0, y0), (x1 - .08, y0), (x0, y1 - .08), (x1 - .08, y1 - .08)):
        B(x, y, z, x + .08, y + .08, z + h, "timber")
    P = [w.P(x * 128, y * 128) for x, y in ((x0 - .15, y0 - .15), (x1 + .15, y0 - .15), (x1 + .15, y1 + .15), (x0 - .15, y1 + .15))]
    hi = {"n": (0, 0, 14, 14), "s": (14, 14, 0, 0), "e": (0, 14, 14, 0), "w": (14, 0, 0, 14)}[door]
    m.hull([(*p, z + h + d + k) for p, d in zip(P, hi) for k in (0, 5)], roof, m.detail)


shed(26, 15.4, 27.9, 17.1, HI, 104, "w")
at("generator", lambda: A.thing("portable_generator", 500, 66), 27.2, 16.3, HI, 90, (22, 32, 40))
b, (X, Y) = [], w.P(27.2 * 128, 16.3 * 128)
m.box(X - 26, Y - 36, HI, X + 26, Y + 36, HI + 46, "NULL", b)
m.ent("func_button", b, target="blackout", wait=40, speed=5, sounds=11, spawnflags=1)
G.plan("blackout", minelight=[0, 25])
w.meta["buttons"] = {"generator": (X - 60, Y, HI)}

# ------------------------------------------------------------ yards
ute = lambda: A.fit("sk_oldpickup", 1500, 84, 196, 82, at=(-42, -98, 0), size=256)  # noqa: E731
at("oldute", ute, 40.2, 37.4, 0, 70, (42, 98, 60)), at("caravan", lambda: A.fit("sk_caravan", 1100, 84, 170, 92, at=(-42, -85, 0), size=256, pick=0), 43.4, 41.4, 0, 20, (40, 80, 90)) if False else None
at("wreck", lambda: A.fit("sk_abtruck", 1500, 92, 210, 74, at=(-46, -105, 0), size=256), 12.0, 4.0, 0, 100, (44, 100, 54)), at("wreck", lambda: None, 41.8, 14.6, 0, 20, (44, 100, 54))
at("blower", O.blower, 31.5, 18.2, HI, 200, more=((-54, -120, 0, 54, 84, 104),))
at("oldute", ute, 7.4, 29.0, 0, 160, (42, 98, 60)), at("oldute", ute, 38.6, 5.2, 0, 215, (42, 98, 60))
at("clothesline", O.clothesline, 8.9, 32.2, 0, 20, (3, 3, 90)), at("clothesline", O.clothesline, 42.8, 41.2, 0, 50, (3, 3, 90))


def tank(x, y, z, r=62, h=92, stand=66, yaw=0):
    """Rain water: a corrugated tank on a timber stand; the ladder leads to the top."""
    X, Y = w.P(x * 128, y * 128)
    for dx in (-1, 1):
        for dy in (-1, 1):
            m.box(X + dx * 44 - 5, Y + dy * 44 - 5, z, X + dx * 44 + 5, Y + dy * 44 + 5, z + stand, "timber", m.detail)
    m.box(X - 62, Y - 62, z + stand, X + 62, Y + 62, z + stand + 7, "timber", m.detail)
    m.cyl("z", X, Y, r, z + stand + 7, z + stand + 7 + h, {"*": "tin", "top": "tinrust"}, 12, to=m.detail)
    a = math.radians(yaw)
    D_.freeladder(x * 128 + math.cos(a) * 74, y * 128 + math.sin(a) * 74, z, z + stand + 7 + h, yaw)


tank(36.9, 26.6, HI, stand=20, h=66, yaw=180), tank(10.6, 7.9, 0, stand=46, h=74, yaw=300), tank(39.8, 42.4, 0, stand=46, h=74, yaw=300), tank(41.8, 4.4, 0, stand=46, h=74, yaw=180)
shed(5, 2.6, 7.6, 4.0, 0, 107, "n"), shed(35.2, 8.0, 37.2, 9.4, 0, 107, "s"), shed(18.6, 33.4, 20, 34.6, HI, 100, "s") if False else None
# a tin roof on posts in front of the road house
x0_, x1_, y0_, y1_ = 36.0, 39.0, 37.7, 40.1
B(x0_, y0_, 122, x1_, y1_, 127, "tinrust"), [B(x, y, 0, x + .07, y + .07, 122, "timber") for x in (x0_ + .1, x1_ - .17) for y in (y0_ + .1, y1_ - .17)]
B(x0_, y0_ + .09, 114, x1_, y0_ + .17, 122, "timber"), B(x0_, y1_ - .17, 114, x1_, y1_ - .09, 122, "timber")
bench = lambda: A.thing("painted_wooden_bench", 200, 110)  # noqa: E731
barrel = lambda: A.fit("Barrel_01", -12, 34, 34, 48, at=(-17, -17, 0), size=128)  # noqa: E731
table = lambda: A.fit("wooden_table_02", 200, 84, 50, 38, at=(-42, -25, 0), size=128)  # noqa: E731
chair = lambda: A.thing("painted_wooden_chair_01", 180, 46)  # noqa: E731
barrow = lambda: A.fit("sk_rwheelbarrow", 420, 32, 72, 34, at=(-16, -36, 0), size=128)  # noqa: E731
for x, y in ((38.3, 41.3), (6.4, 3.2), (5.5, 3.1), (35.8, 8.8), (34.6, 4), (25, 13.4), (27.5, 15.75), (33.4, 28.0), (30.4, 11.2 + 7.6), (43.8, 36.8), (18.4, 40.6), (4.2, 12.8)):
    at("barrel", barrel, x, y, None, rnd.randrange(360), (15, 15, 48))
for x, y, s in ((9.6, 3, 64), (9.0, 3.1, 48), (4.4, 4.6, 64), (14.6, 4.0, 64), (5.3, 14.6, 64), (6.6, 17.4, 48), (4.2, 22.4, 64), (6, 26, 64), (9.1, 28.9, 64), (9.5, 32.8, 64), (7.4, 33.4, 48), (13.6, 40.3, 64), (20.4, 40.9, 64), (27.4, 40.6, 64), (27, 40.9, 48), (33.6, 41.6, 64), (43.9, 38.4, 64), (44, 39, 48), (43.8, 32.6, 64), (42.9, 28.8, 64), (41.4, 26.2, 48), (42.4, 20.4, 64),
                (43.2, 15.6, 48), (41.4, 12.4, 64), (34.4, 7.6, 64), (40.4, 3.6, 64), (30.4, 5.2, 64), (17.8, 3.8, 64), (16.2, 4.5, 48), (23.6, 4.0, 48)):
    crate(x, y, s)
for x, y, s in ((14.8, 16.9, 64), (19.8, 13.2, 64), (12.2, 15.2, 48), (25.4, 16.4, 64), (33.6, 12.6, 64), (34, 18.2, 64), (26.4, 11.8, 48), (20.4, 23.4, 64), (26, 28, 64), (17.8, 25.8, 48), (32.6, 26.2, 64), (35.2, 31.4, 64), (37.4, 23.8, 48), (16.2, 34.6, 64), (19.6, 32.9, 48), (28.6, 19.4, 48)):
    crate(x, y, s, HI)
for k, (x, y) in enumerate(((4, 7.8), (8.6, 8.4), (13.4, 3.2), (4.8, 10.8), (4.0, 22.9), (4.2, 25.6), (5.8, 28.6), (10, 30.2), (9.6, 36.6), (13.8, 41.2), (23, 41.4), (34.6, 40.4), (44.4, 41.8), (44.2, 34), (43.6, 26.6), (42.6, 16.4), (43, 5.4), (36.2, 3.4), (28, 5), (20.6, 3.0), (11.4, 17.6), (20.6, 16.8), (24.2, 11.2), (35.6, 16.6), (17.4, 28.8), (27.8, 28.6), (38, 32), (31.2, 33.4), (12.8, 36.2), (22, 36), (37.6, 23.2))):
    j = k % 3
    if not any(h[2].open and h[2].name != "big hole" and not h[2].base for h in w.heights(*w.P(x * 128, y * 128))):  # plants need the sky and level ground
        print("no bush at", x, y)
        continue
    far(f"saltbush{j}", lambda: V.shrub(j + 5, "dull", 24 + 5 * j)) if f"saltbush{j}" not in w.middle else None
    at(f"saltbush{j}", lambda: V.shrub(j + 5, "dull", 24 + 5 * j), x, y, None, rnd.randrange(360))


# ------------------------------------------------------------ the way to the sites
import waysigns  # noqa: E402
OH, BR = ("", "OPAL HOUSE", "A"), ("", "BALLROOM", "B")
for x, y, deg, rows in ((6.2, 9, 90, ((OH, 90),)), (39.4, 6, 90, ((BR, 90),)), (42.4, 28, 270, ((BR, 270),)), (43, 21, 270, ((BR, 200),)), (18, 41.4, 180, ((OH, 270),)), (37, 37.2, 230, ((BR, 230),)), (9, 29.6, 0, ((OH, 0),)),
                        (15, 14, 60, ((BR, 0),)), (24.6, 23, 200, ((OH, 130), (BR, 280))), (19, 20, 60, ((BR, 45),))):
    z = w.ground(*w.P(x * 128, y * 128))[0] if y not in (23, 20) else MINE
    try:
        D_.sign(waysigns.make("opal"), x * 128, y * 128, deg, z + 92, [(*a, to) for a, to in rows])
    except (SystemExit, AssertionError) as e:
        print("WARNING, no sign:", x, y, e)

# ------------------------------------------------------------ rocks lean and crumble: skirts of stone and boulders against the long walls
n_rock = 0
busy = [(t[0], t[1], 130) for t in D_.taken if t[3] > -40] + [(*o_, 88) for o_ in STAND] + [(*w.P(36.4 * 128, 38.8 * 128), 190), (*w.P(32.5 * 128, 23.7 * 128), 150)]                  # none where the defenders start, and none where one left a hole in the wall
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(90), key=lambda f: (f[0][0], f[0][1], f[2])):
    if tex != "rock" or not q_.open or hi - lo < 120 or lo != q_.z0:
        continue
    L = math.dist(a, b)
    parts = max(1, round(L / 170))
    for i in range(parts):
        p, q = a + (b - a) * i / parts, a + (b - a) * (i + 1) / parts
        o = rnd.uniform(26, 58)
        c = p + (q - p) * rnd.uniform(.35, .65)
        if rnd.random() < .22 or any(math.dist(c + n * 30, o_[:2]) < o_[2] for o_ in busy) or any(not w.heights(*(v + n * 80)) or not any(abs(z[0] - lo) < 1 and z[2].open for z in w.heights(*(v + n * 80))) or abs(w.ground(*(v + n * 80), lo)[0] - lo) > 1 for v in (p + (c - p) * .1, q + (c - q) * .1, c)):
            continue
        k, h = min(hi - lo, 330), []
        u, v = p + (c - p) * rnd.uniform(.2, .5) + n * o * rnd.uniform(.6, 1), q + (c - q) * rnd.uniform(.2, .5) + n * o * rnd.uniform(.6, 1)
        s_ = lambda t: lo + k * t * rnd.uniform(.85, 1.15)  # noqa: E731
        lump(w, [(*(p - n * 6), lo - 24), (*(q - n * 6), lo - 24), (*(u + n * 14), lo - 24), (*(v + n * 14), lo - 24), (*u, s_(.22)), (*v, s_(.3)), (*(p - n * 6), s_(.55)), (*(q - n * 6), s_(.7)), (*(c - n * 6), min(hi - 4, s_(.95))), (*(c + n * o * .55), s_(.6))], "rock", rnd, flat=True)
        n_rock += 1
print("rocks:", n_rock)

# ------------------------------------------------------------ inside the hill
w.indoor = True
tele = lambda: A.thing("Television_01", 260, 34)  # noqa: E731
FURN = {"glass": (lambda: V.wallunit(("glass", "glass", "glass")), 138, 92, (69, 22, 92)), "drawers": (lambda: V.wallunit(("drawers", "drawers", "drawers")), 138, 92, (69, 22, 92)), "bed": (lambda: A.fit("vintage_day_bed", 500, 150, 62, 60, at=(-75, 0, 0), size=128), 150, 60, (75, 62, 26)),
        "rack": (lambda: V.wallrack(128, 76, 40, True, 3), 128, 80, (64, 40, 76)), "stove": (lambda: A.fit("electric_stove", 0, 38, 36, 42, at=(-19, 0, 0), size=128), 40, 42, (19, 36, 42)), "cabinet": (lambda: A.fit("painted_wooden_cabinet", 0, 90, 28, 44, at=(-45, 0, 0), size=128), 90, 46, (45, 28, 44)), "sofa": (V.couch, 150, 60, (75, 48, 24)),
        "seam0": (lambda: O.opalseam(0), 120, 30, None), "seam1": (lambda: O.opalseam(1, 160, 34), 160, 34, None), "seam2": (lambda: O.opalseam(2, 90, 26), 90, 26, None)}


def put(kind, x, y, deg, z, up=0):
    f, wide, tall, bx = FURN[kind]
    for turn_ in (0, 90, -90, 180):
        try:
            return wall({"rack": "wallrack"}.get(kind, kind), f, x, y, D_.clear(x * 128, y * 128, deg + turn_, z + up, wide / 2, tall, 560), z + up, wide, tall, bx)
        except (SystemExit, AssertionError):
            continue
    print("WARNING, no wall for", kind, "at", (x, y, z))


# the miner's home: kitchen and sitting room
put("stove", 12, 12.4, 0, 0), put("cabinet", 12, 13.6, 0, 0), put("sofa", 11.4, 13.8, 90, 0), at("table", table, 11.3, 12.4, 0, 20, (42, 25, 38)), at("chair", chair, 11.3, 12.9, 0, 200, (10, 10, 20)), at("chair", chair, 11.9, 12.1, 0, 90, (10, 10, 20)), put("glass", 10.2, 13.9, 90, 0)
# where the men sleep
put("bed", 10.6, 17.2, 180, 0), put("bed", 10.6, 18.4, 180, 0), put("bed", 12.2, 18.8, 90, 0), put("drawers", 13, 16.6, 270, 0), at("table", table, 11.9, 17.4, 0, 90, (25, 42, 38)) if False else at("table", table, 11.4, 17.2, 0, 80, (42, 25, 38)), put("cabinet", 13.4, 18.4, 0, 0)
# lapidary: cutting and polishing
at("grinder", O.grinder, 11.0, 22.6, 0, 0, (46, 22, 40)), at("grinder", O.grinder, 12.2, 24.4, 0, 90, (46, 22, 40)), put("rack", 10.4, 25, 90, 0), put("rack", 13, 22.4, 0, 0), put("drawers", 10.2, 22, 180, 0), put("cabinet", 12.4, 22, 270, 0), crate(10.2, 24.9, 48, 0), at("barrel", barrel, 13.2, 25.2, 0, 0, (15, 15, 48))
# A: the opal house
for k, (x, y, yaw) in enumerate(((14.6, 30.8, 0), (14.4, 33.4, 90), (19.6, 31, 90), (19.4, 34.2, 0), (17.2, 30.4, 0))):
    at(f"showcase{k % 3}", lambda: O.showcase(k % 3), x, y, 0, yaw, (60, 20, 42))
put("glass", 14, 35, 90, 0), put("glass", 18.6, 35.2, 90, 0), put("sofa", 13.4, 34.6, 180, 0), put("drawers", 20.4, 30.4, 270, 0), put("cabinet", 14.4, 30, 270, 0), put("seam0", 13.4, 32.8, 180, 0, 48), put("seam1", 18.8, 30.2, 270, 0, 50), put("seam2", 20.4, 34.8, 0, 0, 50)
for x, y, s in ((18.9, 33.4, 64), (18.9, 32.9, 48), (15.5, 32.0, 64), (20.4, 29.9 + 5, 48)):
    crate(x, y, s, 0)
at("grinder", O.grinder, 23.4, 33.0, 0, 90, (46, 22, 40)), at("grinder", O.grinder, 24.6, 31.4, 0, 0, (46, 22, 40)), put("rack", 23, 33.6, 90, 0), put("rack", 24.4, 33.6, 90, 0), put("drawers", 23, 31, 270, 0), crate(22.6, 31.2, 48, 0)
# the road house: counter, sofas, television, a room for guests
at("counter", lambda: A.fit("painted_wooden_cabinet", 0, 96, 34, 42, size=128, at=(-48, -17, 0)), 37.0, 28.2, 0, 0, (48, 17, 42)), put("glass", 37.4, 28.8, 90, 0), put("sofa", 36.2, 26.8, 180, 0), put("sofa", 38.4, 25.8, 270, 0), at("table", table, 37.2, 26.4, 0, 0, (42, 25, 38)), at("television", tele, 37.0, 28.2, 42, 180), put("seam1", 36.4, 25.8, 180, 0, 50)
for k, x, y, yaw in ((0, 11.3, 12.5, 10), (1, 11.5, 17.9, 95), (2, 37.1, 26.5, 5), (1, 30.3, 32.4, 80), (0, 15.2, 30.2, 92), (2, 19.3, 32.3, 4)):        # woven rugs, as the floors are cold
    w.model(f"rug{k}", lambda: O.rug(k), *w.P(x * 128, y * 128), 0, yaw)
put("bed", 29.6, 31.4, 270, 0), put("bed", 30.0, 33.2, 90, 0), put("cabinet", 31.6, 33.2, 90, 0), at("chair", chair, 30.4, 32.4, 0, 60, (10, 10, 20)), put("drawers", 29.4, 32.8, 180, 0)
crate(33.5, 31.2, 48, 0), at("barrel", barrel, 33.1, 34.2, 0, 0, (15, 15, 48))
w.indoor = False

# ------------------------------------------------------------ the mine
prop = lambda wd: (lambda: O.prop(wd, 132))  # noqa: E731
for x, y, yaw, wd in ((26.2, 15.2, 66, 128), (23.8, 17.8, 158, 128), (23.8, 21.2, 18, 128), (21.4, 26.5, 126, 128), (18.8, 28.4, 135, 128), (17.5, 30.4, 180 - 14, 128), (18.8, 12.3, 134, 116), (22, 12.2, 75, 116), (25.8, 12.5, 80, 112), (28.6, 22.9, 118, 112), (20.9, 21.2, 135, 120)):
    X, Y = w.P(x * 128, y * 128)
    if abs(w.ground(X, Y, MINE)[0] - MINE) > 3:
        print("prop on a slope", x, y)
    w.model(f"prop{wd}", prop(wd), X, Y, MINE, yaw)
for (x0, y0), (x1, y1) in (((27.4, 14.8), (24.7, 15.7)), ((24.5, 15.9), (23.2, 19.4)), ((23.3, 19.6), (24.3, 22.6)), ((22.6, 25.7), (19.9, 27.3)), ((19.7, 27.5), (17.9, 29.3))):
    L = math.dist((x0, y0), (x1, y1))
    for i in range(int(L)):
        t = (i + .5) / int(L)
        w.model("rails", lambda: O.rails(128), *w.P((x0 + (x1 - x0) * t) * 128, (y0 + (y1 - y0) * t) * 128), MINE, math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90)
at("cart", O.minecart, 28.6, 14.9, MINE, 70, (20, 32, 42)), at("cart", O.minecart, 24.0, 26.4, MINE, 60, (20, 32, 42)), at("cart", O.minecart, 16.2, 33.6, MINE, 20, (20, 32, 42))
for x, y, s in ((33.8, 18.6, 64), (33.3, 18.7, 48), (28.6, 16.0, 64), (35.8, 14.8, 64), (32.6, 12.0, 64), (32.1, 11.9, 48), (31.3, 17.2, 64), (25.9, 23, 64), (22.9, 24.4, 48), (18.0, 31.9, 64), (15.4, 32, 64), (16.6, 12, 64), (14.4, 14.2, 48), (17.2, 14.3, 48)):
    crate(x, y, s, MINE)
for k, x, y, d_, up in (("seam0", 28.2, 12.8, 180, 60), ("seam1", 31, 11.8, 90 + 180, 64), ("seam2", 36, 15, 0, 60), ("seam1", 33, 18.8, 90, 58), ("seam0", 29, 18.6, 90, 66), ("seam1", 23.4, 23.4, 180, 56), ("seam0", 15.6, 12.4, 270, 60), ("seam2", 16.4, 14, 0, 56), ("seam1", 16.4, 33.6, 90, 60), ("seam2", 18.2, 33, 0, 64), ("seam0", 26, 25.6, 0, 60), ("seam2", 24, 20.6, 180, 60), ("seam0", 20.6, 26.6, 120, 60)):
    put(k, x, y, d_, MINE, up)


# ------------------------------------------------------------ lamps: in the mine they hang on the generator
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.name in ("big hole", "light well") or "shaft" in a.name or "breather" in a.name:
        continue
    deep = a.z0 < -20
    nx, ny = max(1, round((x1 - x0) / 330)), max(1, round((y1 - y0) / 330))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            if not a.poly.buffer(-14).contains(Point(x, y)):
                x, y = a.poly.representative_point().coords[0]
            w.mains = "minelight" if deep else None
            if any(z[2].open and z[0] <= a.z1 <= z[1] for z in w.heights(x, y)):                          # the mouth of a tunnel: daylight
                continue
            w.light(round(x), round(y), round(a.z1 - 34), 170 if deep else 190, (255, 208, 142) if deep else (255, 226, 184))
            w.mains = None
            if deep:
                w.light(round(x), round(y), round(a.z1 - 50), 16, (150, 176, 220))                    # what is left when the lamps are out
            w.model("bulb", O.bulb, round(x), round(y), a.z1, 0)

# ------------------------------------------------------------ sound: a few birds far away
import sitemarks as K  # noqa: E402
D_.site("A", K.opalinlay, 90, 24, 92, 90)
D_.site("B", K.bentrail, 90, 26, 84, 108)        # what marks the two sites
w.marks = {}
w.meta["lead"] = {}
w.sounds = {"birds": (bed(("4-187769-A-14", "4-223127-A-14"), 52, 6, 1100, (6, 12)), True)}
for i, (x, y, z, r_, v) in enumerate(((5.4, 17, 260, LARGE, 2), (24, 24, 380, LARGE, 2), (42.6, 26, 260, LARGE, 2), (24, 41, 260, LARGE, 2))):
    w.sound(f"bed{i}", "birds", (*w.P(x * 128, y * 128), z), r_, v)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=.98, haze=(226, 206, 184))
