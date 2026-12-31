"""Everything that stands, hangs and sounds in the medina. Runs inside generate.py, after the town is carved. Positions are plan positions."""
import random
import medina as M
import shapes as SH
from venice import flat_view
from PIL import Image
from paint import liquid

rnd = random.Random(26)
w.add("crate", M.pic("crate"), 1)
w.lod_near, w.lod_inner, w.lod_rooms, w.lod_far, w.sector_size = 220, 240, 640, 900, 400
w.loose = []                                                                          # small crates break
taken = []                                                                                     # wall spots in use: (x, y, half width, z0, z1) in the world


def light_version(name, mesh, n):
    """From 480 units on, a baked version with n triangles is enough."""
    w.middle[name] = w.simple[name] = A.low(mesh, n, "low_" + name, 64)


for n_, f_, k_ in (("lantern", lambda: M.lantern(), 60), ("jars1", lambda: M.jars(1), 90), ("jars2", lambda: M.jars(2), 70), ("tray", M.tray, 60), ("cat", M.cat, 120), *((f"goods{i}", lambda i=i: M.goods(i, 2 if i == 4 else 3), 80) for i in (1, 2, 3, 4))):
    light_version(n_, f_(), k_)


def at(name, mesh, x, y, z, yaw=0, box=None, lit=None):
    """Free-standing thing; box = half length, half depth, height of its solid shape (its middle at the origin), or six numbers."""
    X, Y = w.P(x, y)
    X, Y = w.nudged(name, X, Y) or (X, Y)
    w.model(name, mesh, X, Y, z, yaw)
    if box:
        b = box if len(box) == 6 else (-box[0], -box[1], 0, box[0], box[1], box[2])
        w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(i, j, z + k) for i in (b[0], b[3]) for j in (b[1], b[4]) for k in (b[2], b[5])])])
        w.footprint(name, w.turned2(X, Y, yaw, [(b[0], b[1]), (b[3], b[1]), (b[3], b[4]), (b[0], b[4])]), z, "earth")


def wall(name, mesh, x, y, deg, z, wide=40, tall=60, box=None, off=0):
    """Thing on the wall that you see from (x, y) in direction deg."""
    hit = w.wall_at(x, y, z + 6, deg, 700)
    assert hit, f"{name}: no wall seen from {(x, y)} at {deg}"
    X, Y, n = hit
    taken.append((X, Y, wide / 2, z - (110 if name.startswith('carpet') else 10), z + tall))
    yaw = math.degrees(math.atan2(n[1], n[0])) - 90
    X, Y = X + n[0] * off, Y + n[1] * off
    w.model(name, mesh, X, Y, z, yaw)
    if box:
        w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(i, j, z + k) for i in (-box[0], box[0]) for j in (0, box[1]) for k in (0, box[2])])])
    return X, Y, yaw, n


def clear(x, y, deg, z, half, tall):
    """The direction closest to deg in which a thing of this size finds a flat, free piece of wall."""
    for d_ in sorted(range(-80, 81, 5), key=abs):
        hit = w.wall_at(x, y, z + 6, deg + d_, 700)
        if not hit or any(math.dist(hit[:2], t[:2]) < half + t[2] + 6 and z < t[4] and z + tall > t[3] for t in taken):
            continue
        X, Y, n = hit
        back = math.degrees(math.atan2(-n[1], -n[0]))
        px, py = np.array((X, Y)) + n * 24 + np.array(w.P(0, 0)) * -1
        ok = True
        for u in (-half, -half / 2, half / 2, half):
            for z_ in (z + 2, z + tall - 2):
                q = w.wall_at(px - n[1] * u, py + n[0] * u, z_, back, 40)
                ok = ok and q is not None and abs(math.dist(q[:2], (X + 24 * n[0] - n[1] * u, Y + 24 * n[1] + n[0] * u)) - 24) < 1.5
        if ok:
            return deg + d_
    raise SystemExit(f"no free wall for a sign at {(x, y)} towards {deg}")


def lamp(x, y, deg, z, v=130):
    X, Y, _, n = wall("lantern", lambda: M.lantern(), x, y, deg, z, 30, 10)
    w.light(round(X + n[0] * 44), round(Y + n[1] * 44), z - 30, v, (255, 196, 120))


def bulb(x, y, z, v=150, rgb=(255, 206, 140), hang=True):
    X, Y = w.P(x, y)
    if hang:
        w.model("hanglamp", lambda: M.lantern(0), X, Y, z)
    w.light(X, Y, z - 44, v, rgb)


