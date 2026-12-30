"""de_moonbase: a mining base in a rocky basin on the moon. Outside one jump carries onto the roofs, inside everything weighs what it should. Cells of 128 units."""
import math
import sys
from PIL import Image
import shapely.affinity
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from wild import *
import photo as F_
import lunar as L
from streets import Dress

F_.install()
ANGLE, PITCH, B_, A_ = 305, -38, -200, -96
_p, _a = math.radians(-PITCH), math.radians(ANGLE + 180)
SUN = (math.cos(_p) * math.cos(_a), math.cos(_p) * math.sin(_a), math.sin(_p))
w = L.Base("de_moonbase", "Moonbase", """
Terrorists: blow up the launch pad (A) or the drill hall (B).
Counter-Terrorists: you start in the garage of the base.
Outside you weigh a third: one jump takes you over a crater or onto a roof,
but you hang in the open for a long time. Inside the air locks all is normal,
and everybody hears the doors.
""", (21 * 128, 18 * 128), top=700, bottom=-420, wall="inner", floor="plate", roof="roofing", sky="moonbase", sun=(255, 250, 240, 180), amb=(158, 170, 196, 185), angle=ANGLE, pitch=PITCH, lamp=(236, 242, 255), longest=3900, budget=1650)
m = w.m
w.flow = True
w.airless = ("tube", "lock")
grey = (158, 153, 146)
w.add("regolith", L.relit("moon_meteor_02", SUN, grey, deep=1.2, contrast=.75), 2)
w.add("fines", L.relit("moon_dusted_05", SUN, grey, deep=1.3), 2)
w.add("rock", L.relit("rock_face_03", (.3, .45, .84), (146, 142, 136), deep=1.2), 1.7)
w.add("panel", L.panels(), 1), w.add("panelfoot", L.panels((116, 122, 128), rows=(0,), seed=4), 1)
w.add("inner", L.panels((186, 190, 190), stripe=(140, 154, (74, 120, 150)), seed=7), 1)
w.add("green", L.panels((196, 204, 190), stripe=(140, 154, (92, 142, 74)), seed=8), 1)
w.add("warm", L.panels((206, 198, 180), stripe=(140, 154, (206, 120, 56)), seed=9), 1)
w.add("plate", F_.dyed("metal_plate", (120, 126, 130), 256, 256, contrast=.6), .4)
w.add("roofing", L.panels((170, 172, 170), rows=(0, 64, 128, 192), seed=3), 2)
w.add("ceil", F_.dyed("blue_metal_plate", (150, 154, 156), 128, 128, contrast=.5), 2)
w.add("concrete", F_.dyed("concrete_floor_worn_001", (150, 150, 148), 256, 256, contrast=.9), 1.2)
w.add("hazard", L.hazard(), 1), w.add("lockdoor", L.panels((190, 116, 52), 64, 128, rows=(0, 64), cols=(0,)), 1), w.add("frame", F_.dyed("blue_metal_plate", (92, 98, 106), 64, 64, contrast=.5), 1)
w.add("rung", F_.dyed("rusty_metal_02", (150, 152, 154), 64, 64), 1), w.add("steel", F_.dyed("rusty_painted_metal", (150, 154, 158), 64, 64, contrast=.5), 1)
w.add("glow", Image.new("RGB", (16, 16), (244, 250, 255)), 1)
U = lambda p: [(x * 128, y * 128) for x, y in p]  # noqa: E731
ngon = lambda x, y, r, n=8, o=.5: [(x + r * math.cos((i + o) * math.tau / n), y + r * math.sin((i + o) * math.tau / n)) for i in range(n)]  # noqa: E731


def place(name, pts, z=0, top=None, floor="regolith", **kv):
    return w.place(name, U(pts), z, top or z + 420, floor=floor, **kv)


def lane(name, *pts, wide=265, top=400, floor="regolith", **kv):
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in pts], top, rise=0, floor=floor, **kv)


