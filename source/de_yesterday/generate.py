"""de_yesterday: one mill town twice, in 1920 and a hundred years later. Five doorways lead from one into the other. Plan in cells of 128 units; town(e) carves both,
what differs stands behind `if e == ...`. 1920 lies in the south of the map, today in the north."""
import math
import sys
from PIL import Image, ImageDraw
from shapely.geometry import Point, Polygon
from town import Town
from wild import *
import photo as F_
import eras
from streets import Dress

F_.install()
UP, G, WET, TOP = 144, -120, -30, 300                                             # upper floors, bed of the canal, its water in 1920, height of the houses
OY = (13.4, 40.4)                                                                 # middle of the canal of each town
w = Town("de_yesterday", "Yesterday", """
One town, twice: in 1920 and a hundred years later. Five doorways glow:
walk through one and you stand in the other time.
Terrorists: you start in 1920. Blow up the silk mill (A) in 1920
or the market hall (B) today.
Counter-Terrorists: you start today.
Cracked walls: what you blow open in 1920 is open today as well.
""", (20 * 128, 27 * 128), top=700, bottom=-300, wall="cream", floor="cobble", roof="slate", sky="yesterday", sun=(255, 238, 212, 150), amb=(192, 202, 216, 400), angle=235, pitch=-48, lamp=(255, 214, 160), longest=3400, budget=1500)
m = w.m
w.steps_drawn = True
w.house_deep = 9000                                                               # each house its own block to the rim: or one wall colour runs round a whole town


def add(name, im, scale, old=None):
    """one surface for both towns: `name` in 1920, `name`N today, dirtier and greener"""
    w.add(name, im, scale)
    w.add(name + "N", old or aged(im), scale)


def aged(im, moss=.3, rgb=(74, 84, 46), dim=.8, seed=3):
    im = im.convert("RGB")
    grey = Image.fromarray((np.array(im).astype(float) * dim * .75 + np.array(im.convert("L")).astype(float)[..., None] * dim * .25 * (.96, 1.02, .94)).clip(0, 255).astype(np.uint8))
    return F_.blend(grey, F_.dyed("mossy_rock", rgb, *im.size, keep=.2, contrast=1.1), seed, moss, .5)


def framed(plaster, w_=512, h_=256, wood=(70, 50, 36)):
    """timber framing over plaster: posts, rails and braces"""
    im, tim = plaster.resize((w_, h_)).convert("RGB"), F_.dyed("weathered_brown_planks", wood, w_, h_, keep=.15, contrast=1.1)
    k = Image.new("L", (w_, h_), 0)
    d = ImageDraw.Draw(k)
    for x in range(0, w_ + 1, 128):
        d.rectangle((x - 9, 0, x + 9, h_), fill=255)
    for y in (0, 122, h_):
        d.rectangle((0, y - 9, w_, y + 9), fill=255)
    for x, s_ in ((0, 1), (256, -1), (256, 1), (512, -1)):
        d.line((x, h_, x + s_ * 124, 128), fill=255, width=15)
    im.paste(tim, (0, 0), k)
    e = np.array(k).astype(int)
    a = np.array(im).astype(float)
    edge = np.zeros_like(e, bool)
    edge[2:, :] |= (e[:-2] > 0) & (e[2:] == 0)
    edge[:, 2:] |= (e[:, :-2] > 0) & (e[:, 2:] == 0)
    a[edge] *= .62
    return Image.fromarray(a.astype(np.uint8))


