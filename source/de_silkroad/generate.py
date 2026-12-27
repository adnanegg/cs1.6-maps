"""de_silkroad: caravans, an oasis, an inn with a courtyard. Everything is far, and nothing is straight."""
from big import *

k = {"sd": (("rock", (222, 180, 122)), ("flat", (226, 192, 138), 16), "sky"), "tw": (("brick", (206, 156, 104), (160, 116, 76)), ("pave", (196, 164, 122)), "sky"), "in": (("wall", (216, 176, 126), (140, 50, 56), (40, 90, 110)), ("tile", (180, 120, 84), (60, 100, 110)), (120, 80, 54)),
     "ry": (("brick", (206, 156, 104), (160, 116, 76)), ("flat", (216, 178, 124), 12), "sky")}
w = Big("de_silkroad", "The Silk Road", """
Terrorists: the inn courtyard (A) or the spice bazaar (B). Four merchants wait in your trading house.
Counter-Terrorists: stop the bomb, or lead the merchants to the oasis.
Warning: if the time runs out, the bombsites are safe and the Counter-Terrorists win.
""", (96, 78), k, sky="desert", frames="arch", kit=("carpets", "pots", "sacks", "cart", "tent", "hay", "cask"), sun=(255, 216, 160, 64), angle=30, crate_rgb=(170, 124, 72), pal={"cloth": (160, 44, 60), "leaf": (96, 140, 60)}, longest=4400)
w.room(0, 0, 18, 20, "sd")
w.room(78, 58, 96, 78, "sd")
w.room(36, 30, 60, 50, "tw")
for r in ((30, 38, 36, 42), (60, 38, 66, 42), (46, 50, 50, 56), (44, 24, 48, 30), (64, 11, 68, 14), (78, 20, 82, 24), (70, 30, 74, 36), (50, 17, 58, 20), (70, 43, 73, 46), (80, 50, 82, 53), (66, 60, 69, 64), (24, 12, 27, 36), (20, 43, 23, 66)):
    w.door(*r, "in", h=144)
for r in ((18, 4, 50, 12), (42, 12, 50, 24), (50, 4, 90, 11), (82, 11, 90, 58), (4, 20, 12, 66), (4, 66, 40, 74), (56, 64, 78, 72)):
    w.lane(*r, "sd")
for r in ((12, 36, 30, 43), (40, 56, 56, 74), (66, 36, 82, 43)):
    w.lane(*r, "tw")
w.room(58, 14, 78, 30, "in", 0, 224)
w.room(26, 46, 34, 62, "sd")
w.door(34, 56, 40, 59, "in", h=144)
w.door(28, 43, 31, 46, "in", h=144)
w.sewer((38, 26, 40, 34), (40, 26, 62, 28), z=-192)
w.shaft(39, 33, -192, 0, "south")
w.shaft(61, 27, -192, 0, "west")
w.paper, w.blockers, w.kiosks = "warm", ["ruin", "rock", "kiosk", "hay", "crates"], [["DATES", "NOT THAT KIND"], ["CAMEL PARKING", "NO SPITTING"], ["CARPETS", "GROUNDED"]]
# the trading house
w.flat(62, 46, """
########EE##########################
#.......................P..........#
#.pppp..pppp...............HHHH....#
#..........................HHHH....#
####DD######....############DD######
#.........#.....#.......#..........#
#.dd.LLL..D.....D.kkkk..D..........#
#.c.......D.....D.......D...tt.tt..#
#.........#.....#..XX...#...tt.tt..#
#..$......#.....#..XX...#..........#
####DD#####.....####DD###..KKKOF...#
#.........................##########
#..>>>>>>>.........................#
#..>>>>>>>.........................#
#..................................#
#####DD######...######DD######DD####
#..........##...#.........#........#
#.SSS..SSS.D....D.b..b..o.#.X..XX..#
#..rrrrr...D....D.b..b....D....XX..#
#..rrrrr...##...#......s..D........#
#..........##...#.........#.XX.....#
####DD#######...######DD######DD####
#..................................#
#......P.....................P.....#
#..................................#
#..HHH.....................VV......#
#..................................#
##############EEEEEEEE##############
""", """
####################################
#BB..CC..#BB..CC..#BB..CC..#BB..CC.#
#BB......#BB......#BB......#BB.....#
#........#........#........#.......#
####DD######DD#######DD#######DD####
#..................................#
#..................................#
###DD######.....#######DD######DD###
#.........#.....#.............#....#
#.LLLLL...D.....D..SSS..SSS...#.b..#
#.........D.....D...rrrrrr....D.b..#
#..dd.....#.....#...rrrrrr....D....#
#..c......#.....#......TT.....#..o.#
###DD##:::::::..####DD##############
#......:::::::.....................#
#..................................#
#####DD######...######DD######DD####
#..........##...#.........#........#
#.kkk......D....D..KKKOF..#.BB..l..#
#..........D....D.........D.BB.....#
#......G.G.##...#..tt..R..D........#
#..........##...#..tt.....#...CC...#
####DD#######...######DD######DD####
#..................................#
#...P..........................P...#
#..................................#
#..................................#
####################################
""", radio="Caravan news: one camel left, two arrived.")
w.roof(62, 46, 80, 60, 256, "ry", ways=[("west", 80.05, 49, 0)], hatch=(70, 53, "north") if False else None, gaps=[("south", 69, 72)], lip=42, things=[("laundry", 67, 52), ("chimney", 77, 57), ("hut", 73, 50), ("seat", 65, 57), ("laundry", 74, 55, 1)], name="trading roof") if False else None
for x, y in ((63.8, 58.3), (68.3, 57.7), (72.8, 57.6), (77.5, 57.3)):
    w.hostage(x, y, 128)
