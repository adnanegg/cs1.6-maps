"""de_amazon: a river, two banks, mud, huts and a wrecked plane. The jungle never shuts up."""
import math
import random
from big import *

k = {"ju": (("hedge", (40, 92, 44)), ("flat", (96, 92, 56), 22), "sky"), "ri": (("rock", (92, 76, 54)), ("flat", (84, 72, 50), 16), "sky"), "hu": (("plank", (140, 104, 64)), ("plank", (120, 88, 56)), (90, 70, 46)), "ry": (("plank", (140, 104, 64)), ("flat", (150, 130, 72), 30), "sky")}
w = Big("de_amazon", "The Amazon", """
Terrorists: the flooded camp in the northwest (A) or the plane wreck in the southeast (B). Four researchers sit in your river lodge.
Counter-Terrorists: stop the bomb, or walk the researchers back over the bridge.
Warning: if the time runs out, the bombsites are safe and the Counter-Terrorists win.
Birds fall silent for nobody. Listen between the frogs.
""", (96, 86), k, sky="green", frames="timber", kit=("logs", "mossrock", "bush", "bigrock", "boulder", "bush", "planks"), sun=(226, 236, 170, 84), amb=(120, 170, 130, 60), angle=70, pitch=-60, crate_rgb=(130, 104, 66), pal={"leaf": (44, 104, 40), "stone": (110, 116, 96), "cloth": (190, 110, 40)}, skyrgb=(150, 180, 160), longest=4200)
L = -64
w.levels = [0, L]
w.room(24, 0, 48, 12, "ju")
for r in ((2, 3, 24, 11), (48, 3, 94, 11), (8, 11, 15, 30), (55, 11, 60, 28), (66, 11, 73, 20), (4, 70, 74, 78), (10, 60, 17, 70), (84, 48, 91, 68)):
    w.lane(*r, "ju")
w.room(26, 12, 46, 26, "ju")                                           # clearing
w.room(76, 11, 94, 21, "ju")                                           # plane wreck
w.room(20, 52, 36, 66, "ju")                                           # flooded camp
w.room(74, 68, 96, 86, "ju")
w.room(40, 56, 60, 70, "ju")
for r in ((25, 66, 29, 70), (17, 62, 20, 65), (36, 58, 40, 61), (73, 14, 76, 17), (62, 11, 65, 20)):
    w.door(*r, "ju", h=160)
for r in ((78, 52, 84, 54), (65.5, 60, 67.5, 70), (73.5, 60, 75.5, 70)):
    w.door(*r, "hu", h=136)
w.room(61, 20, 66, 28, "ju")
w.room(61, 37, 66, 46, "ju")
w.room(55, 37, 59, 56, "ju")
# the river bends through the middle
for r in ((0, 38, 40, 48), (40, 28, 50, 48), (50, 28, 96, 37)):
    w.noblock.append(w.room(*r, "ri", L, 64 + 384)) if False else w.room(*r, "ri", L, 64 + 384)
    w.wet(*r[:2], L, *r[2:], L + 26, rgb=(96, 88, 48), amount=170)
w.ramp("south", 8, 30, 15, 38, "ju", L, 0, h=384)
w.ramp("south", 30, 26, 36, 38, "ju", L, 0, h=384)
w.ramp("south", 66, 20, 73, 28, "ju", L, 0, h=384)
w.ramp("south", 82, 21, 88, 28, "ju", L, 0, h=384)
w.ramp("north", 84, 37, 91, 48, "ju", L, 0, h=384)
w.ramp("north", 10, 48, 17, 60, "ju", L, 0, h=384)
w.ramp("north", 24, 48, 30, 52, "ju", L, 0, h=384)
w.ramp("north", 43, 48, 49, 56, "ju", L, 0, h=384)
# jungle island in the bend: nobody looks down the whole river
w.B(43.5, 32.5, L, 46.5, 43, 260, "ju_w", world=True)
# two thickets on the south path
w.B(22.5, 4.8, 0, 24, 11, 260, "ju_w", world=True)
w.B(48, 3, 0, 49.5, 7.6, 260, "ju_w", world=True)
# hanging bridge
w.B(55.4, 28, -10, 58.6, 37, 0, "wood", world="float")
for x in (55.4, 58.5):
    for i in range(6):
        w.B(x, 28 + i * 1.75, 0, x + .1, 28.12 + i * 1.75, 40, "wood", world="float")
    w.B(x, 28, 36, x + .1, 37, 41, "yellow", world="float")
