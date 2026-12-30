"""What stands in the base and around it. Positions are in cells of 128 units."""
import random
import medina as M
import waysigns

rnd = random.Random(11)
D_ = Dress(w)
D_.frail = {"oxytank": (3, 40)}
w.loose = []
w.add("crate", M.pic("crate"), 1)


def at(name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, x * 128, y * 128, z, yaw, box, more)


def crate(x, y, s=64, z=0):
    w.crate(*w.P(x * 128, y * 128), s, s, z)


def B(x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(x0 * 128, y0 * 128), z0, *w.P(x1 * 128, y1 * 128), z1, tex, m.detail if to is None else to)


def ngonbox(x, y, r, z0, z1, tex, n=8, r2=None, to=None):
    X, Y = w.P(x * 128, y * 128)
    m.hull([(round(X + q * math.cos((i + .5) * math.tau / n)), round(Y + q * math.sin((i + .5) * math.tau / n)), z) for i in range(n) for q, z in ((r, z0), (r if r2 is None else r2, z1))], tex, m.detail if to is None else to)


def wedge(x0, y0, x1, y1, z0, z1, axis, tex):
    """Ramp in a box: rises from the first to the second edge along axis 0 (x) or 1 (y)."""
    a, b = w.P(x0 * 128, y0 * 128), w.P(x1 * 128, y1 * 128)
    P = [(*a, z0), (a[0], b[1], z0), (b[0], a[1], z0), (*b, z0)]
    P += [(b[0], a[1], z1), (*b, z1)] if axis == 0 else [(a[0], b[1], z1), (*b, z1)]
    m.hull(P, tex, m.detail)


def pane(x0, y0, x1, y1, z):
    b = []
    m.box(*w.P(x0 * 128, y0 * 128), z, *w.P(x1 * 128, y1 * 128), z + 4, "pane", b)
    m.ent("func_breakable", b, material=0, health=30, rendermode=2, renderamt=70, zhlt_lightflags=0)


w.add("pane", F_.dyed("blue_metal_plate", (150, 190, 206), 64, 64, contrast=.3), 1)
for i, (x, y, yaw, wide, h) in enumerate(LOCKS):
    L.airlock(w, x, y, yaw, wide, h, 0, f"lock{i}")
L.gravity(w, dense=("greenhouse", "hatch", "shaft"))

# ------------------------------------------------------------ A: the rocket on its pad
ngonbox(8.5, 30, 210, A_, A_ + 40, {"*": "steel", "top": "concrete"})
for x0, y0, x1, y1, z0, z1, ax in ((7.9, 27.6, 9.1, 28.5, A_, A_ + 40, 1), (6.1, 29.4, 7, 30.6, A_, A_ + 40, 0)):
    wedge(x0, y0, x1, y1, z0, z1, ax, {"*": "steel"})
rocket = lambda: A.thing("sk_redstone", 560, 740, size=512, light=1.3, squash=(1.35, 1.35, .8), body=("clump", 110))  # noqa: E731
at("rocket", rocket, 8.5, 30, A_ + 40, 0, (36, 36, 560))
at("gantry", lambda: L.gantry(300, 60), 9.75, 30.3, A_ + 40, 0)
for z in (A_ + 40 + 96, A_ + 40 + 196):
    X, Y = w.P(9.75 * 128, 30.3 * 128)
    m.box(X - 64, Y - 64, z, X + 64, Y + 24, z + 6, {"*": "steel", "top": "plate"}, m.detail)
    for s in (-1, 1):
        m.box(X + s * 62 - 2, Y - 64, z + 6, X + s * 62 + 2, Y + 24, z + 38, "steel", m.detail) if s > 0 else None
for sx in (-1, 1):
    for sy in (-1, 1):
        X, Y = w.P(9.75 * 128, 30.3 * 128)
        w.ghost(X + sx * 60 - 5, Y + sy * 60 - 5, A_ + 40, X + sx * 60 + 5, Y + sy * 60 + 5, A_ + 340)
for x, y, s, z in ((5.4, 28.4, 64, 0), (5.4, 28.9, 48, 0), (11.6, 28.6, 64, 0), (11.6, 33, 64, 0), (12.1, 33, 64, 0), (11.6, 33, 48, 64), (6.4, 33.2, 64, 0), (8.2, 34.2, 64, 0)):
    crate(x, y, s, A_ + z)