w.rescue(1, 1, 12, 8)
w.meta["allowed"] = 5100
w.marks = {"A": ("teapot", "FREE REFILLS", (70, 130, 130)), "B": ("banana", "SPICY. NOT RIPE", (230, 170, 50))}
w.team("T", 80, 66, 95, 77, yaw=270)
w.team("CT", 1, 9.6, 16, 18, yaw=0)
w.site("A", "INN", 41, 33, 55, 46, 0, (45, 42), [-7, 8])
w.site("B", "BAZAAR", 60, 16, 76, 28, 0, (70, 24), [-9, 7])
w.board("A", "west", 30, 42.8 - 6, 0) if False else w.board("A", "north", 42, 56, 170)
w.board("A", "south", 38, 12, 170)
w.board("B", "south", 60, 11, 170)
w.board("B", "west", 90, 30, 170) if False else w.board("B", "east", 82, 27, 170)
# the inn: arcades on two sides, a gallery on top, stairs, a well
for x in (40, 44, 48, 52, 56):
    w.pillar(x, 33, 0, 150, 18, "tw_w", 6)
    w.pillar(x, 47, 0, 150, 18, "tw_w", 6)
w.B(36, 30, 150, 60, 33.3, 166, "tw_w", world="float", top="tw_f")
w.B(36, 46.7, 150, 60, 50, 166, "tw_w", world="float", top="tw_f")
w.B(36, 33.3, 150, 39, 37, 166, "tw_w", world="float", top="tw_f")
w.ramp("south", 36, 37, 39, 45, "tw", 0, 166, room=False, steps=False) if False else None
w.ramp("north", 57, 34, 60, 46.7, "tw", 0, 166, room=False)
w.climb("north", 38, 33.35, 0, 172)
w.rope("south", 50, 46.65, 0, 172)
for x0, x1 in ((39.5, 47), (50, 57)):
    w.B(x0, 33.2, 166, x1, 33.3, 200, "tw_w", world="float")
w.B(37, 46.7, 166, 48.6, 46.8, 200, "tw_w", world="float")
X, Y = w.X(50), w.Y(38)
w.m.cyl("z", X, Y, 60, 0, 36, {**NB, "*": "stone"}, 10)
w.m.cyl("z", X, Y, 46, 36, 38, {"*": "blue"}, 10, to=w.m.small)
# the oasis
w.m.cyl("z", w.X(6.5), w.Y(4.6) + 0, 0 + 1, 0, 2, {"*": "blue"}, 5, to=w.m.small)
for x, y in ((14, 3), (17, 19), (16, 9), (13.6, 13.6), (84, 74), (93, 62), (30, 72), (8, 30), (86, 20), (30, 58), (44, 70)):
    w.palm(x, y)
# stalls of the bazaar
for x, y, c in ((60, 17, "red"), (64.6, 21, "yellow"), (61, 25.4, "green"), (72.4, 17, "blue"), (74, 26, "orange"), (66, 27, "cloth")):
    w.B(x, y, 0, x + 2.6, y + 1.4, 40, "wood")
    w.B(x - .2, y - .3, 112, x + 2.8, y + 1.7, 116, c, world="float")
    for a in (x - .1, x + 2.6):
        w.B(a, y - .2, 0, a + .1, y - .1, 112, "wood", world="float")
    for i in range(4):
        w.m.cyl("z", w.X(x + .4 + i * .6), w.Y(y + .7), 17, 40, 58, {**NB, "*": ("orange", "red", "yellow", "green")[(i + int(x)) % 4]}, 6, 2, to=w.m.small)
for x, y in ((63, 18.6), (70, 19), (63.6, 24), (72, 27)):
    w.pillar(x, y, 0, 224, 20, "in_w", 4)
w.put(("ruin", 30, 50), ("cart", 34, 6), ("tent", 84, 62), ("tent", 79.6, 76), ("hay", 38, 48), ("cart", 54, 31.6), ("bigrock", 8, 48), ("bigrock", 60, 68), ("tent", 9, 16), ("ruin", 86, 34), ("carpets", 42, 36))
w.cover((38, 40), (48, 45), (54, 42), (70, 40), (18, 38), (44, 62), (52, 70), (24, 70), (86, 46), (46, 18), (88, 66), (33, 60))
w.button("west", 36, 45, 56, "bells", 15, ("CAMEL", "BELL"), bg=(140, 50, 56)) if False else w.button("north", 40.6, 30, 56, "bells", 15, ("CAMEL", "BELL"), bg=(140, 50, 56))
w.noise_at("bells", "camel", 86, 30, 120, EVERYWHERE)
w.say("bells", "A caravan arrives from the east. It is always the east.")
w.sign("south", 30, 12, 180, ["SILK ROAD", "6000 KM TO LUNCH"], bg=(140, 50, 56), fg=(255, 236, 200), w=192, h=96)
w.sign("north", 52, 4, 170, ["TOLL", "ONE GRENADE"], bg=(40, 90, 110), fg=(255, 236, 200))
for n, q in {"south road": (60, 7), "west road": (8, 54), "north road": (22, 70), "goat yard": (31, 52), "potters lane": (20, 40), "east road": (86, 40), "caravan square": (48, 66), "inn gallery": (54, 48.4, 166), "clay tunnel": (25.5, 24)}.items():
    w.place(n, *q)
bell = fx.bell(1300, .5)
import synth as sy
w.sounds = {"camel": (sum(sy.at(4, (s, bell)) for s in (0, .5, .9, 1.5, 2, 2.6, 3)), False), "wind": (sy.noise(8, .05) * (.7 + .3 * sy.np.sin(2 * sy.np.pi * sy.t(8) / 4)), True)}
w.hum("wind", 48, 40, 300, EVERYWHERE, 2)
w.finish()