# rope basket: goes to and fro on its own
b = []
bx, by = w.X(63.5), w.Y(26.4)
w.m.box(bx - 90, by - 90, -8, bx + 90, by + 90, 0, {"*": "wood"}, b)
for sx in (-90, 86):
    w.m.box(bx + sx, by - 90, 0, bx + sx + 4, by + 90, 30, {"*": "yellow"}, b)
for sx in (-90, 86):
    for sy in (-90, 86):
        w.m.box(bx + sx, by + sy, 30, bx + sx + 4, by + sy + 4, 150, {"*": "yellow"}, b)
w.m.box(bx - 90, by - 4, 150, bx + 90, by + 4, 156, {"*": "wood"}, b)
for n, y, nxt in (("bk0", 26.4, "bk1"), ("bk1", 38.8, "bk0")):
    w.m.ent("path_corner", targetname=n, target=nxt, origin=(bx, w.Y(y), 74), wait=4)
w.m.ent("func_train", b, target="bk0", speed=110, dmg=0, movesnd=0, stopsnd=0)
w.B(63.45, 24, 160, 63.55, 41, 164, "wood", world="float")
w.paper, w.blockers = "wood", ["hedge", "rock", "logs", "hedge", "shed"]
# the river lodge
w.flat(62, 46, """
########EE##############EE######
#..............................#
#.kkkk......XX.....SSS.........#
#...........XX.................#
#..............................#
####DD#####..........#####DD####
#.........#..........#.........#
#.pppp....#..........#.KKKO.F..#
#.........D..........D.........#
#.........D...tt.tt..D...tt....#
#.pppp....#...tt.tt..#...tt....#
#.........#..........#.........#
###########..........###########
#..............................E
#..............................E
#....>>>>>>>...................E
#....>>>>>>>................P..#
#..............................#
####DD####............####DD####
#........#............#........#
#.b...o..#............#.LLL.dd.#
#.b......D............D.....c..#
#.....s..D....HHH.....D........#
#........#....HHH.....#..$.....#
#........#............#........#
#........#............#........#
#........#............#........#
################################
""", """
################################
#BB....#BB....#..#BB....#BB....#
#BB....#BB....#..#BB....#BB....#
#...CC.#...CC.#..#...CC.#...CC.#
#......#......#..#......#......#
####DD###DD####..####DD###DD####
#..............................#
#..............................#
#..............................#
#...P..........................#
####DD####............####DD####
#........#............#........#
#.SSS....D............D..kkkk..#
#..rrr...D............D........#
#..rrr...#............#........#
#..TT....#..:::::::...#..pppp..#
###########.:::::::...##########
#..............................#
#..............................#
####DD####............####DD####
#........#............#........#
#.dd.dd..D............D.BB..BB.#
#.c..c...D............D.BB..BB.#
#........#............#........#
#.LLLL.R.#............#..CC.CC.#
#........#............#........#
#........#............#........#
###WW###########################
""", radio="Jungle weather: wet. Then wetter. Then frogs.")
w.roof(62, 46, 78, 60, 256, "ry", ways=[("west", 78.05, 54.5, 0, "rope")] if False else [], things=[]) if False else None
for x, y in ((64.4, 57.5), (67.3, 56.5), (72.9, 57.5), (75.5, 56.7)):
    w.hostage(x, y, 128)