def room(name, x0, y0, x1, y1, z=0, h=132, wall="inner", floor="plate", **kv):
    w.inside(name, U([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), z, h, wall, floor, "ceil", **kv)


def hall(name, *pts, wide=130, h=112, wall="inner", floor="plate", ceil="ceil", rise=0):
    Q = [pts[0]]                                                               # a slope in short pieces: each keeps its roof low, under the floors above
    for a, b in zip(pts, pts[1:]):
        k = max(1, math.ceil(abs(b[2] - a[2]) / 40))
        Q += [tuple(a[j] + (b[j] - a[j]) * i / k for j in (0, 1)) + (round((a[2] + (b[2] - a[2]) * i / k) / 8) * 8,) for i in range(1, k + 1)]
    w.lane(name, [(x * 128, y * 128, z, wide) for x, y, z in Q], 0, wall=wall, floor=floor, ceil=ceil, h=h, rise=rise, rank=.9)


def door(x0, y0, x1, y1, z=0, wide=96, h=108):
    w.lane("door", [(x0 * 128, y0 * 128, z, wide), (x1 * 128, y1 * 128, z, wide)], 0, wall="frame", floor="plate", ceil="frame", h=h, rank=.8)


# ------------------------------------------------------------ outside: basins and canyons
place("landing", [(2, 1.6), (2.2, -2.8), (7, -2.9), (7.2, 1.6), (5.8, 3.4), (7.8, 4.7), (10.6, 4.9), (10.6, 8.4), (7.4, 10.6), (2.4, 9.4)])
lane("west canyon", (5, 9.4, 0), (3.6, 14, 0), (8, 19.4, 0), (5.4, 24.4, 0), (6.4, 27.4, A_))
place("crater", ngon(8.5, 30, 6, 10), A_, 660)
lane("north rim", (13, 32.4, A_), (16.6, 33.6, 0), (21.4, 35, 0), (26.8, 33.1, 0))
lane("east canyon", (38, 30, 0), (39.6, 28, 0), (35.6, 22.5, 0), (39, 17.8, 0), (37, 13.4, 0))
place("yard", [(28.2, 9.4), (36.2, 8.8), (38.6, 10.6), (38.2, 14.6), (33, 15.6), (28.4, 13.4)], top=520)
place("solar field", [(13, 9.6), (23.4, 9.2), (24, 13.4), (17.4, 13.8), (13.4, 13.4)])
lane("south pass", (9.8, 6.6, 0), (14, 10.8, 0)), lane("cut", (23, 10.2, 0), (25.7, 8, 0), (29, 10.6, 0), wide=245)
# ------------------------------------------------------------ the base: roofs first
ROOFS = [("greenhouse roof", [(11.6, 17.8), (17.8, 17.8), (17.8, 25.6), (11.6, 25.6)], 160, 0), ("hub roof", ngon(21, 21.5, 4.76), 208, .1), ("workshop roof", [(17.6, 13.8), (24.8, 13.4), (24.8, 18.4), (17.6, 18.4)], 160, 0),
         ("crew roof", [(24.8, 19), (30.6, 19), (30.6, 25.2), (24.8, 25.2)], 160, 0), ("lab roof", [(24.8, 14.2), (31.2, 14.2), (31.2, 19), (24.8, 19)], 160, 0), ("west gallery roof", [(8.4, 20.5), (11.6, 20.5), (11.6, 22.5), (8.4, 22.5)], 128, 0),
         ("east gallery roof", [(30.6, 21), (35.6, 21), (35.6, 23), (30.6, 23)], 128, 0), ("corridor roof", [(20, 25.2), (30.6, 25.2), (30.6, 26.8), (27.4, 26.8), (27.4, 30.2), (24, 30.2), (20, 27.8)], 160, 0),
         ("garage roof", [(27.4, 26.8), (37, 26.8), (37, 34.6), (27.4, 34.6)], 208, 0), ("rim gallery roof", [(17, 25.6), (20, 25.2), (19.4, 28.6), (17.4, 29.8), (13.8, 29.8), (13.8, 27.2), (16.2, 27.2)], 128, 0)]
HUB, GAR = Polygon(U(ROOFS[1][1])), Polygon(U(ROOFS[8][1]))
OUT = unary_union([Polygon([(x + w.middle_at[0], y + w.middle_at[1]) for x, y in a.poly.exterior.coords]) for a in w.areas2])          # what is already dug: the open country
w.modules, done = [], []
for n, p, z, r in ROOFS:                                                       # no two roofs over the same spot
    q = Polygon(U(p))
    if n != "hub roof":
        q = q.difference(HUB)
    q = max(getattr(q.difference(unary_union(done).buffer(1)), "geoms", [q.difference(unary_union(done))] if done else [q]), key=lambda g: g.area)
    done.append(q)
    w._add(n, list(q.exterior.coords)[:-1], z, 600, None, "roofing", "sky", r)
FULL = unary_union([*done, OUT])
near = unary_union(done).buffer(260)
for g in getattr(FULL.buffer(200, join_style=2).buffer(-200, join_style=2).difference(FULL).intersection(near), "geoms", []):                 # slivers of rock between roofs and canyons become roof
  for g in getattr(g.buffer(-2).buffer(4, join_style=2), "geoms", [g.buffer(-2).buffer(4, join_style=2)]):
    if g.area > 300:
        level = max(((g.buffer(8).intersection(q).area, z) for q, z in zip(done, [r[2] for r in ROOFS])), default=(0, 160))[1]          # as high as the roof it touches most
        done.append(g)
        w._add("filler", list(Polygon(g.exterior).simplify(4).exterior.coords)[:-1], min(level, 160), 600, None, "roofing", "sky", -.1)
w.modules = [shapely.affinity.translate(q.buffer(2), -w.middle_at[0], -w.middle_at[1]) for q in done]
# ------------------------------------------------------------ the base: rooms
w.inside("hub", U(ngon(21, 21.5, 4)), 0, 180, "inner", "plate", "ceil")
w.inside("hatch", U([(23.7, 22), (24.7, 22), (24.7, 23), (23.7, 23)]), 0, 600, "inner", "plate", "sky", rank=3)
w.place("greenhouse", U([(12.2, 18.4), (17, 18.4), (17, 25), (12.2, 25)]), 0, 600, "green", "concrete"), door(16.8, 21.5, 17.6, 21.5)
room("workshop", 18.2, 14.5, 24.2, 17.4, h=136, wall="warm", floor="concrete"), door(21, 17.2, 21, 18.1)
room("mess", 25.2, 19.5, 30.2, 22.2, wall="warm"), door(24.5, 20.6, 25.4, 20.6), room("bunks", 25.2, 22.5, 30.2, 24.8), door(27.6, 22, 27.6, 22.7)
room("lab", 25.4, 15, 30.6, 18.4, h=136), door(28.4, 18.2, 28.4, 19.7), door(24, 16.2, 25.6, 16.2)
room("garage", 28, 27.4, 36.4, 34, h=184, floor="concrete"), door(29.2, 24.6, 29.2, 27.6)
hall("corridor", (21, 25, 0), (21.4, 27.2, 0), (24.4, 28.8, 0), (28.2, 28.8, 0)), hall("rim gallery", (18.5, 24.1, 0), (17.9, 26.8, 0), (16.6, 28.4, 0), (15.2, 28.4, 0))
hall("west gallery", (12.4, 21.5, 0), (10.4, 21.5, 0)), hall("east gallery", (30, 22 - .6, 0), (31.4, 22, 0), (33.4, 22, 0))
# ------------------------------------------------------------ B, under the yard, and its four ways in
w.inside("drill hall", U([(30, 8), (37.2, 7.6), (38, 10), (37.6, 14.4), (31.2, 14.8), (29.6, 12)]), B_, 152, "rock", "concrete", "rock")
w.inside("shaft", U(ngon(33.5, 11.9, 1.15)), B_, 720, "rock", "concrete", "sky", rank=3)
hall("lab stair", (26.4, 15.2, 0), (26.4, 14.7, 0), (26.4, 11.8, B_), (26.4, 11, B_), (30, 11, B_), wide=112, h=124, rise=8)
hall("ramp", (39.2, 12.6, 0), (40.6, 12.2, 0), (41, 9.4, -110), (39.6, 7.6, B_ + 20), (37, 8.6, B_), wall="rock", floor="fines", ceil="rock", h=124)
hall("conveyor", (36.5, 18, 0), (35.9, 18, 0), (34.7, 17.8, -48), (34, 15.7, -160), (33.9, 14.2, B_), wall="rock", floor="concrete", ceil="rock", wide=112, h=112)
hall("tube", (12.4, 27.4, A_), (14.2, 24.4, -156), (15.9, 17, -156), (17.1, 14, 0), (17.1, 13.1, 0), wide=150, h=128, wall="rock", floor="fines", ceil="rock")
# ------------------------------------------------------------ air locks: x, y, way through, wide, high
LOCKS = [(9.7, 21.5, 180, 104, 108), (34.1, 22, 0, 104, 108), (21, 14, 270, 104, 108), (14.7, 28.4, 180, 104, 108), (27.4, 33.1, 180, 150, 128), (37, 30, 0, 150, 128), (38.7, 12.6, 0, 104, 108), (36.8, 18, 0, 128, 108)]
for i, (x, y, yaw, wide, h) in enumerate(LOCKS):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    w.lane("airlock", [((x - c * .75) * 128, (y - s * .75) * 128, 0, wide), (x * 128, y * 128, 0, wide)], 0, wall="hazard", floor="plate", ceil="frame", h=h, rank=.8, rise=0)
    w.lane("lock", [(x * 128, y * 128, 0, wide), ((x + c * 1.7) * 128, (y + s * 1.7) * 128, 0, wide)], 0, wall="hazard", floor="plate", ceil="frame", h=h, rank=.8, rise=0)
# ------------------------------------------------------------ teams, sites, places
T0, C0 = w.P(4.6 * 128, -.8 * 128), w.P(30 * 128, 31.4 * 128)
for n, (x, y), t, yaw in (("T", T0, 1, 70), ("CT", C0, 2, 230)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 0, yaw, (x - 300, y - 250, 0, x + 300, y + 250, 160))
    w.meta["starts"][n] = (x, y, 0)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, z, (dx, dy) in (("A", "LAUNCH PAD", (11, 31.5), A_, (3.4, 2.6)), ("B", "DRILL HALL", (33.5, 11.9), B_, (3.4, 3))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    c = C(w.P(0, 30 * 128)[1]) if k == "A" else b
    a0 = C(w.P(8.5 * 128, 0)[0]) if k == "A" else a
    w.site(k, n, a0 - dx - .8 * (k == "A"), c - dy - .8 * (k == "A"), a0 + dx + .8 * (k == "A"), c + dy + .8 * (k == "A"), z, (a, b), [-4, 9], floor=False)
for n, x, y, z in (("west canyon", 5.8, 17, 0), ("north rim", 20, 34.6, 0), ("east canyon", 36.4, 22.6, 0), ("yard", 30.4, 11.6, 0), ("solar field", 18.5, 11.6, 0), ("cut", 25.7, 8.2, 0), ("hub", 21, 20, 0), ("greenhouse", 14.6, 21.5, 0),
                   ("workshop", 21, 16, 0), ("mess", 27.7, 20.8, 0), ("bunks", 27.6, 23.6, 0), ("lab", 28, 16.8, 0), ("lava tube", 15, 21, -156), ("lab stair", 28, 11, B_), ("ramp", 41, 9.6, -104), ("conveyor", 34.3, 16.2, -90), ("hub roof", 21, 21.5, 208)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