pl = lambda rgb, n="plastered_wall_03", k=.1, c=.8: F_.dyed(n, rgb, 512, 512, keep=k, contrast=c)  # noqa: E731
ruin = lambda rgb, s=1: F_.blend(F_.dyed("rough_plaster_broken", rgb, 512, 512, keep=.45, contrast=1), F_.dyed("rough_plaster_brick_02", (128, 100, 82), 512, 512, keep=.5), s, .3, .2)  # noqa: E731
add("cream", pl((214, 198, 164)), 1.4, aged(ruin((168, 160, 138)), .16))
add("blush", pl((196, 146, 118)), 1.4, aged(ruin((150, 126, 108), 2), .16, seed=5))
add("frame", framed(pl((216, 204, 176))), 1, aged(framed(ruin((160, 152, 132), 4), wood=(66, 60, 52)), .16, seed=6))
add("brick", F_.dyed("brick_wall_006", (152, 92, 70), 512, 512, keep=.4), 1.3, aged(F_.dyed("brick_wall_006", (132, 92, 76), 512, 512, keep=.4), .3))
add("base", F_.dyed("rustic_stone_wall", (142, 132, 116), 512, 256, keep=.3), 1.2)
add("quay", F_.dyed("medieval_wall_01", (138, 130, 114), 512, 512, keep=.3), 1.4)
_cob = F_.dyed("cobblestone_floor_01", (150, 132, 108), 512, 512, keep=.25, contrast=.9)
add("cobble", _cob, .7, F_.blend(F_.dyed("cobblestone_floor_01", (112, 112, 98), 512, 512, keep=.2), F_.dyed("forest_ground_04", (88, 100, 58), 512, 512, keep=.25), 7, .42, .3))
add("flags", F_.dyed("stone_embedded_tiles", (150, 140, 122), 256, 256, keep=.3), 1.2)
add("boards", F_.dyed("old_wood_floor", (138, 100, 66), 256, 256, keep=.3), 1.2)
add("beams", F_.dyed("wooden_planks", (112, 84, 60), 256, 256, keep=.2, contrast=.8), 1.4)
add("paper", F_.dyed("beige_wall_001", (188, 172, 132), 256, 256, keep=.1, contrast=.6), 1.2, F_.surface("decrepit_wallpaper", 512, 512, .85))
add("white", F_.dyed("plastered_wall_03", (212, 206, 190), 256, 256, keep=.05, contrast=.45), 1.4, F_.dyed("worn_cracked_plaster", (150, 148, 132), 512, 512, keep=.3))
add("slate", F_.dyed("roof_planks", (92, 98, 110), 256, 256, contrast=.5), 1)
add("frames", F_.dyed("weathered_brown_planks", (104, 76, 54), 128, 128, keep=.2), 1)
w.add("bed", F_.dyed("brown_mud_02", (96, 88, 68), 512, 512, keep=.3), 2), w.add("bedN", F_.blend(F_.dyed("dry_ground_01", (132, 118, 92), 512, 512, keep=.35), F_.dyed("forest_leaves_02", (96, 94, 54), 512, 512, keep=.4), 4, .4, .3), 2)
w.add("rubble", F_.dyed("rustic_stone_wall", (124, 112, 98), 256, 256, keep=.35, contrast=1.3), 1)
w.add("cracked", F_.blend(F_.dyed("rough_plaster_brick_02", (170, 120, 92), 256, 256, keep=.5, contrast=1.2), F_.dyed("damaged_plaster", (196, 184, 158), 256, 256, keep=.3), 3, .35, .1), 1)
w.add("crackedN", aged(F_.blend(F_.dyed("rough_plaster_brick_02", (150, 112, 92), 256, 256, keep=.5, contrast=1.2), F_.dyed("damaged_plaster", (160, 154, 134), 256, 256, keep=.3), 3, .35, .1), .2), 1)
w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (.95, 1, 1.06), .4), 1)
U = lambda p: [(x * 128, y * 128) for x, y in p]  # noqa: E731
CANAL = ((8.5, -.7), (14, -.6), (20, .5), (23.4, .2), (25.8, -.1), (32.6, -.7))                    # middle of the canal, measured from OY


def mid(x):
    for (a, p), (b, q_) in zip(CANAL, CANAL[1:]):
        if x <= b:
            return p + (q_ - p) * max(0, (x - a) / (b - a))
    return CANAL[-1][1]


DOORS = {"bakery": (10.625, 4.5625), "watchmaker": (20.375, 5.125), "porter": (29.625, 4.4375), "post": (11.375, -5.375), "tailor": (23.375, -4.875)}                # x, middle of the wall from OY
SHOPS = {                                                                        # the houses round the doorways: x0, x1, y0, y1 from OY
    "bakery": (9.2, 12.4, 2.75, 6.2), "watchmaker": (18.9, 21.4, 3.5, 7), "porter": (28.2, 31.2, 2.6, 6.3), "post": (9.8, 13, -7.1, -3.9), "tailor": (21.9, 24.8, -6.7, -3.2)}