def trim(tex, light):
    """Plaster a shade lighter or darker than the wall around it."""
    im = w.tex[tex]
    c = np.array((im[0] if isinstance(im, tuple) else im).convert("RGB")).reshape(-1, 3).mean(0) * light
    c = c * min(1, 232 / c.max())
    return "trim_" + "+".join(str(min(235, int(v) // 6 * 6)) for v in c)


# ------------------------------------------------------------ every way in: a horseshoe arch in smooth plaster, with cut tiles where the rich live and brick elsewhere (finish.py)
import finish  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from streets import Dress  # noqa: E402
D_ = SimpleNamespace(w=w, taken=taken, clear=clear, front=lambda *a, **k: Dress.front(D_, *a, **k))
_t = M.pic("tiles").resize((86, 52), Image.LANCZOS)
_r = Image.new("RGB", (256, 256))
for i in range(3):
    for j in range(5):
        _r.paste(_t, (i * 86, j * 52))
FI = finish.Finish(w, D_, finish.Style(F_.surface("rabdentse_ruins_wall", 128, 128, 1.5), M.pic("old"), _r, slope=.5, out=14), join=True)
SILL = F_.surface("stone_embedded_tiles", 64, 64, 1.0, part=(0, 0, .25, .25))
BAND = {"chalk": "zel_blue+turq+ochre", "blue": "zel_blue+turq+ochre", "rose": "zel_red+ochre+black", "turquoise": "zel_green+blue+ochre"}


def arched(tex, L, h, level, out, back):
    if tex == "drain" or tex not in w.tex:
        return None
    foot_ = FEET.get(tex, (0, 'umber'))[1]
    band = M.pic(BAND[tex]) if tex in BAND else M.pic(trim(foot_ if foot_ in w.tex and not foot_.startswith('zel') else 'umber', 1.15))
    return f"arch_{tex}{L}x{h}{'' if out else 'in'}{'' if level else 's'}{back or ''}", lambda: finish.moorish(M.pic(trim(tex, 1.1 if out else 1.0)), band, L, h, SILL if level else None, outdoors=out, back=back)


FI.mouths(stone=("drain",), make=arched)
# ------------------------------------------------------------ special walls first
lamp(1200, 1090, 90, 150), lamp(1560, 1200, 180, 170), lamp(1840, 1390, 90, 180), lamp(2240, 1430, 270, 180), lamp(2830, 1800, 180, 200), lamp(2900, 2150, 180, 230), lamp(3080, 1290, 90, 150), lamp(3400, 1200, 180, 140)
lamp(3780, 1270, 90, 140), lamp(4620, 2000, 0, 140), lamp(4390, 2360, 180, 190), lamp(4050, 2570, 90, 260), lamp(3310, 2800, 270, 270), lamp(3370, 3260, 90, 310), lamp(2890, 3470, 180, 320), lamp(2900, 3760, 135, 350), lamp(3180, 4040, 180, 390)
lamp(4240, 4180, 180, 370), lamp(4380, 3280, 0, 300), lamp(4460, 2880, 180, 290), lamp(2320, 3580, 90, 330), lamp(1770, 3260, 180, 290), lamp(1610, 3040, 0, 260), lamp(1130, 2320, 180, 240), lamp(930, 1880, 180, 220), lamp(1080, 1480, 180, 150)
for k, (x, y, d, z) in enumerate(((1700, 2700, 270, 262), (1960, 2750, 90, 262), (2420, 2730, 90, 262), (2200, 2050, 0, 260), (2520, 3690, 90, 330), (2700, 2560, 0, 0), (3330, 3260, 270, 310), (1790, 3300, 0, 300))):
    if z:
        wall(f"carpet{k % 4}", lambda k=k: M.carpet(k % 4, 104), x, y, d, z, 80, 0)


# the public oven
_o = wall("oven", lambda: M.oven(trim("rose", .98)), 2780, 1420, 62, 32, 200, 200, (58, 56, 90))
w.model("smoke", M.smoke, _o[0] + _o[3][0] * 11, _o[1] + _o[3][1] * 11, 222), w.light(round(_o[0] + _o[3][0] * 84), round(_o[1] + _o[3][1] * 84), 76, 90, (255, 150, 70))

import waysigns  # noqa: E402
from streets import signwall  # noqa: E402
# ------------------------------------------------------------ the way to the sites where the way splits: (standing at, looking to, height, rows of (Arabic, Latin, site, where it lies))
TAN, FUN, SOUK, KAS = ("دار الدباغ", "TANNERY", "A"), ("الفندق", "FUNDUQ", "B"), ("السوق", "SOUK", ""), ("القصبة", "KASBAH", "")
for x, y, deg, z, rows in ((1170, 1130, 50, 118, ((SOUK, 135), (TAN, 0))), (1490, 2720, 60, 236, ((FUN, 0),)), (2740, 1420, 20, 136, ((FUN, 100), (TAN, 330))), (2480, 2700, 60, 232, ((FUN, 0),)), (3560, 1190, 20, 104, ((TAN, 0),)),
                           (3640, 2760, 270, 250, ((TAN, 0), (FUN, 180))), (4430, 2480, 0, 220, ((KAS, 90), (TAN, 270))), (2900, 3740, 200, 330, ((FUN, 285), (SOUK, 270))), (4420, 3560, 0, 312, ((TAN, 270),)), (4250, 4250, 330, 392, ((TAN, 285),)), (3240, 4200, 180, 368, ((FUN, 225),))):
    rows = [q for q in rows if q[0][2]]                            # only the sites are shown; other places one learns
    if not rows:
        continue
    mk = waysigns.make("medina")
    deg, _, out_, _, z = signwall(w, taken, mk, x, y, deg, z, [(*q, to) for q, to in rows], reach=700)
    wall("sign_" + "_".join(f"{q[1][:3]}{q[3]}" for q in out_), lambda: mk(out_), x, y, deg, z, 72, 40)
    print("sign", out_, "at", (x, y), "seen towards", deg)
wall("slate", lambda: M.slate(("الكريدي", "غدا", "CREDIT?", "TOMORROW")), 1700, 2660, clear(1700, 2660, 280, 176, 18, 40), 176, 40, 44)

# ------------------------------------------------------------ house fronts
DOORS = (("blue", "zel_blue+turq+ochre"), ("brown", "zel_green+blue+ochre"), ("green", "zel_green+black+ochre"), ("red", "zel_red+ochre+black"))
STYLE = {"blue": ("blue", 0), "turquoise": ("green", 0), "ochre": ("brown", 1), "rose": ("brown", 2), "chalk": ("blue", 0), "honey": ("green", 1), "sand": ("brown", 3), "brick": ("brown", 3)}
count, doors_at, boxes_at = [0, 0, 0], [], []
for x, y, z, r_ in ((1110, 1080, 16, 90), (1690, 2600, 128, 95), (2130, 2895, 128, 90), (3790, 2700, 144, 90), (2800, 3790, 224, 90), (1010, 2120, 96, 40), (1690, 1160, 32, 50), (2290, 1370, 48, 60), (1960, 2690, 128, 50), (2330, 2840, 128, 60), (3100, 1330, 16, 60),
                    (3600, 1290, 0, 30), (1960, 3630, 192, 70), (2840, 3310, 184, 60), (4500, 2960, 160, 60), (4490, 3580, 208, 60), (4160, 2510, 112, 50), (330, 700, 0, 60)):
    taken.append((*w.P(x, y), r_, z, z + 120))                                                  # goods stand here: no door behind them


for a, b, lo, hi, tex, q, home, n in w.fronts(46):
    if tex == "sand" and q.open and hi == q.z1 and (q.z0 >= -60 or q.name == "tannery"):
        l_ = round(math.dist(a, b) / 8) * 8
        w.model(f"crenel{l_}{'f' if q.name == 'fort' else ''}", lambda: M.crenel(l_, flat=q.name == "fort"), *((a + b) / 2 - n * 12), hi, math.degrees(math.atan2(n[1], n[0])) - 90)
FI.roofs([t for t in FEET if t != "sand"] + ["brick"], low=90, high=700, deep=16, chimneys=0, all_=True)          # flat roofs: only a coping of glazed tiles on rafters

HOMES, open_ = {}, {o[6] for o in FI.over}
for f in sorted(FI.pieces, key=lambda f: (f[0][0], f[0][1], f[2])):
    a, b, lo, hi, tex, q, home, n = f
    if q.open and lo == q.z0 and hi == q.z1 and home is not None and (q.z0 >= -60 or q.name == "tannery") and (q.rank or hi - lo >= 170):
        HOMES.setdefault(home, []).append(f)


def spot(p, half, z0, z1):
    return not any(math.dist(p, t[:2]) < half + t[2] + 8 and z0 < t[4] and z1 > t[3] for t in taken)


for home, V in sorted(HOMES.items(), key=lambda v: str(v[0])):                       # one family, one house: windows in rows that keep the same distance to the coping, one door in the middle of the best wall
    r = random.Random(repr(home))
    tex = V[0][4]
    grille, k = STYLE.get(tex, ("brown", 1))
    low_row, tile_ = r.random() < .35, r.random() < .4
    bays = []
    for a, b, lo, hi, t_, q, _, n in V:
        L = math.dist(a, b)
        if L >= 100:
            K = max(1, int((L - 40) // 200))
            bays += [(a + (b - a) * (i + .5) / K, n, lo, hi, q, L, abs(i - (K - 1) / 2)) for i in range(K)]
    if (home not in open_ or sum(math.dist(f[0], f[1]) for f in V) > 1100) and tex != "sand" or tex == "sand" and r.random() < .5:
        can = [y for y in bays if not y[4].base and y[4].rank and y[5] >= 104 and y[3] - y[2] >= 170 and spot(y[0], 46, y[2], y[2] + 124) and abs(w.ground(*(y[0] + y[1] * 34))[0] - y[2]) < 1 and min([math.dist(y[0], p) for p in doors_at] + [9999]) > 330]
        if can and count[1] < 24:
            p, n, lo, *_ = max(can, key=lambda y: min(y[5], 400) - 60 * y[6])
            c, tile = DOORS[(k + r.randrange(2)) % 4]
            tile = tile if tile_ else trim(tex, .86)
            D_.front(f"door_{c}{tile[:5].strip(chr(95))}{tex}", lambda: M.door(c, tile=tile, trim=trim(tex, 1.1), step=8), *p, lo, math.degrees(math.atan2(n[1], n[0])) - 90, size=(128, 128))
            t = np.array((-n[1], n[0]))
            w.ghosthull([tuple(map(round, (*(p + t * i + n * j), lo + h_))) for i in (-50, 50) for j in (0, 18) for h_ in (0, 8)])
            taken.append((*p, 52, lo, lo + 130))
            count[1] += 1
            doors_at.append(tuple(p))
    for p, n, lo, hi, q, L, mid in bays:
        base = lo + (q.base or 0)
        for row, z in ((0, hi - 122), (1, hi - 236)):
            if z < base + 100 or row and not low_row or not spot(p, 32, z - 6, z + 88):
                continue
            box = bool(row == 0 and mid < .1 and L > 130 and q.rank and tex != "sand" and z > base + 150)     # the family's lattice bay, in the middle of a wall
            if box and any(math.dist(p, u) < 330 for u in boxes_at):
                box = False
            if box:
                boxes_at.append(tuple(p))
            D_.front(f"win_{grille}{int(box)}", lambda: M.window(grille, 52, 64, box=18 if box else 0, hood=True), *p, z, math.degrees(math.atan2(n[1], n[0])) - 90)
            taken.append((*p, 32, z - 6, z + 90))
            count[2] += 1
print("houses: %d, doors %d, windows %d, bays %d" % (len(HOMES), *count[1:], len(boxes_at)))
FI.rooms(("hall", "kitchen", "salon", "wool room", "vat room", "tea room"), every=62, skirt=0, least=20000)


# ------------------------------------------------------------ cloth and washing over the lanes
def over(name, mesh, x, y, z, yaw):
    """Tie something from wall to wall through a plan position: mesh(span)."""
    p, q = w.wall_at(x, y, z, yaw, 260), w.wall_at(x, y, z, yaw + 180, 260)
    if not p or not q or math.dist(p[:2], q[:2]) > 330:
        print(f"WARNING, nothing to tie {name} to at {(x, y, z)} yaw {yaw}")
        return
    L = round(math.dist(p[:2], q[:2])) + 6
    w.model(f"{name}_{L}", lambda: mesh(L), (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z, yaw)


for x, y, z, yaw, s, c in ((1090, 1610, 250, 0, 170, "band_indigo+white"), (1175, 2350, 300, 0, 170, "band_red+sand"), (4060, 2560, 330, 60, 160, "band_red+sand"), (3350, 3250, 350, 80, 160, "band_green+white"),
                           (1700, 3150, 330, 125, 160, "band_saffron+white"), (4600, 2060, 190, 120, 170, "band_red+sand")):
    over(f"awn_{c[5:8]}", lambda L: M.awning(L + 14, 110, c), x, y, z, yaw)
for k, (x, y, z, yaw, s) in enumerate(((2170, 1360, 215, 60, 150), (2880, 2210, 290, 10, 160), (3920, 2710, 330, 50, 160), (2840, 3440, 360, 0, 150), (1010, 1780, 230, 60, 170))):
    over(f"wash{k}", lambda L: M.washing(L, k), x, y, z, yaw)
for k, (x, y, z, yaw, s) in enumerate(((3380, 1200, 180, 80, 160), (3500, 1190, 190, 85, 240), (3740, 1270, 180, 70, 150), (3980, 1210, 185, 100, 150))):
    over(f"wool{k}", lambda L: M.skeins(L, k), x, y, z, yaw)
for (x0, y0), (x1, y1), wide in (((1600, 2725), (1840, 2690), 230), ((1850, 2692), (2050, 2800), 226), ((2070, 2805), (2320, 2762), 220), ((2340, 2755), (2510, 2680), 200)):     # slats over the souk
    n = round(math.dist((x0, y0), (x1, y1)) / 44)
    d = np.array((x1 - x0, y1 - y0)) / math.dist((x0, y0), (x1, y1))
    s = np.array((-d[1], d[0]))
    for i in range(n):
        c = np.array(w.P(x0, y0)) + d * (i + .5) * math.dist((x0, y0), (x1, y1)) / n
        m.hull([(*map(round, c + d * u + s * v * (wide / 2 + 26)), z) for u in (-9, 9) for v in (-1, 1) for z in (318, 326)], {"*": "beams"}, m.small)

# ------------------------------------------------------------ the caravan yard: carts only, nothing with an engine fits through these lanes
kit.H = lambda x, y: w.ground(x, y)[0]
at("cart", M.cart, 330, 700, 0, 75, (-46, -30, 0, 50, 30, 45))
w.crate(*w.P(640, 830), 64, 64, 0), w.crate(*w.P(704, 846), 48, 48, 0), w.crate(*w.P(300, 330), 64, 64, 0)


# ------------------------------------------------------------ one or two things per street
def kiosk(x, y, z, yaw, L, col, seed, step):
    """Stall whose cloth roof carries people: crate, roof, and from there further up."""
    w.middle[f"stall{seed}"] = w.simple[f"stall{seed}"] = M.stall(L, 54, col, seed, step, 4)
    at(f"stall{seed}", lambda: M.stall(L, 54, col, seed, step), x, y, z, yaw, (-L / 2, 0, 0, L / 2, 54, 42))
    X, Y = w.P(x, y)
    h = L / 2 + 8
    solid = lambda pts: w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(i, j, z + k) for i, j, k in pts])])  # noqa: E731
    solid([(i, j, k + d) for i in (-h, h) for j, k in ((68, 82), (-2, 111)) for d in (-5, 0)])
    x0 = L / 2 + 6 if step > 0 else -L / 2 - 50
    solid([(i, j, k) for i in (x0, x0 + 44) for j in (6, 50) for k in (0, 42)])


kiosk(1110, 1080, 16, 215, 120, "band_red+sand", 1, 1), kiosk(1690, 2600, 128, 8, 130, "band_saffron+white", 2, 1), kiosk(2130, 2895, 128, 172, 120, "band_green+white", 3, 1)
kiosk(3790, 2700, 144, 60, 120, "band_red+sand", 4, 1), kiosk(2800, 3790, 224, 280, 120, "band_indigo+white", 5, 1)
at("jars2", lambda: M.jars(2), 1010, 2120, 96, 0, (26, 26, 40)), at("goods1", lambda: M.goods(1, 3), 1690, 1160, 32, 70, (42, 16, 30)), at("bales1", lambda: M.bales(1), 2290, 1370, 48, 0, (50, 30, 54))
at("goods3", lambda: M.goods(3, 3), 1960, 2690, 128, 30, (42, 16, 30)), at("bales2", lambda: M.bales(2), 2330, 2840, 128, 350, (50, 30, 54))
at("bales3", lambda: M.bales(3), 3100, 1330, 16, 20, (50, 30, 54)), at("tubA", lambda: A.fit("wine_barrel_01", -12, 46, 46, 40, size=128, tag="washbarrel", at=(-23, -23, 0)), 3600, 1290, 0, 0, (20, 20, 40))
at("loom", M.loom, 1960, 3630, 192, 180, (54, 6, 92)), at("bales2", lambda: M.bales(2), 2840, 3310, 184, 80, (50, 30, 54)), at("bales3", lambda: M.bales(3), 4500, 2960, 160, 80, (50, 30, 54)), at("cart", M.cart, 4490, 3580, 208, 95, (-46, -30, 0, 50, 30, 45)), at("goods1", lambda: M.goods(1, 3), 4160, 2510, 112, 340, (42, 16, 30))
for x, y, z, s in ((3560, 4660, 288, 64), (4090, 4640, 288, 64), (4030, 4700, 288, 48), (4290, 4020, 240, 48), (2190, 3570, 192, 48)):
    w.crate(*w.P(x, y), s, s, z)

# ------------------------------------------------------------ A: the tannery
DYES = {"red": (128, 34, 28), "saff": (188, 124, 40), "blue": (36, 54, 104), "lime": (206, 200, 178), "brown": (92, 52, 30)}
for n_, c_ in DYES.items():
    w.add("!dye" + n_, liquid(c_), 1)
add("pit", "clay_plaster", 256, .8, 1.35, (1.04, .96, .84))
for x, y, c_ in ((4640, 1200, "red"), (4745, 1250, "saff"), (4670, 1310, "blue"), (4780, 1355, "red"), (4700, 1420, "lime"), (4805, 1465, "saff"), (4720, 1530, "brown"), (4810, 1580, "blue"), (4300, 1500, "saff"), (4390, 1570, "red"), (4300, 1610, "lime"), (4400, 1680, "brown"), (4310, 1720, "blue")):
    w.basin(*w.P(x, y), 38, 50, -48, -16, -24, "pit", "!dye" + c_, 8, amount=225)
at("hides1", lambda: M.hides(130, 3, 1), 4560, 1560, -48, 20, (64, 8, 78)), at("hides2", lambda: M.hides(130, 3, 2), 4330, 1270, -48, 60, (64, 8, 78)), at("slip_a", lambda: M.slippers(4, True), 4236, 1472, 16, 0)
at("bales2", lambda: M.bales(2), 4600, 1720, -48, 60, (50, 30, 54)), w.crate(*w.P(4220, 1440), 64, 64, -48), w.crate(*w.P(4420, 1330), 48, 48, -48)
at("hides2", lambda: M.hides(130, 3, 2), 4240, 1860, 144, 0, (64, 8, 78))

# ------------------------------------------------------------ B: the funduq
at("bales1", lambda: M.bales(1), 2800, 2540, 128, 20, (50, 30, 54)), at("bales2", lambda: M.bales(2), 3080, 2700, 128, 100, (50, 30, 54)), at("bales3", lambda: M.bales(3), 2830, 2760, 128, 350, (50, 30, 54))
w.crate(*w.P(3010, 2440), 64, 64, 128), w.crate(*w.P(2960, 2756), 48, 48, 128), w.crate(*w.P(2700, 2560), 64, 64, 128)
at("cat", M.cat, 3042, 2472, 192, 200)
at("bales3", lambda: M.bales(3), 2600, 2620, 272, 90, (50, 30, 54)), at("goods2", lambda: M.goods(2, 3), 2750, 2930, 272, 0, (42, 16, 30)), at("jars1", lambda: M.jars(1), 3040, 2930, 272, 0, (26, 26, 40))
for (x0, y0), (x1, y1) in (((2684, 2446), (2671, 2836)), ((2676, 2842), (2958, 2883)), ((2962, 2883), (3078, 2852))):          # railing of the gallery
    d = math.dist((x0, y0), (x1, y1))
    n = round(d / 92)
    for i in range(n):
        if (i, x0) == (1, 2684):                                                               # the gap to jump through
            continue
        x, y = x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (i + .5) / n
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))

        def rail(L=d / n):
            q = M.Mesh()
            s = M.use(q, "wood")
            M.bar(q, s, -L / 2, -2, 30, L / 2, 2, 34, "nstb"), M.bar(q, s, -L / 2, -2, 0, -L / 2 + 4, 2, 34, "nsew")
            M.use(q, "grille_brown"), q.quad("grille_brown", (-L / 2, 0, 2), (L / 2, 0, 2), (L / 2, 0, 30), (-L / 2, 0, 30), (0, 0, 1, .4), both=True)
            return q
        at(f"rail{round(d / n)}", rail, x, y, 272, yaw, (d / n / 2, 2, 34))

