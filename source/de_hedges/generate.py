"""de_hedges: palace garden maze. Some hedges are only leaves: walk straight through them."""
import random
from big import *

k = {"he": (("hedge", (58, 104, 48)), ("flat", (206, 190, 158), 14), "sky"), "la": (("hedge", (74, 118, 52)), ("flat", (104, 140, 66), 20), "sky"), "pa": (("wall", (236, 222, 190), (170, 130, 80), (120, 150, 170)), ("tile", (224, 214, 196), (150, 160, 170)), "sky"),
     "gl": (("wall", (190, 220, 214), (70, 110, 90), (240, 250, 250)), ("tile", (206, 200, 180), (110, 140, 110)), (150, 190, 190)), "sn": (("hedge", (58, 104, 48)), ("flat", (150, 150, 100), 16), (40, 70, 36))}
w = Big("de_hedges", "The Hedges", """
Terrorists: the fountain court (west) or the glass house (east).
Counter-Terrorists: you live in the palace. You still get lost here.
Look for hedges with a few red flowers on the ground in front of them. They are not walls.
""", (76, 76), k, sky="green", sun=(255, 246, 214, 116), amb=(170, 204, 240, 70), angle=130, frames="white", kit=("planter", "bush", "planter", "column", "bush"), pal={"leaf": (70, 124, 52), "stone": (214, 206, 190)}, skyrgb=(164, 204, 236))
P, A = 11, 4.6
rnd = random.Random(26)
nodes = [(i, j) for i in range(7) for j in range(6)]
big = {"fountain": (0, 2, 2, 2), "glass": (4, 1, 3, 2)}           # node ranges taken by the two sites
solid = {(i, j) for x, y, a, b in big.values() for i in range(x, x + a) for j in range(y, y + b)}


def xy(i, j):
    return 2 + i * P, 8 + j * P


links, seen, todo = set(), {(3, 0)}, [(3, 0)]
while todo:                                                       # depth first maze
    i, j = todo[-1]
    ways = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + b) in nodes and (i + a, j + b) not in seen and (i + a, j + b) not in solid]
    if not ways:
        todo.pop()
        continue
    n = rnd.choice(ways)
    links.add(frozenset(((i, j), n)))
    seen.add(n)
    todo.append(n)
spare = [frozenset((a, b)) for a in nodes for b in nodes if a < b and abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 and a not in solid and b not in solid and frozenset((a, b)) not in links]
rnd.shuffle(spare)
links |= set(spare[:9])
secret = spare[9:15]
for i, j in nodes:
    if (i, j) not in solid:
        x, y = xy(i, j)
        w.room(x, y, x + A + (i + j) % 2, y + A + (i * 2 + j) % 2, "he")
flowers = []
for e in list(links) + secret:
    (i, j), (u, v) = sorted(e)
    x, y = xy(i, j)
    o = (i * 3 + j * 5) % 3 * .5
    hidden = e in secret
    if v == j:
        r = (x + A + (i + j) % 2, y + .4 + o, x + P, y + .4 + o + (2.2 if hidden else 3))
    else:
        r = (x + .4 + o, y + A + (i * 2 + j) % 2, x + .4 + o + (2.2 if hidden else 3), y + P)
    if hidden:
        w.door(*r, "sn", h=144)
        flowers.append((r, v == j))
    else:
        w.room(*r, "he")
for r, east in flowers:                                            # leaf curtains that nobody can bump into
    for end in (0, 1):
        q = ((r[0] + .05, r[1], r[0] + .3, r[3]) if not end else (r[2] - .3, r[1], r[2] - .05, r[3])) if east else ((r[0], r[1] + .05, r[2], r[1] + .3) if not end else (r[0], r[3] - .3, r[2], r[3] - .05))
        w.m.ent("func_illusionary", w.solids(q[0], q[1], 0, q[2], q[3], 144, "he_w"), rendermode=0)
        fx0, fy0 = ((r[0] - .5) if not end else (r[2] + .3), r[1] + .3) if east else (r[0] + .3, (r[1] - .5) if not end else (r[3] + .3))
        w.B(fx0, fy0, 0, fx0 + .2, fy0 + .2, 8, "red")
        w.B(fx0 + (0 if east else .9), fy0 + (.9 if east else 0), 0, fx0 + (0 if east else .9) + .2, fy0 + (.9 if east else 0) + .2, 8, "red")
# sites
fx0, fy0 = xy(0, 2)
w.room(fx0, fy0, fx0 + 17, fy0 + 17, "la")
gx0, gy0 = xy(4, 1)
w.room(gx0, gy0, gx0 + 27, gy0 + 16, "gl", 0, 288)
for r in ((fx0 + 17, fy0 + 3, fx0 + 22, fy0 + 6), (fx0 + 4, fy0 + 17, fx0 + 7, fy0 + 22), (fx0 + 12, fy0 + 17, fx0 + 15, fy0 + 22), (fx0 + 1, fy0 - 7, fx0 + 4, fy0), (fx0 + 17, fy0 + 12, fx0 + 22, fy0 + 15)):
    w.room(*r, "he")
for r in ((gx0 - 7, gy0 + 1, gx0, gy0 + 4), (gx0 + 1, gy0 - 7, gx0 + 4, gy0), (gx0 + 23.4, gy0 - 7, gx0 + 26, gy0), (gx0 + 12, gy0 + 16, gx0 + 15, gy0 + 22), (gx0 + 23, gy0 + 16, gx0 + 26, gy0 + 22)):
    w.door(*r, "gl", h=144)
