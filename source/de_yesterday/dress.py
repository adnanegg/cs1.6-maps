"""What stands, hangs and sounds in the two towns. Positions: x in cells of 128 units, y measured from the middle of the canal of the town e (0 = 1920, 1 = today)."""
import random
import shapely as _sh
import medina as M
import pirate as R_
import silk as Z
import sitemarks as K
import soviet as V
import venice as N
import waysigns
from hanoi import rails, recolour
from gadgets import LARGE, MEDIUM
from medina import bed

rnd = random.Random(1920)
V.AUTUMN["green"] = (.62, .86, .42)
D_ = Dress(w, dict(table=70, sofa=82, couch=82, bench=40, sign=60, stove=90, stall0=106, stall1=106, stall2=106, loom=60, loomold=60, spool1=90, spool2=90, spool1old=70, spool2old=70, jet=30, counter=40, boxes=40))
w.lod_near, w.lod_inner, w.lod_rooms, w.sector_size = 300, 240, 640, 440
w.chop(300)
D_.frail = {"chair": (1, 15), "boxes": (1, 20), "sacks": (3, 20), "barrel": (1, 40), "pot": (4, 15)}
w.loose = []
w.add("crate", M.pic("crate"), 1)
c_ = lambda v: v * 128  # noqa: E731
t_ = ("", "N")


def at(e, name, mesh, x, y, z=None, yaw=0, box=None, more=()):
    return D_.at(name, mesh, c_(x), c_(y + OY[e]), z, yaw, box, more)


def crate(e, x, y, s=64, z=None):
    X, Y = w.P(c_(x), c_(y + OY[e]))
    w.crate(X, Y, s, s, w.ground(X, Y)[0] if z is None else z)


def B(e, x0, y0, z0, x1, y1, z1, tex, to=None):
    m.box(*w.P(c_(x0), c_(y0 + OY[e])), z0, *w.P(c_(x1), c_(y1 + OY[e])), z1, tex, m.detail if to is None else to)


def gon(e, x, y, r, z0, z1, tex, r2=None, n=8):
    X, Y = w.P(c_(x), c_(y + OY[e]))
    m.hull([(round(X + q * math.cos((i + .5) * math.tau / n)), round(Y + q * math.sin((i + .5) * math.tau / n)), z) for i in range(n) for q, z in ((r, z0), (r if r2 is None else r2, z1))], tex, m.detail)


# ------------------------------------------------------------ the time doors: each veil shows the other time (pictures: veils.py)
def veil(n, e, side):
    p = w.out.parent / "veils" / f"{n}_{1 - e}{side}.png"
    name = "v" + n[:4] + str(e) + side
    w.add(name, Image.open(p).convert("RGB") if p.exists() else F_.dyed("plastered_wall_03", ((196, 160, 100), (120, 140, 120))[1 - e], 128, 128, contrast=.4), 1)
    return name


for n, (x, y) in DOORS.items():
    eras.timedoor(w, n, c_(x), (c_(y + OY[0]), c_(y + OY[1])), tex=[(veil(n, e, "n"), veil(n, e, "s")) for e in (0, 1)])
    for e in (0, 1):                                                          # a light on both sides: warm where it leads to 1920, pale green where it leads to today
        for s_ in (-1, 1):
            X, Y = w.P(c_(x), c_(y + OY[e]) + s_ * 40)
            w.light(round(X), round(Y), 84, 150, ((190, 232, 206), (255, 190, 110))[e])
eras.linkedwall(w, "mill", [(c_(22.3), c_(3.3 + OY[e])) for e in (0, 1)], 140, 14, 0, 124)
eras.linkedwall(w, "market", [(c_(26.4), c_(-4.8 + OY[e])) for e in (0, 1)], 136, 14, 0, 124)