# ------------------------------------------------------------ the big family's house
rug = lambda k, x, y, z, a, s=110: at(f"rug{k}{s}", lambda: M.carpet(k, s, False), x, y, z, a)  # noqa: E731
w.indoor = True
bulb(1955, 1530, 180), bulb(1900, 1880, 236), bulb(1890, 2130, 236), bulb(1955, 1690, 236, 90, hang=False), bulb(2170, 2300, 228, 110), bulb(2185, 2560, 246, 110), bulb(2360, 1870, 230, 90, hang=False)
rug(0, 1950, 1525, 48, 0), rug(1, 1880, 2130, 112, 0, 150)
wall("bank120rs", lambda: M.banquette(130, 34, "red", "saffron"), 1890, 2130, 180, 112, 130, 40, (65, 34, 20)), wall("bank110rs", lambda: M.banquette(130, 34, "red", "saffron"), 1880, 2130, 90, 112, 130, 40, (65, 34, 20)), wall("bank120rs", lambda: M.banquette(130, 34, "red", "saffron"), 1880, 2130, 270, 112, 130, 40, (65, 34, 20))
at("tray", M.tray, 1880, 2130, 112, 0, (18, 18, 17)), wall("carpet2", lambda: M.carpet(2, 104), 1950, 2130, 180, 226, 80, 0)
cup = lambda L=80: A.join(*[A.fit("painted_wooden_cabinet_02", 300, 40, 26, 92, size=128, at=(-L / 2 + 40 * i, 0, 0)) for i in range(L // 40)])  # noqa: E731
low = lambda L=120: A.join(*[A.fit("painted_wooden_cabinet", 0, 60, 26, 36, size=128, at=(-L / 2 + 60 * i, 0, 0)) for i in range(L // 60)])  # noqa: E731
wall("cup80", cup, 1880, 1880, 180, 112, 80, 92, (40, 28, 92)), wall("low120", low, 1880, 1880, 90, 112, 120, 40, (60, 28, 36)), at("jars1", lambda: M.jars(1), 1810, 1830, 112, 0, (26, 26, 40)), at("tray", M.tray, 1900, 1870, 112, 40, (18, 18, 17))
pots = lambda: A.join(M.shifted(A.fit("brass_pot_01", 260, 15, 15, 13, size=64), -40, 6), M.shifted(A.fit("sk_tajine_b", 298, 17, 17, 15, size=64), 0, 5), M.shifted(A.fit("brass_pot_02", 220, 18, 14, 6, size=64), 30, 6))  # noqa: E731
wall("pots", pots, 1880, 1880, 90, 148, 10, 5)
wall("cup80", cup, 1950, 1530, 180, 48, 80, 92, (40, 28, 92)), wall("bank120rs", lambda: M.banquette(130, 34, "red", "saffron"), 1950, 1530, 0, 48, 130, 40, (65, 34, 20))
w.indoor = False
w.add("rim", M.zellige("turq", "green", "ochre", 128), .25), w.add("!dyewater", liquid((58, 112, 112)), 1)
at("spout", M.spout, 2200, 1960, 112), at("slip_b", lambda: M.slippers(3), 2110, 2040, 112, 200)
w.basin(*w.P(2200, 1960), 34, 44, 112, 134, 128, "rim", "!dyewater", 8, amount=190)                 # fountain in the patio
at("potA", lambda: A.fit("planter_pot_clay", 100, 30, 30, 26, at=(-15, -15, 0), size=128), 2300, 1850, 112, 0, (13, 13, 24)), at("potA", lambda: A.fit("planter_pot_clay", 100, 30, 30, 26, at=(-15, -15, 0), size=128), 2300, 2080, 112, 0, (13, 13, 24))

# ------------------------------------------------------------ dyer's and tea seller's houses
w.indoor = True
bulb(3100, 1780, 188), bulb(3440, 1730, 188), bulb(3500, 1470, 150, 90, hang=False), bulb(3750, 3300, 300), bulb(3500, 3390, 276, 100, hang=False), bulb(2890, 1780, 164, 80, hang=False)
wall("skein130", lambda: M.skeins(130, 3), 3100, 1780, 90, 170, 130, 5, off=6), at("bales1", lambda: M.bales(1), 3020, 1700, 64, 0, (50, 30, 54)), at("bales2", lambda: M.bales(2), 3170, 1860, 64, 5, (50, 30, 54)), at("loom", M.loom, 3110, 1880, 64, 180, (54, 6, 92)) if False else None
rug(2, 3110, 1780, 64, 90)
for x, y, c_ in ((3360, 1640, "red"), (3360, 1840, "blue"), (3530, 1720, "saff")):
    w.basin(*w.P(x, y), 26, 34, 64, 98, 92, "pit", "!dye" + c_, 8, amount=225)
at("goods1", lambda: M.goods(1, 3), 3440, 1860, 64, 180, (42, 14, 30))
rug(3, 3750, 3290, 176, 90, 150), at("tray", M.tray, 3750, 3290, 176, 0, (18, 18, 17))
wall("bank120rs", lambda: M.banquette(130, 34, "red", "saffron"), 3750, 3300, 270 + 40, 176, 130, 40, (65, 34, 20)), wall("cup80", cup, 3720, 3300, 90, 176, 80, 92, (40, 28, 92)), wall("carpet0", lambda: M.carpet(0, 104), 3750, 3240, 180, 290, 80, 0)
w.indoor = False

# ------------------------------------------------------------ roofs
for k, (x, y, z, a) in enumerate(((1500, 1760, 372, 80), (1960, 1740, 390, 0), (2430, 2200, 392, 90))):
    at(f"line{k}", lambda k=k: M.washing(170, k + 20, posts=(84, 86, 88)[k]), x, y, z, a)
at("jars1", lambda: M.jars(1), 1350, 1680, 288, 0, (26, 26, 40)), at("bales2", lambda: M.bales(2), 1580, 1840, 288, 30, (50, 30, 54)), w.crate(*w.P(1300, 1760), 48, 48, 288), w.crate(*w.P(1810, 2160), 64, 64, 304), at("jars2", lambda: M.jars(2), 2330, 2190, 304, 0, (26, 26, 40)), at("bales3", lambda: M.bales(3), 1850, 1700, 304, 0, (50, 30, 54))
at("bales1", lambda: M.bales(1), 2280, 3180, 368, 40, (50, 30, 54)), w.crate(*w.P(2160, 3460), 64, 64, 368), w.crate(*w.P(2420, 3330), 64, 64, 368), at("line0", lambda: M.washing(170, 20, posts=84), 2330, 3440, 450, 60), at("hides1", lambda: M.hides(130, 3, 1), 3960, 1700, 240, 90, (64, 8, 78)), w.crate(*w.P(3920, 1900), 48, 48, 240)
w.crate(*w.P(4060, 3380), 48, 48, 352), at("jars1", lambda: M.jars(1), 4150, 3170, 352, 0, (26, 26, 40))

# the pigeon loft: whoever stands up on this roof is told on, whoever crouches is not
X, Y = w.P(2650, 2060)
w.model("doves", lambda: M.pigeons(2, 8), X, Y, 337, 0, (0, 0, 60), targetname="doves_sit", spawnflags=1)
w.model("doveair", lambda: M.takeoff(2, 8), X, Y, 296, 0, (0, 0, 0), targetname="doves_never")          # never shown: it loads the model for the door below
m.ent("func_door", model=f"models/{w.name}/doveair.mdl", origin=(X, Y, 296), targetname="doves_fly", angles="-50 0 0", speed=330, lip=-760, wait=7, spawnflags=8, framerate=1, movesnd=0, stopsnd=0)          # flies the birds up out of the roof; the way back is hidden
loft = lambda: A.join(A.fit("wooden_crate_01", 0, 60, 40, 40, at=(-30, 0, 0), size=128), A.fit("wooden_crate_02", 0, 52, 36, 34, at=(-26, 2, 40), size=128))  # noqa: E731
at("loft", loft, 2590, 1910, 336, 0, (-30, 0, 0, 30, 40, 74))
b = []
m.hull([(*w.P(x, y), z) for x, y in ((2550, 1900), (2730, 1880), (2770, 2100), (2780, 2240), (2550, 2260)) for z in (336 + 48, 336 + 70)], "AAATRIGGER", b)
m.ent("trigger_multiple", b, target="doves", wait=16)
for n_, t_, on in (("birds_up", "doves_fly", True), ("birds_gone", "doves_fly", False), ("roof_empty", "doves_sit", False), ("roof_full", "doves_sit", True)):
    w.shown(n_, t_, on)
w.plan("doves", birds_up=0, doves_fly=0, wings=0, roof_empty=.12, birds_gone=2.6, roof_full=14)          # hidden once above the houses, so nobody sees them come back down
w.sound("wings", "wings", (X, Y, 420), MEDIUM | 32, 7)

# ------------------------------------------------------------ the awning bridge from the pigeon roof to the dyers' side
add("awncloth", "rough_linen", 128, .8, 1.1)
w.add("awncloth", M.pic("band_red+sand"), 1)
b = []
m.hull([(*w.P(x, y), z) for x, y in ((2742, 1925), (2950, 1925), (2950, 2045), (2742, 2045)) for z in (330, 334)], "awncloth", b)
w.smash(b, None, 1, 45)

# ------------------------------------------------------------ the rope: hold on and slide down to the gallery of the inn, with a squeak
at("pulley", M.pulley, 2570, 2235, 336, 0, (6, 6, 96))
(x0, y0), (x1, y1) = w.P(2620, 2262), w.P(2620, 2470)
w.model("ropeline", lambda: M.line(210, 58), x0 - 50, y0 + 7, 410)
m.zone("trigger_push", (x0 - 50, y0 + 6, 338, x0 + 60, y1 - 60, 420), angles="0 90 0", speed=240, spawnflags=0)

# ------------------------------------------------------------ the well
X, Y = w.P(3640, 2880)
edge = lambda a, b, d: tuple(np.array(a, float) + np.array((b[1] - a[1], a[0] - b[0])) / math.dist(a, b) * d)  # noqa: E731
for a, b in zip(WELL, WELL[1:] + WELL[:1]):
    if a[0] == b[0] == 3720:                                                                    # open side, over the ladder
        continue
    for d0, d1, z0, z1, t_ in ((4, 18, 144, 172, "brick"), (1, 21, 172, 177, "slab")):
        e = (np.array(b, float) - a) / math.dist(a, b) * 8
        p, q = np.array(a) - (e if a[0] != 3720 else 0), np.array(b) + (e if b[0] != 3720 else 0)
        m.hull([(*map(round, np.array(w.P(*edge(p, q, d)) if k == 0 else w.P(*(np.array(edge(p, q, d)) + q - p)))), z) for d in (d0, d1) for k in (0, 1) for z in (z0, z1)], t_, m.detail)
b = []
m.hull([(*w.P(*p), z) for p in WELL for z in (-140, -116)], {"top": "!dyewater", "*": "NULL"}, b)
w.water(b, amount=150)
w.model("wellhead", M.wellhead, X, Y, 144)
for y in (-70, 70):
    w.ghosthull([(X + i, Y + y + j, k) for i in (-5, 5) for j in (-5, 5) for k in (144, 272)])
w.light(X, Y, 20, 150, (255, 214, 150)), w.light(X, Y, -70, 170, (255, 206, 140))
for x, y, z in ((1180, 480, -60), (1660, 860, -60), (2160, 1360, -50), (3080, 1280, -60), (3140, 1620, -60), (3600, 900, -90), (4020, 1000, -90), (1430, 640, -40), (1900, 1080, -40), (2420, 1640, -30), (2760, 1960, -40), (3060, 2300, -24), (3380, 2600, -8), (3300, 960, -64), (3900, 860, -64), (900, 390, -40)):
    bulb(x, y, z + 30, 210, (190, 214, 170), hang=False)
at("jars1", lambda: M.jars(1), 2330, 1720, -160, 0, (26, 26, 40)), w.crate(*w.P(2480, 1560), 48, 48, -160)
bulb(2600, 2660, 252, 110, hang=False), bulb(2870, 2900, 252, 110, hang=False)

m.hull([(*w.P(x, y), z) for x, y in ((2392, 1622), (2448, 1622), (2448, 1678), (2392, 1678)) for z in (-160, -16)], "drain", m.detail)
import sitemarks as K  # noqa: E402
from streets import site  # noqa: E402
site(D_, "A", K.dyed_cloth, 0, 62, 96, 110)
site(D_, "B", K.zellij, at=(*w.meta["sites"]["B"]["spot"][:2], 0), z=w.meta["sites"]["B"]["spot"][2] + .8)        # what marks the two sites
w.marks = {}

# ------------------------------------------------------------ sound: a few birds, a little water. No wind, no drone, no one-off noises
w.sounds = {"birds": (M.bed(("4-223127-A-14", "4-187769-A-14", "4-182795-A-14", "3-181132-A-14"), 44, 3, 1200), True), "drip": (M.bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True), "wings": (M.flap(), False)}
for i, (wav, x, y, z, r_, v) in enumerate((("birds", 2150, 1900, 440, LARGE, 3), ("birds", 3640, 2900, 440, LARGE, 3), ("birds", 1090, 1620, 390, LARGE, 3), ("birds", 4430, 3300, 440, LARGE, 3), ("drip", 2340, 1600, -80, MEDIUM, 4), ("drip", 1500, 700, -90, MEDIUM, 4), ("drip", 3300, 960, -110, MEDIUM, 4), ("drip", 3300, 2590, -60, MEDIUM, 4))):
    w.sound(f"bed{i}", wav, (*w.P(x, y), z), r_, v)

_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=1.22, wash=.24)