# ------------------------------------------------------------ B: the drill over its hole
ngonbox(33.5, 11.9, 150, B_, B_ + 16, {"*": "hazard", "top": "plate"})
at("derrick", lambda: L.derrick(396, 128, 34), 33.5, 11.9, B_, 0)
X, Y = w.P(33.5 * 128, 11.9 * 128)
for sx in (-1, 1):
    for sy in (-1, 1):
        w.ghost(X + sx * 122 - 9, Y + sy * 122 - 9, B_ + 16, X + sx * 122 + 9, Y + sy * 122 + 9, B_ + 90)
m.box(X - 9, Y - 9, B_ + 16, X + 9, Y + 9, B_ + 380, "steel", m.detail)
at("minedrill", lambda: A.thing("sk_miningdrill", 600, 190, size=256, sat=.8, body=("clump", 40)), 35.9, 9.4, B_, 200, (92, 38, 74))
for x, y in ((31, 9.4), (31, 13.6)):
    at("scigen", lambda: A.thing("sk_scigen", 300, 100, size=256, body=("clump", 30)), x, y, B_, 90, (50, 28, 82))
for x, y, s, z in ((36.4, 12.9, 64, 0), (36.4, 13.4, 64, 0), (36.4, 13.1, 64, 64), (32.6, 8.6, 64, 0), (30.3, 11.9, 64, 0), (33.9, 8, 48, 0)):
    crate(x, y, s, B_ + z)