# ------------------------------------------------------------ the canal: water in 1920, nothing but mud today
w.add("!canal", R_.sea((52, 78, 66)), 1.5)
X0, Y0 = w.P(c_(8), c_(OY[0] - 2.2))
X1, Y1 = w.P(c_(32.9), c_(OY[0] + 2.2))
for i in range(4):
    b = []
    m.box(X0 + (X1 - X0) * i // 4, Y0, G, X0 + (X1 - X0) * (i + 1) // 4, Y1, WET, {"top": "!canal", "*": "NULL"}, b)
    w.water(b, amount=216, wave=0)
for x, s_ in ((9.4, 1), (18.2, 1), (23, 1), (31.4, 1), (9.4, -1), (14.9, -1), (26.4, -1), (31, -1)):
    w.rungs(c_(x), c_(mid(x) + OY[0]), 90 * s_, G + 4, 0, 40)
for x, s_ in ((22.4, 1), (20.4, -1), (31, -1)):
    w.rungs(c_(x), c_(mid(x) + OY[1]), 90 * s_, G + 4, 0, 40)
w.add("stoneband", F_.dyed("medieval_wall_01", (156, 148, 130), 256, 256, keep=.2, contrast=.8), 1)
with w.drawn("bridge"):
    N.bridge(w, *w.P(c_(16), c_(OY[0] + mid(16.6) - 1.26)), *w.P(c_(17.3), c_(OY[0] + mid(16.6) + 1.26)), wall="quay", stone="stoneband", rise=48)
    for s_ in (-1, 1):                                                        # what is left of it today
        y = mid(16.6) + s_ * 1.25
        for x in (15.62, 17.62):
            B(1, x, min(y, y + s_ * .5), 0, x + .1, max(y, y + s_ * .5), 34, "quayN")
    B(1, 30, mid(30.3) - 1.3, -8, 30.7, mid(30.3) + 1.3, 0, "framesN")                                       # today: planks over the canal
    for x in (30, 30.66):
        for k in range(5):
            y = mid(30.3) - 1.25 + k * .62
            B(1, x, y, 0, x + .04, y + .04, 38, "framesN")
        B(1, x, mid(30.3) - 1.25, 34, x + .04, mid(30.3) + 1.27, 39, "framesN")
w.meta["boards"] = [((*w.P(c_(16.65), c_(OY[0] + mid(16.6) + s_ * 2)), 0), (*w.P(c_(16.65), c_(OY[0] + mid(16.6) - s_ * 2)), 0)) for s_ in (-1, 1)] + [((*w.P(c_(30.35), c_(OY[1] + mid(30.3) - 2)), 0), (*w.P(c_(30.35), c_(OY[1] + mid(30.3) + 2)), 0))]
row = lambda: A.thing("sk_rowboat2", 560, 170, size=256, body=("clump", 42))  # noqa: E731
at(0, "rowboat", row, 20.6, mid(20.6) + .7, WET - 10, 84, (30, 82, 30)), at(0, "rowboat", row, 29.6, mid(29.6) - .8, WET - 10, 96, (30, 82, 30)), at(1, "rowboat", row, 13.6, mid(13.6) + .5, G - 6, 70, (30, 82, 38))

# ------------------------------------------------------------ the station: the same engine, new and a hundred years later
loco = lambda: A.thing("sk_steamloco", 2600, 370, size=512, light=1.15, body=("clump", 90))  # noqa: E731
rustloco = lambda: recolour(loco(), lambda a: a.mean(2, keepdims=True) * (1.25, .95, .74) + (20, 13, 8))  # noqa: E731
for e, (n, f) in enumerate((("loco", loco), ("locoold", rustloco))):
    D_.lighter[n] = 900
    at(e, "rails", lambda: rails(560), 3.5, 2.5, 0, 90), at(e, n, f, 3.25, 2.5, 6, 0, (180, 36, 90))
# the platform roof
for e in (0, 1):
    for x in (2.2, 4.2, 6.2):
        at(e, "post" + ("old" if e else ""), lambda: Z.column(150, bool(e)), x, -4.1, 0, 0, (6, 6, 150))  # noqa: B023
    B(e, 1.7, -5.3, 150, 6.8 if not e else 5.2, -3.8, 158, {"*": "frames" + t_[e], "top": "slate" + t_[e]})
    for x in (3.2, 5.4):
        at(e, "bench", V.bench, x, -4.7, 0, 0, (52, 14, 30))
# the fountain on the east square
for e in (0, 1):
    gon(e, 35.6, 1.1, 74, 0, 26, {"*": "quay" + t_[e], "top": "flags" + t_[e]}), at(e, "jet" + ("old" if e else ""), Z.fountain_jet if not e else lambda: recolour(Z.fountain_jet(), lambda a: a * (1.15, .92, .74)), 35.6, 1.1, 26, 0, (14, 14, 70))
modelt = lambda: A.thing("sk_modelt2", 1200, 180, size=256, body=("clump", 60))  # noqa: E731
at(0, "modelt", modelt, 37.5, 1.5, 0, 80, (88, 40, 60)), at(0, "modelt", modelt, 26.4, 6.85, 0, 184, (88, 40, 60))
D_.lighter["modelt"] = 420
wreck = lambda: A.thing("sk_rusttruck", 900, 230, size=256)  # noqa: E731
at(1, "wreck", wreck, 37.5, 1.5, 0, 176, (46, 104, 58)), D_.lighter.__setitem__("wreck", 420)
at(1, "covered", lambda: A.thing("covered_car", 500, 190, size=256), 28.8, 8, 0, 96, (40, 90, 56))
cart = lambda: A.thing("sk_handcart", 420, 130, size=128)  # noqa: E731
for e, x, y, a in ((0, 8.8, 7.2, 20), (0, 21.2, -8, 90), (0, 13, -8.4, 100), (1, 22.6, 7.6, 60), (1, 31.4, -8, 30)):
    at(e, "cart", cart, x, y, None, a, (32, 56, 40))

gz = lambda x, y: 0 if 22 < x < 31.6 and abs(y) > 8.9 else None                   # in the two halls: the floor, not the edge of the hole in the roof  # noqa: E731
# ------------------------------------------------------------ trees: young in 1920, old today, and what has seeded itself since
for i, (x, y) in enumerate(((6.6, -2.4), (37.7, -3.7), (34.2, -3.4), (2.4, -.6))):
    at(0, "youngtree", lambda: V.birchtree(1, 190, "green"), x, y, 0, i * 70, (5, 5, 90)), at(1, f"oldtree{i % 2}", lambda: V.birchtree(2 + i % 2, 420, "green"), x, y, 0, i * 70, (12, 12, 120))  # noqa: B023
for i, (x, y) in enumerate(((20.4, 11.8), (27.6, 11.2), (26.6, -11.4), (19.2, -11.9), (12.4, mid(12.4) + .4), (21.4, mid(21.4) - .3))):
    at(1, f"oldtree{i % 2}", lambda: V.birchtree(2 + i % 2, 420, "green"), x, y, gz(x, y), i * 50, (12, 12, 120))  # noqa: B023
SH = [(5.4, -5), (8, 1.4), (12.6, 7.2), (15.2, 6.7), (21.6, 8.7), (24.4, 6.9), (33.2, 7.7), (36.6, 2.6), (34.6, -4), (30, -8.8), (25.9, -8.5), (19.7, -8.95), (13.4, -7.7), (8.4, -7.4), (10.8, 1.9), (19, 2.9), (13.6, -2.8), (21.5, -2.35), (27.6, 2), (31.4, -2.8), (19.2, 9.7), (18.9, -9.9), (26, 10.4), (28.6, 12), (25.4, -12.2),
      (11, mid(11)), (14.8, mid(14.8) + .6), (19.4, mid(19.4) + .5), (22.6, mid(22.6) - .5), (26.8, mid(26.8) - .4), (31.2, mid(31.2) + .5), (3, -1.6), (4.8, .4)]
for i, (x, y) in enumerate(SH):
    at(1, f"shrub{i % 3}", lambda: V.shrub(1 + i % 3, "green", 34), x, y, gz(x, y), i * 77)  # noqa: B023
for i, (x, y) in enumerate(((16.9, mid(16.6) + 1.7), (16.2, mid(16.6) - 1.8), (26.8, 3.4), (25.6, 6.2), (28.1, -3.5), (28.8, -6.7), (26.4, 10.5), (28.2, 11.6), (26.2, -10.8), (28.2, -12.3), (30.3, 7), (12.2, 8.4), (33.6, -7))):
    at(1, f"stones{i % 3}", lambda: Z.stones(1 + i % 3), x, y, gz(x, y), i * 61)  # noqa: B023

# ------------------------------------------------------------ cover: crates, barrels, the usual
CR = {0: [(6.6, 1.2, 64), (6.9, .7, 64), (2.2, -3.2, 64), (9, 8.3, 64), (12.8, 6.9, 64), (13.3, 6.9, 48), (17.3, 8.5, 48), (20.6, 7.5, 64), (24.3, 8, 64), (24.8, 8, 48), (31.6, 7.1, 64), (33.8, 5.8, 64), (34.8, -5.2, 64), (33.8, -1.2, 64), (33.8, -.7, 48), (30.4, -7.7, 64), (24, -7.7, 64), (18.2, -7.8, 64), (15, -8.2, 48),
          (9.4, -7.7, 64), (7, -7.2, 64), (13.2, 1.6, 64), (19.2, 2.8, 64), (22.7, 2, 48), (27.4, 2.35, 64), (31.9, 2, 64), (14, -2.9, 64), (20.6, -1.7, 64), (21.1, -1.7, 48), (28.6, -2.75, 64), (31.6, -1.6, 64),
          (19, 12, 64), (19.5, 12, 64), (21, 9.4, 64), (18.9, -12.4, 64), (20.8, -10, 64), 
          (22.8, 12.4, 64), (23.3, 12.4, 64), (30.8, 12.3, 64), (30.8, 11.8, 48), (27.6, 9.5, 64), (25.3, 11.1, 64), (22.6, -12.9, 64), (30.2, -10, 64), (24.6, -10.2, 64), (28, -12.6, 64)],
      1: [(6.8, 1.3, 64), (2.3, -2.8, 64), (9.4, 8.2, 64), (13.6, 6.9, 64), (17.2, 7.4, 64), (20.2, 8.8, 64), (20.7, 8.8, 48), (24.2, 7.7, 64), (31.8, 8, 64), (33.6, 6, 64), (34.6, -5.6, 64), (33.6, -1.4, 64), (33.6, 1.4, 64), (30.2, -7.6, 64), (24.4, -8.4, 64), (24.9, -8.4, 48), (18.4, -8.8, 64), (14.6, -7.2, 64),
          (9.8, -8.9, 64), (7.2, -8, 64), (12.4, 1.65, 64), (20.6, 2.9, 64), (23, 1.5, 48), (28.6, 2.3, 64), (31.8, 1, 64), (12.8, -2.8, 64), (18.4, -2.3, 64), (22.2, -1.7, 64), (27, -2.3, 64), (31.8, -2.8, 64), (20, mid(20) + .7, 64), 
          (19.2, 12.1, 64), (21.1, 11, 48), (19, -10.4, 64), (20.7, -12.2, 64), (23, 9.7, 64), (30.8, 12.2, 64), (23.3, 12, 64),
          (22.6, -9.9, 64), (22.6, -10.4, 48), (24.6, -11.8, 64), (25.1, -11.8, 64), (29.6, -11, 64), (30.3, -10, 64), (27.8, -9.9, 64), (28.8, -13, 48)]}
for e in (0, 1):
    for x, y, s_ in CR[e]:
        crate(e, x, y, s_)
for e, x, y in ((0, 19, 12), (0, 22.8, 12.4), (0, 6.6, 1.2), (1, 24.6, -11.8), (1, 6.8, 1.3), (1, 30.8, 12.2)):
    crate(e, x, y, 48, 64)
crate(0, 24, -.9, 48, 0), crate(0, 24.8, .6, 48, 0), crate(1, 24.6, -.9, 48, 0)
barrel = lambda: A.fit("wine_barrel_01", -10, 34, 34, 48, at=(-17, -17, 0), size=128)  # noqa: E731
for e, x, y in ((0, 10.2, 2.35), (0, 23, 8.2), (0, 21.2, 10.1), (0, 32.4, -7.5), (0, 17.8, -2.45), (0, 34.2, 1.9), (0, 6, -7), (1, 11, 7.1), (1, 32.6, 7.6), (1, 21, -11.3), (1, 10.2, -2.9), (1, 23.2, -7.8), (1, 32.6, 2)):
    at(e, "barrel", barrel, x, y, None, 0, (15, 15, 48))
# ------------------------------------------------------------ A: the silk mill at work, B: the market hall when nobody comes any more; and the other two of them
for e in (0, 1):
    old = ("", "old")[e]
    for x in (24.4, 27, 29.6):
        for y in (10.3, 12):
            at(e, "col" + old, lambda: Z.column(262, bool(e)), x, y, 0, 0, (10, 10, 262))  # noqa: B023
    for k, y in enumerate((10.83, 12.51)):
        if not e:
            at(e, f"shaft{k}", lambda: Z.shaft(900, run=((0, 2), (1, 3))[k]), 26.9, y, 214)  # noqa: B023
    for x, y, a in (((23.78, 10.77, 0), (27.29, 10.77, 0), (25.53, 12.45, 0), (29.05, 12.45, 0)) if not e else ((23.6, 10.75, 4), (29.7, 12.45, 0), (29.4, 10.6, 30))):
        at(e, "loom" + old, lambda: Z.powerloom(bool(e)), x, y, 0, a, (62, 28, 60))  # noqa: B023
    for x in (23.4, 26.5, 29.6):
        for y in (-12.4,):
            at(e, "mcol" + old, lambda: Z.column(236, bool(e)), x + .9, y, 0, 0, (10, 10, 236))  # noqa: B023
    for k, (x, y, a) in enumerate(((23.6, -12.2, 0), (26, -10.4, 90), (29.4, -12, 180)) if not e else ((23.4, -12.8, 0), (29.8, -10.2, 20))):
        at(e, f"stall{k % 2}{old}", lambda: M.stall(120, 54, ("band_red+sand", "band_green+sand")[k % 2], k + 3) if not e else recolour(M.stall(120, 54, ("band_red+sand", "band_green+sand")[k % 2], k + 3), lambda q: q * .3 + q.mean(2, keepdims=True) * .42 + (8, 10, 4)), x, y, 0, a, more=((-60, 4, 0, 60, 54, 40),))  # noqa: B023
for e in (0, 1):                                                              # two piers in each quay arch: one walks round them, nobody looks from square to square
    for s_ in (-1, 1):
        for x, k in ((23.45, s_ < 0), (25.75, s_ > 0)):                          # k: the pier stands at the houses, else at the water; the canal's bend does the rest
            y0, y1 = sorted((s_ * (2.15 + (-.2 if k else .2)), s_ * (2.15 + (1 if k else -1.55))))
            B(e, x - .1, mid(x) + y0, 0, x + .1, mid(x) + y1, 124, "base" + t_[e], m.world)
    for x, y0, y1 in ((16.7, -9.12, -8.2), (18, -8.42, -7.48)):                    # and two in the dyer's gate
        B(e, x - .1, y0, 0, x + .1, y1, 136, "base" + t_[e], m.world)
for e in (0, 1):                                                              # under the mill bridge: two old gates, one behind the other, each half open
    for x, k in ((24.1, 0), (25.1, 1)):
        B(e, x, mid(x) + (-1.24 if k else -.12), G, x + .12, mid(x) + (.12 if k else 1.24), -14, "frames" + t_[e], m.world)
with w.drawn("gallery"):
    for x0, x1, y0, y1 in ((24.9, 31.5, 8.95, 9.75),):
        B(0, x0, y0, UP - 8, x1, y1, UP, {"*": "frames", "top": "boards"})
    for x in np.arange(24.95, 31.6, 1.08):
        B(0, x, 9.7, 0 if round((x - 24.95) / 1.08) in (2, 5) else UP - 8, x + .06, 9.76, UP + 38, "frames")
    B(0, 24.95, 9.71, UP + 32, 31.5, 9.75, UP + 38, "frames")

# ------------------------------------------------------------ every way in: dressed stone to the street, oak in the half-timbered houses and between the rooms, walnut round the doorways through time (finish.py)
import finish  # noqa: E402
_st, _bm = F_.dyed("rustic_stone_wall", (178, 164, 138), 128, 128, keep=.25, contrast=.7), F_.dyed("rough_wood", (112, 78, 52), 64, 128, keep=.15, contrast=.8)
_tl = F_.dyed("clay_roof_tiles", (124, 96, 84), 256, 256, keep=.3, contrast=.9)
ERA = [finish.Style(_st, _bm, _tl, slope=.6, out=24), finish.Style(aged(_st, .18), aged(_bm, .05), aged(_tl, .42, dim=.86), slope=.6, out=24)]
FI = finish.Finish(w, D_, ERA[0], join=True)


def frame(tex, L, h, level, out_, back):
    q, below, p, *_ = FI.here
    e = int(p[1] > 0)
    st, s = ERA[e], f"{e}_{L}x{h}{level:d}{'' if out_ else 'in'}"
    if "timedoor" in q or "timedoor" in below:
        return (f"timeframe{s}", lambda: Z.timeframe(st, L, h, (2020, 1920)[e])) if "timedoor" in below else False
    if h > 150 or FI.here[4] < -40:                                                # the arch over the canal is one of masonry already
        return False
    if out_ and not tex.startswith("frame"):
        gate = L > 90 or tex.startswith("b") and not tex.startswith("blush")
        return f"portal{int(gate)}{s}", lambda: finish.stoneframe(st, L, h, bool(level), deep=4, wide=15 if gate else 11, out=6 if gate else 5)
    return f"oak{s}", lambda: finish.timberframe(st, L, h, bool(level), 4, out_)


FI.mouths(stone=(), make=frame, raised=True)

# ------------------------------------------------------------ the rooms
w.indoor = True
table = lambda: A.fit("wooden_table_02", 200, 84, 50, 38, at=(-42, -25, 0), size=128)  # noqa: E731
chair = V.chair
bed_ = lambda: A.fit("vintage_day_bed", 500, 150, 62, 60, at=(-75, 0, 0), size=128)  # noqa: E731
case = lambda: V.wallunit(("glass", "glass", "glass"))  # noqa: E731
rug = lambda: A.fit("sk_rug", 60, 170, 110, None, at=(-85, -55, 0), size=128)  # noqa: E731
stove = lambda: A.fit("sk_smallfurnace", 260, 34, 34, 104, at=(-17, 0, 0), size=128)  # noqa: E731
counter = lambda: A.fit("painted_wooden_cabinet", 0, 96, 34, 42, size=128, at=(-48, -17, 0))  # noqa: E731
shelf = lambda: A.fit("wooden_bookshelf_worn", 300, 110, 28, 92, at=(-55, 0, 0), size=128)  # noqa: E731
KIND = {"case": (case, 138, 92, (69, 22, 92)), "bed": (bed_, 150, 60, (75, 62, 26)), "sofa": (V.couch, 150, 60, (75, 48, 24)), "stove": (stove, 34, 104, (17, 34, 60)), "shelf": (shelf, 110, 92, (55, 28, 92)),
        "spool1": (lambda: Z.spools(False, 1), 112, 92, (56, 26, 92)), "spool2": (lambda: Z.spools(False, 2), 112, 92, (56, 26, 92)), "spool1old": (lambda: Z.spools(True, 1), 112, 92, (56, 26, 92)), "clock": (V.clock, 60, 60, None)}


def put(e, kind, x, y, deg, z=0, up=0):
    """Furniture against the wall that lies towards deg."""
    f, wide, tall, bx = KIND[kind]
    for turn_ in (0, 90, -90, 180):
        try:
            return D_.wall(kind, f, c_(x), c_(y + OY[e]), D_.clear(c_(x), c_(y + OY[e]), deg + turn_, z + up, wide / 2, tall, 500), z + up, wide, tall, bx)
        except SystemExit:
            continue
    print("WARNING, no wall for", kind, "at", (e, x, y, z))


for e in (0, 1):
    q = lambda k, x, y, d_, z=0: put(e, k, x, y, d_, z)  # noqa: E731, B023
    # bakery
    at(e, "counter", counter, 11.85, 3.3, 0, 0, (48, 17, 42)), q("shelf", 11.8, 3.6, 0), q("stove", 10, 5.5, 180), at(e, "table", table, 11, 5.95, 0, 0, (42, 25, 38)), q("shelf", 12, 5.8, 0)
    # watchmaker
    at(e, "counter", counter, 21.12, 3.95, 0, 90, (48, 17, 42)), q("case", 19.4, 6.4, 180), q("shelf", 21, 6.2, 0)
    # porter
    q("sofa", 28.8, 3.2, 180), at(e, "table", table, 28.7, 5.5, 0, 90, (42, 25, 38)), q("shelf", 30.6, 5.6, 0), q("bed", 30, 5.4, 270, UP), at(e, "table", table, 30.9, 6.02, UP, 0, (42, 25, 38))
    # post office
    at(e, "counter", counter, 10.5, -4.4, 0, 90, (48, 17, 42)), q("shelf", 10.2, -4.4, 180), q("case", 12.4, -6.3, 0), at(e, "table", table, 10.4, -6.2, 0, 90, (42, 25, 38))
    # tailor
    q("spool1" + ("old" if e else ""), 24.3, -4, 0), at(e, "table", table, 22.4, -4, 0, 90, (42, 25, 38)), q("shelf", 22.4, -5.9, 180), at(e, "bales", lambda: M.bales(1), 24.4, -5.9, 0, 0, (30, 40, 40))
    # boarding house
    q("sofa", 16.4, -4.6, 0), q("case", 16.2, -5.4, 0), q("bed", 16.6, -4.2, 0, UP), q("bed", 15.4, -5.6, 270, UP), at(e, "table", table, 16.7, -5.6, UP, 90, (42, 25, 38)), q("stove", 15.4, -6, 180, UP)
    if not e:
        at(e, "rugfloor", rug, 10.9, 5.62, 0), at(e, "rugfloor", rug, 16, -5, UP), at(e, "sacks", lambda: M.bales(0), 9.6, 3.3, 0, 90, (30, 20, 30)), at(e, "chair", chair, 16.2, -5.7, UP, 170, (11, 11, 24)), at(e, "chair", chair, 28.7, 5.05, 0, 90, (11, 11, 24)), at(e, "chair", chair, 11, -6.2, 0, 190, (11, 11, 24)), q("spool2", 24.2, 12, 90)
    else:
        for i, (x, y, z) in enumerate(((11, 5.9, 0), (19.6, 3.9, 0), (29.4, 5.4, 0), (11.4, -6.4, 0), (23, -5.8, 0), (15.8, -4.6, 0), (15.8, -5, UP), (24.6, .3, 0), (30.2, 5.8, UP))):
            at(e, f"litter{i % 2}", lambda: V.litter(1 + i % 2, 60, "paper"), x, y, z, i * 40)  # noqa: B023
# lamps and daylight
for a in w.areas2:
    x0, y0, x1, y1 = a.poly.bounds
    if a.open or a.name[2:] in ("gap", "timedoor", "hole in the roof", "open roof") or min(x1 - x0, y1 - y0) < 70:
        continue
    past, hall = a.name.startswith("y "), a.name[2:] in ("mill", "market")
    k_ = 330 if hall else 230
    nx, ny = max(1, round((x1 - x0) / k_)), max(1, round((y1 - y0) / k_))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny
            if a.poly.buffer(-10).contains(Point(x, y)):
                z = w.ground(x, y, a.z0)[0] if a.base else a.z0
                w.light(round(x), round(y), round(z + (190 if hall else 84)), (300 if past else 260) if hall else 170 if past else 135, (255, 212, 158) if past else (206, 224, 214))
w.indoor = False

# ------------------------------------------------------------ marks and signs
D_.site("A", Z.bobbinmark, 90, 84, 90, 112), D_.site("B", Z.anchormark, 270, 60, 120, 124)
AA, BB = ("", "MILL", "A"), ("", "MARKET", "B")
SG = {0: ((7, 1, 60, ((AA, 45),)), (12.4, 7.6, 90, ((AA, 0),)), (22.6, 7.9, 90, ((AA, 45),)), (10, -8.2, 270, ((AA, 90),)), (12.8, mid(12.8) + 2, 90, ((AA, 0),)), (34, -.6, 180, ((AA, 90),)), (22, mid(22) - 2, 270, ((AA, 60),))),
      1: ((34, -.6, 180, ((BB, 250),)), (33.4, -7.6, 270, ((BB, 180),)), (12.4, -8.2, 270, ((BB, 0),)), (20.6, -8.4, 0, ((BB, 315),)), (28.4, mid(28.4) - 2, 270, ((BB, 270),)), (12.4, 7.6, 90, ((BB, 270),)), (27.6, 7.5, 270, ((BB, 270),)), (6.8, .4, 60, ((BB, 300),)))}
for e in (0, 1):
    for x, y, deg, rows in SG[e]:
        try:
            D_.sign(waysigns.make("yesterday"), c_(x), c_(y + OY[e]), deg, 104, [(*a, to) for a, to in rows])
        except (SystemExit, AssertionError) as err:
            print("WARNING, no sign:", e, x, y, err)

# ------------------------------------------------------------ house fronts. The same windows and doors in both towns: painted in 1920, broken or nailed up today
STY = {"cream": ((66, 96, 76), (84, 60, 42)), "blush": ((104, 72, 52), (60, 78, 66)), "frame": ((72, 92, 112), (104, 56, 44)), "brick": None}
count, inhabited, doors_at, HOMES, Q_ = [0] * 4, {o[6] for o in FI.over}, [], {}, len(w.quarters) // 2
free = lambda p, half, z0, z1: not any(math.dist(p, t[:2]) < half + t[2] + 6 and z0 < t[4] and z1 > t[3] for t in D_.taken)  # noqa: E731
crates = [P.mean(0) for _, P, *_ in w.placed]
for f in sorted(FI.pieces, key=lambda f: (f[0][0], f[0][1], f[2])):
    key = f[4][:-1] if f[4].endswith("N") else f[4]
    if f[5].open and not f[5].wall and key in STY and f[6] is not None and math.dist(f[0], f[1]) >= 62 and f[5].name[2:] not in ("hole in the roof", "open roof"):
        HOMES.setdefault(f[6], []).append((key, f))
for home, walls_ in sorted(HOMES.items()):
    r, e, key = random.Random(home % Q_ + 11), home // Q_, walls_[0][0]
    st, low_row = ERA[e], r.random() < .6
    bays = []
    for _, (a, b, lo, hi, tex, q_, _, n) in walls_:
        L = math.dist(a, b)
        K = max(1, int(L / 128)) if key == "frame" else max(1, round(L / (200 if key == "brick" else 165)))
        for i in range(K):
            t = (64 + 128 * i) / L if key == "frame" and L > 128 else (i + .5) / K                          # between two posts
            bays.append((a + (b - a) * t, n, lo, hi, q_, L, abs(i - (K - 1) / 2)))
    yaw_ = lambda n: math.degrees(math.atan2(n[1], n[0])) - 90  # noqa: E731
    if home not in inhabited and key != "brick":
        can = [y for y in bays if not y[4].base and y[4].rank and y[2] <= 0 and y[5] > 100 and y[4].z0 == 0 and free(y[0], 50, 0, 120) and not any(math.dist(c, y[0] + y[1] * 40) < 84 for c in crates) and min([math.dist(y[0], p) for p in doors_at] + [9999]) > 420]
        if can:
            p, n, *_ = max(can, key=lambda y: min(y[5], 420) - 60 * y[6])
            D_.front(f"housedoor_{key}{e}", (lambda: finish.closeddoor(st, STY[key][1])) if not e else (lambda: Z.olddoor(st, STY[key][1])), *p, 0, yaw_(n), size=(128, 128))  # noqa: B023
            t = np.array((-n[1], n[0]))
            w.ghosthull([tuple(map(round, (*(p + t * i + n * j), h_))) for i in (-38, 38) for j in (0, 19) for h_ in (0, 8)])
            D_.taken.append((*p, 42, 0, 126)), doors_at.append(tuple(p)), count.__setitem__(0, count[0] + 1)
    for p, n, lo, hi, q_, L, _ in bays:
        z0 = max(0, q_.z0)
        t = np.array((-n[1], n[0]))
        if any(not w.air((*(p + t * i + n * j), max(lo, z0) + 60)) for i in (-52, -44, -32, 32, 44, 52) for j in (3, 9)):                        # a neighbour's wall comes too close
            continue
        if key == "brick":
            z = z0 + 128
            if L < 124 or z < lo + 6 or z + 124 > hi - 10 or not free(p, 46, z - 8, z + 124):
                continue
            s_ = r.randrange(3)
            D_.front(f"millwindow{e}{s_}", lambda: Z.millwindow(st, bool(e), s_), *p, z, yaw_(n)), D_.taken.append((*p, 52, z - 8, z + 124)), count.__setitem__(1, count[1] + 1)  # noqa: B023
            continue
        if L < 104:                                                         # too narrow for shutters: a bare wall there is a chimney breast
            continue
        for row, z in ((1, z0 + 176), (0, z0 + 46)):
            s_, u_ = r.randrange(3), r.random()
            if q_.base or not row and any(math.dist(c, p + n * 24) < 76 for c in crates) or z + 74 > hi - 12 or z < lo + 8 or not row and not low_row or not free(p, 34, z - 8, z + 72):
                continue
            state = ("open", "open", "half", "shut")[int(u_ * 4)] if not e else ("open", "half", "nailed", "nailed")[int(u_ * 4)]
            box = not e and row and s_ == 1 and state == "open"
            D_.front(f"win{e}_{key}{state}{s_}{int(box)}", (lambda: finish.window(st, STY[key][0], state=state, seed=s_, box=box)) if not e else (lambda: Z.oldwindow(st, STY[key][0], state, s_)), *p, z, yaw_(n))  # noqa: B023
            D_.taken.append((*p, 44, z - 8, z + 74)), count.__setitem__(1, count[1] + 1)
    if e:                                                                    # ivy between two bays
        for _, (a, b, lo, hi, tex, q_, _, n) in walls_:
            L = math.dist(a, b)
            u = a + (b - a) * r.uniform(.2, .8)
            if L > 200 and lo <= 0 and q_.rank and r.random() < .45 and free(u, 30, 0, 150):
                D_.front(f"ivy{int(L) % 2}", lambda: Z.ivy(seed=int(L) % 2), *u, -4, yaw_(n)), D_.taken.append((*u, 56, 0, 150)), count.__setitem__(2, count[2] + 1)  # noqa: B023
print("house fronts: %d doors, %d windows, %d ivy" % tuple(count[:3]))
for e, t in enumerate(("", "N")):
    FI.st = ERA[e]
    FI.roofs(tuple(k + t for k in ("cream", "blush", "frame", "brick")), low=190, high=340, deep=130, chimneys=.45)
FI.st = ERA[0]
FI.rooms([a + b for a in ("y ", "t ") for b in ("bakery", "bakery back", "watchmaker", "watchmaker back", "porter", "porter back", "post", "post back", "tailor", "tailor back", "hall", "upper hall", "porter's flat")], every=96, skirt=8, least=40000)
for x, y, z, yaw, k in ((8.4, 7, 236, 90, 1), (22.8, 7.9, 230, 90, 2), (9, -8.1, 236, 90, 3), (27.6, -8, 240, 90, 4)):            # washing over the streets of 1920
    p, q = (w.wall_at(c_(x), c_(y + OY[0]), z, yaw + o, 260) for o in (0, 180))
    if p and q:
        L = round(math.dist(p[:2], q[:2]))
        w.model(f"wash{k}", lambda: M.washing(L, k), (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z, math.degrees(math.atan2(p[1] - q[1], p[0] - q[0])))  # noqa: B023

w.marks, w.meta["lead"] = {}, {}
w.sounds = {"birds": (bed(("4-223127-A-14", "4-187769-A-14", "4-182795-A-14"), 48, 5, 1200, (5, 10)), True), "drip": (bed(("4-212604-A-15", "4-212604-B-15"), 23, 5, 300, (1.5, 3.5)), True)}
for i, (wav, e, x, y, z, r_, v) in enumerate((("birds", 0, 6, 0, 220, LARGE, 2), ("birds", 0, 30, 7, 220, LARGE, 2), ("birds", 1, 8, 0, 220, LARGE, 3), ("birds", 1, 27, 8, 220, LARGE, 3), ("birds", 1, 27, -11, 150, LARGE, 3), ("drip", 1, 24.6, 0, -60, MEDIUM, 3), ("drip", 0, 24.6, 0, -20, MEDIUM, 2))):
    w.sound(f"bed{i}", wav, (*w.P(c_(x), c_(y + OY[e])), z), r_, v)
_p, _a = math.radians(-w.pitch), math.radians(w.angle + 180)
F_.skybox(w.out / "gfx" / "env", w.sky, "kloofendal_48d_partly_cloudy_puresky", (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p)), light=1.0, haze=(224, 218, 204))