w.rescue(25, 1, 47, 5)
w.meta["rotate"] = 33          # the river makes this one a longer walk
w.meta["allowed"] = 4700        # the climbable rock north of the bridge is meant as a lookout
w.marks = {"A": ("watermelon", "LUNCH FLOATED AWAY", (90, 160, 80)), "B": ("cheese", "AIRLINE FOOD", (230, 190, 90))}
w.team("T", 78, 70, 94, 84, yaw=180)
w.team("CT", 26, 6, 46, 11.4, yaw=90)
w.site("A", "FLOODED CAMP", 22, 53, 35, 64, 0, (29, 60), [-5, 12])
w.site("B", "PLANE WRECK", 78, 12, 93, 20.4, 0, (90, 16), [-8, 8])
w.board("A", "south", 34, 70, 150)
w.board("A", "south", 20, 48, 100)
w.board("B", "south", 70 - 6, 28 - 17, 160) if False else w.board("B", "north", 84, 3, 150)
w.board("B", "west", 60, 16, 150)
m = w.m
# the wreck: a fuselage to walk through, a wing as a ramp, the tail far away
fx0, fy = 79, 15.6
for i in range(5):
    a, c = w.X(fx0 + i * 1.7), w.X(fx0 + 1.7 + i * 1.7)
    if i != 2:
        m.box(a, w.Y(fy) - 84, 0, c, w.Y(fy) - 74, 90, {"*": "white", **NB})
    if i != 3:
        m.box(a, w.Y(fy) + 74, 0, c, w.Y(fy) + 84, 90, {"*": "white", **NB})
    m.prism("x", [(w.Y(fy) - 84, 90), (w.Y(fy) + 84, 90), (w.Y(fy) + 46, 128), (w.Y(fy) - 46, 128)], a, c, {"*": "white" if i % 2 else "blue"})
w.m.hull([(w.X(82.6), w.Y(17), 60), (w.X(84.6), w.Y(17), 60), (w.X(83.6), w.Y(20.6), 0), (w.X(84.8), w.Y(20.6), 0), (w.X(82.6), w.Y(17), 72), (w.X(84.6), w.Y(17), 72)], "white")
m.prism("y", [(w.X(70), L), (w.X(74), L), (w.X(74.6), L + 210), (w.X(73.4), L + 210)], w.Y(33), w.Y(33) + 14, {"*": "blue"})
# the camp: tents and wet planks
w.put(("tent", 23, 55), ("tent", 32, 63, 1), ("boat", 33.4, 55), ("boat", 20, 43), ("boat", 60, 32, 1), ("boat", 90, 34), ("tent", 29, 4), ("truck", 42, 8), ("case", 27, 63), ("drums", 24, 60), ("tent", 80, 72), ("tent", 90, 80), ("silo", 77, 83), ("bigrock", 36, 16), ("bigrock", 44, 64), ("logs", 56, 66), ("mossrock", 42, 60), ("tower", 30, 18), ("bigrock", 63.5, 43.6))
w.put(("bigrock", 8, 43), ("mossrock", 28, 41), ("logs", 38, 45), ("mossrock", 78, 31), ("logs", 66, 33.6), ("bigrock", 93, 30), ("logs", 14, 40), z=L)
w.cover((40, 22), (28, 23), (50, 60), (57, 58), (53, 66), (46, 58), (77, 19), (92, 18.6), (87, 75), (84, 81), (32, 8))
# big trees with buttress roots and hanging creepers
rnd = random.Random(5)
for x, y in ((38.6, 20), (33, 14.4), (43.6, 14), (24, 63), (33, 60), (52, 63), (44.6, 67.4), (58, 61), (91.4, 76), (83, 84), (76, 78), (46, 3), (26, 3), (10, 4.4), (17, 9.6), (52, 4.4), (9.2, 17), (13.8, 23), (8, 71.4), (34, 76.6), (48, 71.4), (56, 76.6), (68, 71.4), (85.2, 52), (89.8, 58), (29, 24.6), (44.6, 24.6)):
    X, Y, r = w.X(x), w.Y(y), rnd.randint(24, 34)
    w.solid_spots.append((X - r - 14, Y - r - 14, X + r + 14, Y + r + 14, 0))
    m.cyl("z", X, Y, r, 0, 330, {**NB, "top": "NULL", "*": w.art("bark")}, 7, r - 8)
    for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        m.hull([(X + a * (r - 4) - c * 5, Y + c * (r - 4) - a * 5, 0), (X + a * (r - 4) + c * 5, Y + c * (r - 4) + a * 5, 0), (X + a * (r + 44), Y + c * (r + 44), 0), (X + a * (r - 6), Y + c * (r - 6), 80)], w.art("bark"))
    m.cyl("z", X, Y, 176, 300, 380, {"*": "leaf", "top": "NULL"}, 6, 90)
    vines = []
    for i in range(3):
        a = rnd.uniform(0, 6.28)
        vx, vy = X + 96 * math.cos(a), Y + 96 * math.sin(a)
        m.box(vx - 2, vy - 2, rnd.randint(90, 190), vx + 2, vy + 2, 306, {"*": "leaf"}, vines)
    m.ent("func_illusionary", vines, skin=-1)