# palace and gate house
w.room(20, 72, 56, 82, "pa")
for x in (3, 25, 47, 69):
    w.door(x, 67 if x in (25, 47) else 67, x + 3, 72, "pa", h=160)
w.lane(0, 72, 20, 78, "pa")
w.lane(56, 72, 76, 78, "pa")
w.room(28, -4, 46, 4, "pa")
w.lane(0, -2, 28, 4, "pa")
w.lane(46, -2, 74, 4, "pa")
for x in (3, 25, 36, 58, 69):
    w.door(x, 4, x + 3, 8, "pa", h=160)
w.meta["allowed"] = 4000
w.marks = {"A": ("watermelon", "PICNIC. NO ENTRY", (200, 60, 60)), "B": ("cactus", "DO NOT WATER", (90, 160, 90))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)

w.paper, w.blockers = "warm", ["hedge", "shed"]
w.flat(51, 13, """
#########EE##############EE#######
#.kkkk......#KKKO..F#.pppp..pppp.#
#...........#.......#............#
#...........D..tt...D............#
#..G.G......D..tt...D...XX.......#
####DD#########DD########DD#######
#................................#
#...>>>>>>>..........P...........#
#...>>>>>>>......................#
#................................#
######DD#######...#######DD#######
#.SSS......TT.#...#.b...o.s...MM.#
#.............D...D.b............#
#.............D...D..............#
##################################
""", """
####NNN########NNN#######NNN######
#BB...CC.#BB...CC.#.dd...LLLLLL..#
#BB......#BB......#.c............#
#........#........D..............#
#...l....#....l...D......$.......#
####DD######DD###########DD#######
#................................#
#...:::::::...............P......#
#...:::::::......................#
#................................#
######DD#######...#######DD#######
#.b..o.s......#...#...SSS........#
#.b...........D...D......TT......#
#.............D...D..............#
##################################
""", radio="Hedge number 9 is not a hedge. You did not hear that here.")
w.team("T", 30, -3, 44, 3, yaw=90)
w.team("CT", 30, 73.4, 46, 81, yaw=270)
w.site("A", "FOUNTAIN", fx0, fy0, fx0 + 17, fy0 + 17, 0, (fx0 + 13, fy0 + 9), [-3, 9])
w.site("B", "GLASS HOUSE", gx0, gy0, gx0 + 27, gy0 + 16, 0, (gx0 + 14, gy0 + 9), [-9, 6])
w.board("A", "east", fx0, fy0 + 8, 150)
w.board("A", "south", 14, 78, 170)
w.board("B", "south", gx0 + 9, gy0 + 16, 170)
w.board("B", "south", 64, 78, 170)
w.basin(w.X(fx0 + 7), w.Y(fy0 + 9), 120, 140, 0, 30, 24, "stone", w.add("!water", liquid((70, 150, 190)), 2), n=10, wave=1)
w.m.cyl("z", w.X(fx0 + 7), w.Y(fy0 + 9), 30, 0, 90, {**NB, "*": "stone"}, 8, 18)
w.m.cyl("z", w.X(fx0 + 7), w.Y(fy0 + 9), 20, 90, 110, {"*": "stone"}, 8, 60)
for i in range(6):
    x, y = gx0 + 5 + (i % 3) * 8, gy0 + 4 + (i // 3) * 7.6
    w.B(x, y, 0, x + 3, y + 1.4, 36, "wood")
    w.B(x + .1, y + .1, 36, x + 2.9, y + 1.3, 70, "leaf")
for x in (gx0 + 9, gx0 + 18):
    w.pillar(x, gy0 + 8, 0, 288, 16, "white", 6)
w.palm(gx0 + 2.4, gy0 + 13)
w.palm(gx0 + 25, gy0 + 7)
for i, j in nodes:
    if (i, j) not in solid and (i * 7 + j * 3) % 4 != 1:
        x, y = xy(i, j)
        w.cover((x + 1.2, y + A - 1.1) if (i + j) % 2 else (x + A - 1, y + 1.1))
w.cover((fx0 + 2, fy0 + 2), (fx0 + 15, fy0 + 15), (fx0 + 2, fy0 + 15), (fx0 + 14, fy0 + 2), (22, 80), (54, 80), (22, 74))
w.sign("south", 38, 4 + 78, 170, ["PALACE", "SHOES ARE WATCHED"], bg=(170, 130, 80), fg=(255, 250, 230))
w.sign("north", 34, -4, 170, ["MAZE", "1 HOUR FREE EXIT"], bg=(170, 130, 80), fg=(255, 250, 230))
w.button("north", 41, -4, 56, "gardener", 8, ("CALL", "GARDENER"), bg=(70, 110, 60), tex="green")
w.noise_at("gardener", "snip", 41, 0, 80, EVERYWHERE)
w.say("gardener", "GARDENER: Take the third left. Or cut your own.")
for n, q in {"palace west": (10, 75), "palace east": (64, 75), "gate west": (12, 1), "gate east": (62, 1), "middle": (xy(3, 3)[0] + 2, xy(3, 3)[1] + 2.4)}.items():
    w.place(n, *q)
w.sounds = {"snip": (synth.at(1.3, *((.22 * i, synth.noise(.09, .9) * synth.decay(.09, 30)) for i in range(5))), False)}
w.finish()