def town(e):
    o, t, N_ = OY[e], ("", "N")[e], ("y ", "t ")[e]
    T = lambda s_: s_ + t if s_ else s_  # noqa: E731

    def L(p):
        return U([(x, y + o) for x, y in p])

    def place(n, pts, z=0, top=TOP, floor="cobble", wall=None, **kv):
        return w.place(N_ + n, L(pts), z, top, floor=T(floor), wall=T(wall), **kv)

    def lane(n, *pts, wide=240, top=TOP, floor="cobble", wall=None, **kv):
        return w.lane(N_ + n, [(x * 128, (y + o) * 128, z, wide) for x, y, z in pts], top, floor=floor if floor in ("rubble",) else T(floor), wall=T(wall), **kv)

    def room(n, x0, x1, y0, y1, z=0, h=None, wall="paper", floor="boards", ceil="beams", **kv):
        return w.inside(N_ + n, L([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), z, h or (128 if z < UP else 112), T(wall), T(floor), "sky" if ceil == "sky" else T(ceil), **kv)

    def gap(x0, x1, y0, y1, z=0, h=108, tex="frames", floor="flags", **kv):
        return w.inside(N_ + "gap", L([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), z, h, T(tex), T(floor), T(tex), rank=.8, **kv)

    def stair(n, a, b, wide=88, wall="paper", floor="boards", h=108):
        w.lane(N_ + n, [(a[0] * 128, (a[1] + o) * 128, a[2], wide), (b[0] * 128, (b[1] + o) * 128, b[2], wide)], 0, wall=T(wall), floor=T(floor), ceil=T("beams"), h=h, rank=1.3)
    # ---------------- squares, the two streets, the canal with its quays
    place("station", [(1.6, -5.4), (7.2, -5.6), (8.3, -3.2), (8.3, 2), (7.2, 3.6), (1.6, 3.4)])
    place("east square", [(33, -4.4), (38, -4.6), (38.6, 2.8), (33.6, 3.2), (32.4, 1.4), (32.4, -2.6)])
    lane("north street a", (5.4, 2.6, 0), (6.2, 6.4, 0), (11, 7.9, 0), (15.4, 7.1, 0), (17, 8, 0)), lane("north street b", (18.4, 8, 0), (20.6, 8.2, 0), (24.6, 7.4, 0), *(((28.1, 7.51, 0),) if e == 0 else ((31, 7.6, 0), (34.8, 6.4, 0), (35.6, 2, 0))))
    if e == 0:                                                                  # the bridge house stands over the street of 1920: the street is cut there, or its sky would fill the room above
        lane("north street c", (29.4, 7.55, 0), (31, 7.6, 0), (34.8, 6.4, 0), (35.6, 2, 0))
    lane("silk gate", (16.4, 7.9, 0), (18.9, 8, 0), wide=150, h=136, ceil=T("beams"), wall="base")
    lane("south street a", (5.2, -4.4, 0), (6, -7.6, 0), (11, -8.4, 0), (15, -7.5, 0), (16.6, -8.3, 0)), lane("south street b", (18, -8.3, 0), (20.6, -8.5, 0), (26, -7.8, 0), (31, -8.3, 0), (34.8, -7.2, 0), (35.6, -3.6, 0))
    lane("dyer gate", (16, -8.3, 0), (18.6, -8.3, 0), wide=204, h=136, ceil=T("beams"), wall="base")
    N1, S1 = [], []
    for x, y in CANAL:
        N1.append((x, y)), S1.append((x, y))
    lane("north quay a", *[(x, mid(x) + 2, 0) for x in (7.8, 14, 20, 23.7)], wide=222, floor="flags"), lane("north quay b", *[(x, mid(x) + 2, 0) for x in (25.5, 33.2)], wide=222, floor="flags")
    lane("south quay a", *[(x, mid(x) - 2, 0) for x in (7.8, 14, 20, 23.7)], wide=222, floor="flags"), lane("south quay b", *[(x, mid(x) - 2, 0) for x in (25.5, 33.2)], wide=222, floor="flags")
    for n, xs in (("canal west", (8.1, 14, 20, 23.6)), ("canal east", (25.6, 32.7))):
        w._add(N_ + n, L([(x, mid(x) - 1.22) for x in xs] + [(x, mid(x) + 1.22) for x in xs[::-1]]), G, TOP, T("quay"), T("bed"), "sky", 3)
    # the mill bridge: a house over the canal, with a way through it along both quays
    w.inside(N_ + "under the bridge", L([(23.6, mid(23.6) - 1.22), (25.6, mid(25.6) - 1.22), (25.6, mid(25.6) + 1.22), (23.6, mid(23.6) + 1.22)]), G, -14 - G, T("quay"), T("bed"), T("beams"), rank=3)
    room("mill bridge", 23.9, 25.3, -1.6, 1.6, h=124, wall="frame", rank=1)
    for s_ in (-1, 1):
        lane("quay arch", (23.3, s_ * 2.15 + mid(23.4), 0), (25.9, s_ * 2.15 + mid(25.8), 0), wide=250, h=124, ceil=T("beams"), wall="base", floor="flags")
    def slope(x0, y0, x1, y1, z0, z1, tex, way, rise=0):
        """a flight of steps (rise) or a heap to walk up (0), climbing towards way"""
        c = {0: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 180: [(x1, y1), (x0, y1), (x0, y0), (x1, y0)], 90: [(x1, y0), (x1, y1), (x0, y1), (x0, y0)], 270: [(x0, y1), (x0, y0), (x1, y0), (x1, y1)]}[way]
        w.steps(L(c), z0, z1, tex, rise)
    if e:                                                                        # the stone bridge has fallen into the dry canal: one climbs down and up over it
        slope(15.7, mid(16.6) - 1.28, 17.5, mid(16.6) + .1, G, 0, "rubble", 270), slope(15.9, mid(16.6) - .1, 17.7, mid(16.6) + 1.28, G, 0, "rubble", 90)
        slope(27, mid(28) + .5, 29.6, mid(28) + 1.3, G, 0, T("quay"), 0, 8), slope(9.4, mid(10) - 1.2, 12, mid(10) - .5, G, 0, T("quay"), 180, 8)
    else:
        slope(11.4, mid(12) + .5, 14, mid(12) + 1.25, G, 0, "quay", 0, 8), slope(19.4, mid(20.6) - 1.3, 22, mid(20.6) - .5, G, 0, "quay", 180, 8), slope(27, mid(28) + .5, 29.6, mid(28) + 1.3, G, 0, "quay", 180, 8)
    # ---------------- the houses with the time doors: a room to the quay, a room to the street, the doorway between them
    for n, (x0, x1, y0, y1) in SHOPS.items():
        x, y = DOORS[n]
        room(n, x0, x1, y0, y - .5, wall="white"), room(n + " back", x0 + .4 * (n == "bakery"), x1, y + .5, y1, wall="paper")          # the street runs aslant behind the bakery
        w.inside(N_ + "timedoor", L([(x - .375, y - .5), (x + .375, y - .5), (x + .375, y + .5), (x - .375, y + .5)]), 0, 112, T("frames"), T("flags"), T("frames"), rank=.9)
    # house doors: a little beside the time door, so that nobody shoots straight through a house
    gap(9.6, 10.35, 1.8, 2.9), gap(11.3, 12.05, 6.1, 7.6), gap(19.3, 20.05, 3, 3.6), gap(20.4, 21.15, 6.9, 7.6), gap(30.1, 30.85, 2.2, 2.8), gap(28.5, 29.25, 6.2, 6.9)
    gap(12, 12.75, -4, -3), gap(10.2, 10.95, -7.7, -7), gap(22.2, 22.95, -3.3, -2.4), gap(23.8, 24.55, -7.4, -6.6)
    # ---------------- ways between street and quay that keep the time
    if e == 0:
        lane("rope alley", (14.6, 2.4, 0), (14.4, 4.6, 0), (15.2, 7, 0), wide=150)                                          # today: buried
    else:
        lane("fallen house", (26.6, 2.4, 0), (26.4, 4.8, 0), (25.4, 7.2, 0), wide=190, floor="cobble")                      # 1920: a house stands here
        lane("broken row", (28.4, -2.6, 0), (28.2, -5, 0), (29.2, -7.8, 0), wide=190, floor="cobble")
        w.lane(N_ + "rubble hill", [(19.7 * 128, (-2.2 + o) * 128, 0, 150), (19.5 * 128, (-5.1 + o) * 128, UP + 8, 150)], 440, floor="rubble", wall=T("brick"), rise=0, rank=1.1)       # up to the roofs before B
        w.roofway(N_ + "roofs", L([(18.8, -5), (21.6, -5), (21.6, -7.55), (18.8, -7.65)]), UP + 8, 440, floor=T("slate"), wall=T("brick"))
    lane("mill passage", (22.3, 2.4, 0), (22.3, 4.4, 0), (22.7, 7, 0), wide=128, h=124, ceil=T("beams"), wall="base", floor="flags")      # shut by a cracked wall
    lane("market passage", (26.4, -2.4, 0), (26.4, -7.2, 0), wide=128, h=124, ceil=T("beams"), wall="base", floor="flags")               # the same
    # the boarding house: straight through on the ground, rooms above with windows to both sides
    room("hall", 14, 17.2, -6.4, -3.4, wall="white", floor="flags"), gap(14.4, 15.15, -7.1, -6.3), gap(16, 16.75, -3.5, -2.5)
    stair("stairs", (13.85 + .55, -5.9, 0), (13.85 + .55, -3.75, UP))
    room("landing", 14, 15.2, -3.8, -3.4, UP), room("upper hall", 14.8, 17.2, -6.4, -3.4, UP)
    for x, y0, y1 in ((16.2, -3.5, -2.6), (16.2, -7.2, -6.3)):
        gap(x - .25, x + .25, y0, y1, UP + 40, 62, floor="frames")
    # ---------------- A: the silk mill, with a gallery along its south wall and a bridge over the street from the porter's house
    place("mill yard", [(18.7, 9), (21.6, 9), (21.6, 12.6), (18.7, 12.6)]), lane("yard way", (20, 8.6, 0), (20, 9.6, 0), wide=190)
    room("mill", 22.2, 31.6, 8.9, 13, h=262, wall="brick", floor="boards"), gap(25.4, 26.5, 8.2, 9, h=124), gap(30.6, 31.4, 8.4, 9, h=112), gap(21.5, 22.3, 10.8, 11.6, h=112)
    stair("porter's stairs", (31.75, 3.45, 0), (31.75, 5.2, UP)), gap(31.1, 32.09, 2.72, 3.5), room("porter's flat", 28.2, 32.1, 5, 6.3, UP), gap(28.45, 29.05, 6.25, 6.7, UP)
    if e == 0:
        lane("under the bridge", (28, 7.52, 0), (29.5, 7.55, 0), wide=250, h=128, ceil=T("beams"), rank=2.4), room("sky bridge", 28.3, 29.2, 6.6, 8.6, UP, wall="frame", rank=2.4), gap(28.45, 29.05, 8.5, 9, UP), slope(22.95, 8.95, 24.95, 9.7, 0, UP, ("boards", "frames"), 0, 9)      # stairs up to the gallery of the mill
    else:
        w.inside(N_ + "hole in the roof", L([(25.5, 10), (28.6, 9.8), (29, 12), (26, 12.3)]), 262, 200, T("brick"), T("boards"), "sky", rank=1)
    # ---------------- B: the market hall, three arches to the street, a yard on its side
    place("market yard", [(18.4, -12.8), (21.4, -12.8), (21.4, -9.4), (18.4, -9.4)]), lane("market way", (20, -9.8, 0), (20, -8.4, 0), wide=190)
    room("market", 22, 31, -13.4, -9.3, h=236, wall="brick", floor="flags")
    for x in (23.4, 26.5, 29.6):
        gap(x - .55, x + .55, -9.4, -8.6, h=132, tex="base")
    gap(21.3, 22.1, -12, -11.2, h=112), gap(30.9, 31.7, -11.6, -10.8, h=112)
    lane("cart lane", (31.8, -11.2, 0), (34, -10.9, 0), (34.6, -7.6, 0), wide=190)
    if e == 1:
        w.inside(N_ + "open roof", L([(25, -12.6), (28.6, -12.8), (28.9, -10.6), (25.4, -10.3)]), 236, 220, T("brick"), T("beams"), "sky", rank=1)
    # ---------------- whose house is where
    W = "brick"
    for x, y, tex in ((0, 0, W), (4, 5.6, "cream"), (4, -8, "blush"), (8.6, 9.8, "frame"), (13, 10, "cream"), (16.6, 10.4, "blush"), (20, 14, W), (24, 12, W), (28, 12, W), (31, 12, W), (34, 9, "cream"), (37.6, 6, "frame"), (40, 0, "cream"), (37.6, -7.4, "blush"),
                      (8, 4.4, "cream"), (10.8, 4.6, "frame"), (13, 4.7, "blush"), (16.7, 5, "cream"), (20.2, 5.2, "frame"), (22.3, 4.6, W), (24.6, 4.6, W), (26, 4.8, "blush"), (29.7, 4.4, "cream"), (32.6, 4.4, W),
                      (8, -5, "blush"), (11.4, -5.4, "cream"), (15.6, -5, "frame"), (18.4, -5.4, "blush"), (20.6, -5.4, "cream"), (23.3, -5, "blush"), (26.2, -5, W), (29, -5.4, "cream"), (31.6, -5.4, "frame"),
                      (8.4, -10.6, "frame"), (13, -10.6, "blush"), (16.6, -10.8, "cream"), (20, -14, W), (24, -12, W), (28, -12, W), (32.4, -13, W), (33, -9.4, "cream"), (36.4, -10.6, "frame"), (24.6, 0, "frame")):
        w.quarter(x * 128, (y + o) * 128, (T(tex), T("base"), 44))
    for n, x, y, z in (("station", 5, -2, 0), ("east square", 35.4, -1, 0), ("north street", 11, 7.9, 0), ("mill street", 25, 7.5, 0), ("south street", 11, -8.4, 0), ("market street", 26, -7.9, 0), ("quay", 12, mid(12) + 2, 0), ("south quay", 18, mid(18) - 2, 0), ("lock", 30, mid(30) + 2, 0),
                       ("mill bridge", 24.6, 0, 0), ("canal", 18, mid(18), G), ("lock basin", 29, mid(29), G), ("bakery", 11.6, 3.5, 0), ("watchmaker", 19.4, 4.1, 0), ("porter", 28.8, 3.3, 0), ("post", 12.4, -4.4, 0), ("tailor", 24.2, -4, 0), ("boarding house", 16, -5, 0), ("upper hall", 16, -5, UP), ("mill yard", 20, 11, 0), ("market yard", 20, -11.6, 0), ("porter's flat", 30, 5.6, UP)):
        w.meta["places"][N_ + n] = (*w.P(x * 128, (y + o) * 128), z)


town(0), town(1)
w.meta["places"]["roofs"] = (*w.P(20.8 * 128, (-6 + OY[1]) * 128), UP + 8)
# ------------------------------------------------------------ teams, sites
T0, C0 = w.P(4 * 128, (-2 + OY[0]) * 128), w.P(35.8 * 128, (-1 + OY[1]) * 128)
for n, (x, y), t, yaw in (("T", T0, 1, 0), ("CT", C0, 2, 180)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 0, yaw, (x - 300, y - 250, 0, x + 300, y + 250, 160))
    w.meta["starts"][n] = (x, y, 0)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, (dx, dy) in (("A", "SILK MILL", (27, 11 + OY[0]), (3.2, 2.4)), ("B", "MARKET HALL", (27, -11.5 + OY[1]), (3.4, 2.4))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, 0, (a, b), [-4, 14], floor=False)
w.blunt(square=26)                                                                # no razor edges where streets part
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