for x, y in ((12, 26), (70, 14), (87, 62), (14, 74), (40, 73), (62, 75), (20, 6), (54, 7), (13, 66)):
    w.palm(x + 1.6, y, 0, 210)
w.rope("east", 26, 14, 0, 0 + 200) if False else None
w.rope("north", 38, 28 + 0, L, 6) if False else None
w.climb("west", 82, 34, L, 4) if False else None
w.rope("north", 63.5, 28, L, 6)
w.rope("south", 63.5, 37, L, 6)
w.rope("south", 20, 48 - 0, L, 4) if False else None
w.button("east", 48, 2 - 0, 56, "monkeys", 12, ("DO NOT", "FEED"), bg=(60, 100, 50)) if False else w.button("south", 74.6, 11, 56, "monkeys", 12, ("DO NOT", "FEED"), bg=(60, 100, 50))
w.noise_at("monkeys", "howler", 87, 60, 150, LARGE)
w.say("monkeys", "Howler monkeys in the northeast. Somebody woke them up. You.")
w.trip("flock1", 30, 70, 33, 78, 0, "parrots", wait=9)
w.trip("flock2", 82, 22, 88, 26, L, "parrots", wait=9)
w.trip("flock3", 55, 40, 59, 44, 0, "parrots", wait=9)
w.sign("south", 20, 11, 150, ["AMAZON", "IT BITES. ALL OF IT"], bg=(70, 100, 50), fg=(250, 244, 210), w=192, h=96)
w.sign("south", 58 - 6, 11 + 0, 130, ["x"]) if False else w.sign("west", 66, 24, 150, ["ROPE BASKET", "ARMS INSIDE"], bg=(120, 88, 56), fg=(250, 244, 210))
w.sign("south", 64, 70 + 8, 150, ["RIVER LODGE", "MOSQUITOES INCLUDED"], bg=(120, 88, 56), fg=(250, 244, 210))
for n, q in {"west path": (11, 20, 0), "river west": (8, 45, L), "river bend": (48, 45, L), "river east": (76, 34, L), "bridge": (57, 33, 0), "north path": (20, 74, 0), "wood": (48, 63, 0), "clearing": (32, 20, 0), "south path": (74, 7, 0), "basket": (63.5, 22, 0), "lodge steps": (63.5, 44.6, 0)}.items():
    w.place(n, *q)
# ---------------------------------------------------------------- wildlife, all synthesised
import synth as sy
np = sy.np


def chirp(f0, f1, sec, curve=1.0):
    e = sy.t(sec) / sec
    return sy.fade(sy.tone(f0 + (f1 - f0) * e ** curve, sec), .01, min(.05, sec / 3))


def crickets(sec=8):
    e = sy.t(sec)
    a = sy.tone(4300, sec) * (np.sin(2 * np.pi * 27 * e) > .1) * (np.sin(2 * np.pi * e / 2) > -.55)
    c = sy.tone(5200, sec) * (np.sin(2 * np.pi * 19 * e) > .3) * (np.sin(2 * np.pi * e / 1.6 + 1) > 0)
    return a * .34 + c * .22 + sy.noise(sec, .5) * .06 + sy.noise(sec, .03) * .1