for i in range(4):                                                                 # the glass lid over the shaft
    pane(32.35 + (i % 2) * 1.15, 10.75 + (i // 2) * 1.15, 33.5 + (i % 2) * 1.15, 11.9 + (i // 2) * 1.15, 0)
B(32.3, 11.87, -4, 34.7, 11.93, 6, "steel"), B(33.47, 10.7, -4, 33.53, 13.1, 6, "steel")

# ------------------------------------------------------------ the greenhouse: beds, racks, a roof of glass that breaks
for x in (12.2, 13.8, 15.4, 16.97):
    B(x - .03, 18.4, 148, x + .06, 25, 160, "steel")
for y in (18.4, 20.05, 21.7, 23.35, 24.93):
    B(12.2, y - .03, 148, 17, y + .06, 160, "steel")
for i in range(3):
    for j in range(4):
        pane(12.24 + i * 1.6, 18.44 + j * 1.65, 13.8 + i * 1.6, 20.05 + j * 1.65, 154)
w.indoor = True
nft = lambda: A.thing("sk_nft", 230, 92, size=128, body=("clump", 46))  # noqa: E731
for x, y in ((13.3, 19.6), (15.9, 19.6), (13.3, 23.6), (15.9, 23.6)):
    at("nft", nft, x, y, 0, 0, (34, 46, 78))
lettuce = lambda: A.thing("sk_lettuce", 60, 24, size=64)  # noqa: E731
w.add("soil", F_.dyed("sandy_gravel_02", (74, 62, 52), 128, 128, contrast=.7), 1)
for x0, y0, x1, y1 in ((14.2, 18.7, 14.9, 20.6), (14.2, 22.5, 14.9, 24.6)):
    B(x0, y0, 0, x1, y1, 26, {"*": "steel", "top": "soil"})
    for i in range(4):
        for j in range(2):
            at("lettuce", lettuce, x0 + .2 + j * .32, y0 + .25 + i * .45, 25, rnd.randrange(360))

# ------------------------------------------------------------ hub, workshop, crew, lab, garage
desk = lambda: A.thing("sk_consoledesk", 280, 110, size=256, light=1.5, body=("clump", 40))  # noqa: E731
ngonbox(21, 21.5, 74, 0, 34, {"*": "steel", "top": "plate"}), ngonbox(21, 21.5, 44, 34, 40, "glow")
for x, y, yaw in ((19.6, 23.6, 0), (22.6, 23.7, 0)):
    at("consoledesk", desk, x, y, 0, yaw, (54, 26, 44))
rack = lambda: A.thing("sk_servers", 300, 88, size=256, light=1.4, body=("clump", 40))  # noqa: E731
for x, y, yaw in ((26, 17.8, 0), (27.1, 17.8, 0), (29.9, 15.5, 180)):
    at("servers", rack, x, y, 0, yaw, (22, 24, 88))
office = lambda: A.thing("metal_office_desk", 200, 92, size=128, body=("clump", 26))  # noqa: E731
at("office", office, 28.6, 16.8, 0, 90, (46, 22, 36)), at("office", office, 22.8, 15, 0, 0, (46, 22, 36))
shelf = lambda: L.shelves()  # noqa: E731
for x, y, yaw in ((18.6, 16, 90), (23.8, 17, 90), (30.2, 27.8, 0), (31.4, 27.8, 0), (29.9, 21.8, 0)):
    at("shelves", shelf, x, y, 0, yaw, (24, 11, 92))
bunk = M.bunk if hasattr(M, "bunk") else None
table, stool = lambda: A.thing("metal_office_desk", 200, 96, size=128, body=("clump", 26)), lambda: A.thing("SchoolChair_01", 120, 38)  # noqa: E731
at("mess table", table, 27.4, 20.4, 0, 0, (48, 23, 36))
for dx, dy, yaw in ((-.2, -.42, 180), (.25, -.42, 170), (0, .42, 0)):
    at("chair", stool, 27.4 + dx, 20.4 + dy, 0, yaw, (10, 10, 20))
w.add("sheet", F_.dyed("hessian_230", (186, 192, 198), 64, 64, (0, 0, .4, .4), contrast=.6), 1), w.add("blanket", F_.dyed("hessian_230", (64, 92, 122), 64, 64, (0, 0, .4, .4), contrast=.8), 1)
for x in (25.25, 28.0):                                                           # bunks built into the north wall, two high
    for z in (18, 72):
        B(x, 24.2, z, x + .75 * 0 + .8, 24.8, z + 5, "steel"), B(x + .03, 24.23, z + 5, x + .77, 24.77, z + 12, "sheet"), B(x + .25, 24.2, z + 12, x + .78, 24.78, z + 14, "blanket")
    for dx in (0, .8):
        B(x + dx - (.05 if dx else 0), 24.2, 0, x + dx + (0 if dx else .05), 24.25, 78, "steel")
suit = lambda: A.thing("sk_spacesuit", 300, 74, size=256, body=("clump", 28))  # noqa: E731
at("spacesuit", suit, 33.4, 22.55 - .02, 0, 0) if False else at("spacesuit", suit, 22.3, 14.85, 0, 180, (14, 12, 72)) if False else at("spacesuit", suit, 25.7, 23, 0, 90, (14, 14, 72))
rover = lambda: A.thing("sk_moonrover", 640, 150, size=512, body=("clump", 70))  # noqa: E731
at("rover", rover, 34.7, 28.6, 0, 90, (74, 46, 84)), at("rover", rover, 7.9, 6.2, 0, 35, (74, 46, 84)), at("rover", rover, 36.4, 24.2, 0, 54, (74, 46, 84))
for x, y, s, z in ((30.4, 33.3, 64, 0), (30.9, 33.3, 64, 0), (30.4, 33.3, 48, 64), (35.8, 33.4, 64, 0), (33.6, 33.4, 64, 0), (33.6, 30.9+.6, 64, 0), (18.4, 14.7, 64, 0), (20, 16.8, 48, 0), (25.5, 18, 0, 0), (18.6, 20.2, 64, 0), (18.6, 20.7, 48, 0),
                   (22.6, 18.9, 64, 0), (25.4, 21.6, 0, 0), (28, 18, 0, 0), (30, 17.7, 48, 0), (25.4, 27.9, 0, 0)):
    if s:
        crate(x, y, s, z)
w.indoor = False
# ------------------------------------------------------------ outside
at("lander", lambda: A.thing("sk_landerpod", 400, 330, size=512, body=("turned", 16, 10, 88)), 4.4, 6.6, 0, 20, None)
ngonbox(4.4, 6.6, 150, 24, 60, "NULL", r2=158, to=m.small), ngonbox(4.4, 6.6, 158, 60, 262, "NULL", r2=100, to=m.small), ngonbox(4.4, 6.6, 40, 0, 24, "NULL", to=m.small)
at("dish", lambda: A.thing("sk_dish", 420, 170, size=256), 27.2, 24, 160, 200, (24, 24, 90)), at("dish", lambda: A.thing("sk_dish", 420, 170, size=256), 8.8, 9, 0, 30, (24, 24, 90))
for x, y in ((14.6, 10.4), (16.7, 11.9), (18.8, 10.4), (20.9, 11.9), (22.6, 10.6), (14.6, 12.7)):       # solar field: cover, and a slope one can walk on
    at("solar", L.solar, x, y, 0, 0)
    X, Y = w.P(x * 128, y * 128)
    w.ghosthull([(round(X + i), round(Y + j * 42), 59 + j * 33 + k) for i in (-95, 95) for j in (-1, 1) for k in (-2, 4)])
    for i in (-57, 57):
        w.ghost(round(X + i - 4), round(Y - 4), 0, round(X + i + 4), round(Y + 4), 52)
for x, y, r, h, wd, k in ((4.6, 16.2, 62, 26, 60, 1), (7.4, 21.8, 0, 0, 0, 2), (36.6, 20.4, 60, 26, 58, 3), (19.6, 34.7, 58, 24, 56, 4), (29.9, 12.2, 56, 26, 54, 5), (12.2, 9, 58, 24, 56, 6)):
    if r:
        L.crater(w, x, y, r, h, wd, 0, 10, k)
for k, x, y, u, yaw, z in ((2, 4.3, 12.3, 110, 100, 0), (4, 38.6, 26.6, 120, 10, 0), (5, 37.6, 16, 100, 70, 0), (2, 24, 33.9, 110, 200, 0), (6, 16.4, 32.9, 96, 300, 0), (3, 26, 8.8, 100, 20, 0), (1, 30.3, 10.4, 110, 250, 0),
                           (4, 4.6, 31.6, 130, 30, A_), (5, 12.4, 30.6, 100, 120, A_), (7, 2.9, 3.6, 110, 60, 0), (6, 4.2, 14.5, 90, 10, 0)):
    q = L.rock(k, u)
    lo, hi = q.bounds()
    at(f"moonrock{k}", lambda: q, x, y, z - 6, yaw, (lo[0] * .72, lo[1] * .72, 0, hi[0] * .72, hi[1] * .72, hi[2] * .86))  # noqa: B023
for x, y, s in ((6.2, .2, 64), (6.2, .7, 48), (3, 8.4, 64), (6.4, 9.6, 64), (22.3, 12.5, 64), (13.6, 9.9, 64), (18.2, 13, 48), (31.4, 12.7, 64), (37.4, 11, 64), (37.4, 11.5, 48), (28.8, 9.8, 64), (6.7, 18.2, 64), (4.9, 23, 64), (18, 33.9, 64), (25, 33, 64), (25, 33.5, 48),
                (38.6, 28.8, 64), (34.8, 21.2 - .9, 64), (38.2, 19.4, 48), (24.7, 9.4, 48)):
    crate(x, y, s)
for x, y, s, z in ((23.9, 19.2, 64, 208), (13.2, 17.95, 0, 160), (19.4, 17.9, 0, 160), (26, 16.2, 64, 160), (28.8, 20, 64, 160), (30, 28, 64, 208), (22.6, 26.6, 64, 160), (24, 16.8, 48, 160)):
    if s:
        crate(x, y, s, z)
tank = lambda: A.thing("sk_oxytank", 180, 50, size=128)  # noqa: E731
w.rungs(24.2 * 128, 22.5 * 128, 0, 0, 208, 44)

cargo, ammo = lambda: A.thing("sk_cargocrate", 200, 74, size=256, light=1.3, body=("clump", 30)), lambda: A.thing("sk_ammobox", 250, 54, size=128, light=.85, body=("clump", 24))  # noqa: E731
q = cargo().bounds()
cb = (*q[0][:2], 0, *q[1])
q = ammo().bounds()
ab = (*q[0][:2], 0, *q[1])
for x, y, z, yaw in ((33.1, 30.2, 0, 0), (33.1, 30.9, 0, 0), (34.7, 32.9, 0, 90), (35.7, 31.9, 0, 0), (34.7, 30.9, 0, 90), (22.9, 22.6, 0, 20), (19.5, 19.4, 0, 45), (18.1, 22.6, 0, 90), (22.9, 16.9, 0, 0), (26, 24.0 - .9, 0, 90),
                       (14.2, 21.4, 0, 0), (30.9, 10.6, B_, 30), (35, 14, B_, 0), (31.5, 10.2, 0, 15), (36.7, 13.6, 0, 70), (13.9, 11.7, 0, 0), (7.9, 26.8, A_, 20)):
    at("cargo", cargo, x, y, z, yaw, cb)
for x, y, z, yaw in ((31.6, 33.5, 0, 0), (34.4, 33.5, 0, 10), (24, 14.9, 0, 90), (19.4, 14.9, 0, 0), (26, 15.6, 0, 90), (32.4, 27.8, 0, 0), (36.9, 10.8, B_, 90), (30, 24.4 - .6, 0, 90)):
    at("ammobox", ammo, x, y, z, yaw, ab)
w.add("vent", F_.dyed("painted_metal_shutter", (176, 180, 180), 128, 128, contrast=1.1), 1)
for x0, y0, x1, y1, z0, z1 in ((20, 13.86, 21.6, 15, 160, 236), (22.7, 13.7, 23.5, 15.7, 160, 240), (23.4, 25.5, 24.6, 27.7, 160, 264), (31, 30.2, 32, 32.6, 208, 284), (26.6, 27.6, 27.2, 29.4, 160, 226), (33.4, 30.2, 35, 31, 208, 262), (15.0, 17.9, 16.6, 18.3, 160, 214)):   # cooling units on the roofs
    B(x0, y0, z0, x1, y1, z1, {"*": "vent", "top": "steel"})
ngonbox(21, 21.5, 190, 208, 250, "panel", 12, 170), ngonbox(21, 21.5, 170, 250, 282, "panel", 12, 90)            # the dome of the hub

# ------------------------------------------------------------ marks and signs
D_.site("A", L.quilt_a, 90, 40, 100, 108, eye=(-256, 0)), D_.site("B", L.cores_b, 90, 20, 84, 108)
AA, BB = ("", "PAD", "A"), ("", "DRILL", "B")
for x, y, deg, z, rows in ((21, 20.2, 135, 0, ((AA, 110), (BB, 300))), (28.6, 32, 180, 0, ((AA, 180),)), (35, 31.4, 0, 0, ((BB, 0),)), (21, 15.6, 90, 0, ((AA, 90), (BB, 0))), (27.6, 20.6, 270, 0, ((BB, 270),)), (14.6, 21.6, 90, 0, ((AA, 90),)), (28, 16.4, 180, 0, ((BB, 200),)),
                        (29, 23.6, 0, 0, ((BB, 0),))):
    try:
        D_.sign(waysigns.make("moonbase"), x * 128, y * 128, deg, z + 84, [(*a, to) for a, to in rows])
    except (SystemExit, AssertionError) as e:
        print("WARNING, no sign:", x, y, e)

# ------------------------------------------------------------ portholes and broken rock along the walls
hole, n_ = L.porthole, 0
for a, b, lo, hi, tex, q_, home, n in sorted(w.fronts(150), key=lambda f: (f[0][0], f[0][1], f[2])):
    if not q_.open or tex != "panel" or hi - q_.z0 < 110:
        continue
    k, yaw = int(math.dist(a, b) // 230), math.degrees(math.atan2(n[1], n[0])) - 90
    for i in range(k):
        p, z = a + (b - a) * (i + .5) / k, q_.z0 + 78
        if z - 22 < lo or any(math.dist(p, t[:2]) < t[2] + 26 and z - 20 < t[4] and z + 20 > t[3] for t in D_.taken):
            continue
        w.model("porthole", hole, *p, z, yaw)
        n_ += 1
print("portholes:", n_)
c_ = w.P(0, 0)
L.talus(w, skip=[((t[0] - c_[0]), (t[1] - c_[1]), t[2] + 40) for t in D_.taken] + [(x * 128, y * 128, r * 128) for x, y, r in ((12.4, 27.4, 1.3), (17.2, 13.4, 1.2), (13.6, 28.4, 1.2), (9, 21.5, 1), (35, 22, 1), (38, 18, 1.1), (38.2, 12.6, 1), (38, 30, 1.2), (26.6, 33.1, 1.2))])

# ------------------------------------------------------------ lamps
w.add("lampcase", F_.dyed("rusty_painted_metal", (110, 114, 118), 32, 32), 1)
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.name.startswith(("door", "lock", "hatch", "shaft")):
        continue
    if a.base and int(a.name[-1]) % 3 != 1:                                    # slopes are laid in short pieces: a lamp in every third
        continue
    nx, ny = max(1, round((x1 - x0) / 360)), max(1, round((y1 - y0) / 360))
    cave = a.wall == "rock"
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            if not a.poly.buffer(-34).contains(Point(x, y)):
                x, y = a.poly.centroid.coords[0]
            if any(z[2].open and z[0] <= a.z1 <= z[1] for z in w.heights(x, y)) or a.base and i + j:
                continue
            X, Y = round(x), round(y)
            w.light(X, Y, round(a.z1 - (30 if not a.base else a.base / 2 + 30)), 150 if a.base or a.name.startswith("tube") else 215, (255, 206, 150) if cave else (232, 240, 255))
            if not a.base and not a.name.startswith("airlock"):
                m.box(X - 40, Y - 9, a.z1 - 5, X + 40, Y + 9, a.z1, {"*": "lampcase", "bottom": "glow"}, m.detail)
w.light(*w.P(33.5 * 128, 13.4 * 128), B_ + 120, 220, (255, 214, 160))

w.marks, w.meta["lead"], w.sounds = {}, {}, {}
L.sky(w.out / "gfx" / "env", w.sky, SUN, earth=(200, 30), wide=9)