def frogs(sec=11):
    def croak(f, n):
        return sum(sy.at(.12 * n + .1, (i * .11, sy.fade(sy.tone(f * (1 + .1 * np.sin(np.pi * sy.t(.08) / .08)), .08, "saw") * .6, .01, .03))) for i in range(n))
    return sy.at(sec, (.3, croak(180, 6)), (2.1, croak(240, 4)), (3.2, croak(170, 7)), (5.6, croak(300, 3) * .7), (6.6, croak(180, 5)), (8.9, croak(230, 6) * .8)) + sy.noise(sec, .05) * .03


def birds(sec, seed):
    r = random.Random(seed)
    parts = []
    s = .4
    while s < sec - 1.6:
        kind = r.randrange(4)
        if kind == 0:
            parts += [(s + i * .16, chirp(2600 + 300 * i, 3500, .11) * .5) for i in range(r.randint(3, 5))]
        elif kind == 1:
            parts.append((s, chirp(1900, 900, .5, .6) * .6))
            parts.append((s + .6, chirp(900, 2100, .35) * .6))
        elif kind == 2:
            e = sy.t(.8)
            parts.append((s, sy.fade(sy.tone(2300 + 420 * np.sin(2 * np.pi * 14 * e), .8), .05, .2) * .45))
        else:
            parts += [(s + i * .3, chirp(1250, 1050, .2) * .7) for i in range(2)]
        s += r.uniform(1.2, 2.6)
    return sy.at(sec, *parts) + sy.noise(sec, .04) * .02


def howler(sec=3.2):
    e = sy.t(sec)
    f = 150 + 90 * np.sin(np.pi * e / sec) + 14 * np.sin(2 * np.pi * 6 * e)
    return sy.fade((sy.tone(f, sec, "saw") * .5 + sy.noise(sec, .12) * .7) * (.6 + .4 * np.sin(2 * np.pi * 3.2 * e)), .3, .7)


def parrots():
    out = [(i * .17, sy.fade(sy.tone(1500 + 700 * np.abs(np.sin(2 * np.pi * 9 * sy.t(.15))) + 90 * i, .15, "saw") * .5, .01, .05)) for i in range(5)]
    flap = [(.1 * i, sy.noise(.07, .5) * sy.decay(.07, 40) * .7) for i in range(14)]
    return sy.at(1.7, *out, *flap)


def river(sec=9):
    e = sy.t(sec)
    return sy.noise(sec, .22) * (.7 + .3 * np.sin(2 * np.pi * e / 3)) + sy.noise(sec, .05) * .8


w.sounds = {"crickets": (crickets(), True), "frogs": (frogs(), True), "birds1": (birds(13, 1), True), "birds2": (birds(17, 2), True), "river": (river(), True), "howler": (howler(), False), "parrots": (parrots(), False),
            "monkey": (sy.at(23, (3, howler() * .8), (14.5, howler() * .6)) + sy.noise(23, .04) * .01, True)}
w.hum("crickets", 48, 60, 200, EVERYWHERE, 2)
for x, y, z in ((3, 45.5, L + 60), (48.4, 40, L + 60), (82.5, 34.5, L + 60)):
    w.hum("river", x, y, z, MEDIUM, 4)
for x, y, z in ((22, 58, 60), (90, 32, L + 60), (34, 42, L + 60)):
    w.hum("frogs", x, y, z, MEDIUM, 6)
for x, y in ((36, 18), (9.4, 13), (52, 64), (86, 58)):
    w.hum("birds1", x, y, 260, LARGE, 6)
for x, y in ((70, 8), (24, 73), (84, 78), (57, 48)):
    w.hum("birds2", x, y, 260, LARGE, 6)
w.hum("monkey", 88, 64, 260, LARGE, 7)
w.hum("monkey", 6, 72, 260, LARGE, 6)
w.finish()
