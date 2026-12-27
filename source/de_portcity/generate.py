"""de_portcity: a harbour town. Containers, a fish hall, a ferry that never leaves, and hostages in the sailors' home."""
from big import *

k = {"qu": (("brick", (150, 140, 130), (100, 94, 90)), ("pave", (150, 150, 148), (100, 100, 100)), "sky"), "se": (("brick", (90, 100, 104), (60, 70, 74)), ("flat", (70, 90, 90)), "sky"), "to": (("wall", (226, 206, 160), (70, 130, 150), (240, 240, 230)), ("pave", (138, 126, 118)), "sky"),
     "ma": (("wall", (210, 226, 226), (50, 110, 130)), ("tile", (196, 206, 208), (90, 130, 150)), (150, 160, 164)), "in": (("wall", (222, 206, 176), (70, 130, 150)), ("plank", (130, 96, 66)), (150, 130, 106)), "ry": (("wall", (222, 206, 176), (190, 90, 60)), ("tile", (190, 100, 74), (170, 86, 62)), "sky")}
w = Big("de_portcity", "Port City", """
Terrorists: the ferry deck (A) or the fish hall (B). Four sailors are locked in the sailors' home.
Counter-Terrorists: stop the bomb, or walk the sailors to the pier.
Warning: if the time runs out, the bombsites are safe and the Counter-Terrorists win.
Fell in the water? There are four ladders and a rope.
""", (96, 88), k, sky="city", frames="timber", kit=("spool", "cask", "longbox", "drums", "bigcrate", "pipes", "bagpile"), sun=(255, 236, 206, 110), crate_rgb=(146, 110, 74), pal={"cloth": (60, 110, 150)}, longest=4500)
D = -160
w.noblock.append(w.room(16, 0, 62, 18, "se", D, 160 + 384))
w.room(64, 2, 84, 18, "qu")
w.lane(0, 18, 96, 28, "qu")
w.room(66, 28, 96, 56, "qu")
for r in ((0, 28, 8, 80), (8, 50, 60, 57), (26, 28, 33, 50), (50, 28, 57, 50), (0, 80, 96, 88), (84, 56, 92, 80), (44, 57, 51, 80)):
    w.lane(*r, "to")
w.room(34, 30, 49, 48, "ma", 0, 240)
w.room(10, 31, 24, 47, "to")
for r in ((33, 36, 34, 40), (49, 42, 50, 45), (39, 28, 42, 30), (43, 48, 46, 50), (57, 38, 66, 42), (60, 50, 66, 54), (8, 38, 10, 42), (24, 34, 26, 38), (20, 57, 23, 60), (24, 74, 27, 80), (34, 66, 44, 69)):
    w.door(*r, "in", h=136)
w.sewer((31, 22, 33, 54), (33, 52, 48, 54), z=-192)
w.shaft(32, 23, -192, 0, "north")
w.shaft(47, 53, -192, 0, "west")
# the ferry: deck at 40, wheelhouse, two gangways
w.wet(16, 0, D, 62, 18, D + 70, rgb=(50, 96, 110))
w.B(26, 3, D, 54, 14, 40, "blue", top="deckf") if "deckf" in w.tex else w.B(26, 3, D, 54, 14, 40, "blue", top=w.art("ply"))
w.m.prism("z", [(w.X(54), w.Y(3)), (w.X(54), w.Y(14)), (w.X(60), w.Y(8.5))], D, 40, {"*": "blue", "top": w.art("ply")}) if False else None
for x in (31, 46):
    w.ramp("south", x, 14, x + 3.4, 18, "qu", 0, 40, room=False)
    w.B(x, 14, -14, x + 3.4, 18, 0, "metal", world="float")
for a, b in ((26, 31), (34.4, 46), (49.4, 54)):
    w.B(a, 13.8, 40, b, 14, 78, "white")
for q in ((26, 3, 54, 3.2), (26, 3.2, 26.2, 13.8), (53.8, 3.2, 54, 13.8)):
    w.B(q[0], q[1], 40, q[2], q[3], 78, "white")
w.B(28, 5, 40, 34, 11, 180, "white", world=True)
w.B(29, 6, 180, 33, 10, 270, "white", world=True)
w.B(46, 7, 40, 49, 10, 150, "red", world=True)
w.climb("west", 16.05 + 0, 9, D, 0) if False else None
w.climb("south", 22, 18, D, 6)
w.climb("south", 42, 18, D, 6)
w.climb("south", 58, 18, D, 6)
w.climb("west", 62, 9, D, 6) if False else None
w.rope("west", 26, 8, D, 46)
w.climb("east", 54, 11.4, D, 46)
w.paper = "warm"
w.blockers, w.kiosks = ["conts", "kiosk", "crates", "bus", "silo"], [["FISH", "STILL ANGRY"], ["TICKETS", "FERRY: NEVER"], ["ROPES", "2 KNOTS PER HOUR"], ["TEA", "HOT, SALTY"]]
# the sailors' home
w.flat(14, 60, """
####################EEEEEE##############
#.......#........#.........#...........#
#.MM.MM.#.b.b.o..#.........#..XX...XX..#
#.......D.b.b....D.........D..XX.......#
#.......D........D...tt.c..D......XXX..#
#.......#...s.s..#...tt....#......XXX..#
####DD######DD######.....#####DD########
#......................................#
#......................................#
#...................................P..#
####DD####.....##########DD####DD#######
#........#.....#........#..............#
#.dd..$..#.....#.SSS.SSSD....tt...tt...E
#.c......D.....D........#....tt...tt...E
#........D.....D..rrrr..#..............E
#.LLL.LL.#.....#..rrrr..#....tt...tt...E
#........#.....#........#....tt...tt...E
####DD####.....####DD####..............E
#..............#...TT...#..............#
#...>>>>>>>....D........D...KKKKKOFF...#
#...>>>>>>>....#........#..............#
#..............##############DD#########
#..............D.......................#
#..............D.......................#
#..............#..AAAAAA...............#
#..............#................VV.....#
#..............#.......................#
#############EEEEEE#####################
""", """
########################################
#BB....#BB....#BB....#BB....#BB....#BB.#
#BB.CC.#BB.CC.#BB.CC.#BB.CC.#BB.CC.#BB.#
#......#......#......#......#......#...#
###DD#####DD#####DD####DD#####DD#####DD#
#......................................#
#......................................#
#......................................#
####DD####.....##########DD####DD#######
#........#.....#........#..............#
#.b..o.s.#.....#.LLLLLL.D..BB..BB..BB..#
#.b......D.....D........#..BB..BB..BB..#
#........D.....D..tt....#..............#
#.b..o.s.#.....#..tt....#..............#
#.b......#.....#........#..CC..CC..CC..#
####DD####.....####DD####..............#
#...................P...D..............#
#..............#........################
#..............#........D..............#
#...:::::::....D........D.....rrrr.....#
#...:::::::....D..SSSS..#.....rrrr.....#
#..............#..TT....#..SSS....SSS..#
#..............#........#..............#
#..............####DD###########DD######
#......................................#
#...P......R.......................P...#
#......................................#
########################################
""", radio="Harbour radio: the ferry is late. 31 years late.")
w.roof(14, 60, 34, 74, 256, "ry", hatch=(17.5, 60.5, "south"), gaps=[("south", 21, 24)], things=[("laundry", 19, 66), ("laundry", 25, 70), ("chimney", 30, 63), ("chimney", 17, 63), ("watertank", 31, 71), ("hut", 23, 64), ("seat", 28, 66)], name="sailors roof")
for x, y in ((29, 68), (31, 68.4), (32.6, 64.6), (21.5, 66)):
    w.hostage(x, y, 128 if False else 0) if False else None
for x, y in ((28, 65.8), (30.4, 65.8), (32.2, 65.8), (28, 64.6)):
    w.hostage(x, y, 128)
w.rescue(72, 3, 83, 10)
w.meta["allowed"] = 5600
w.marks = {"A": ("boot", "THE FERRY. HONEST", (60, 110, 160)), "B": ("fish", "TODAY'S CATCH: YOU", (80, 150, 150))}
w.team("T", 1, 42, 7, 60, yaw=0, cols=2)
w.team("CT", 66, 11, 83, 17, yaw=90, cols=8)
w.site("A", "FERRY", 35, 4, 45, 13.4, 40, (40, 8), [-4, 13])
w.site("B", "FISH HALL", 36, 32, 47, 46, 0, (41, 40), [-9, 8])
w.board("A", "south", 24, 28, 170)
w.board("A", "south", 60, 28, 170)
w.board("B", "west", 26, 44, 170) if False else w.board("B", "south", 37, 30 - 2, 170)
w.board("B", "north", 38, 50, 170)
for x, y in ((35.6, 34), (35.6, 42), (44, 33), (45, 42.6), (39, 45)):
    w.B(x, y, 0, x + 2.6, y + 1.3, 38, "white")
    w.B(x + .1, y + .1, 38, x + 2.5, y + 1.2, 42, "blue")
for x, y in ((38, 36), (45.4, 38)):
    w.pillar(x, y, 0, 240, 20, "ma_w", 4)
# container yard: stacks, one of them open at both ends
for x, y, c, a, h in ((69, 31, "red", "x", 236), (69, 36, "blue", "y", 118), (76, 30.4, "green", "y", 118), (79, 38, "orange", "x", 236), (86, 31, "blue", "y", 236), (73, 44, "yellow", "x", 118), (82, 44, "red", "y", 236), (88, 42, "green", "x", 118), (70, 50, "orange", "y", 118), (76, 51.6, "blue", "x", 236), (88, 49, "red", "x", 236)):
    w.cont(x, y, c, a, 0, h)
m = w.m
for x in (80, 92):
    for y in (34, 48):
        m.box(w.X(x), w.Y(y), 0, w.X(x) + 24, w.Y(y) + 24, 330, {"*": "strip", **NB})
for y in (34, 48):
    m.box(w.X(80), w.Y(y), 330, w.X(92) + 24, w.Y(y) + 24, 352, {"*": "strip"})
m.box(w.X(86), w.Y(34) + 24, 330, w.X(86) + 40, w.Y(48), 350, {"*": "yellow"})
w.climb("west", 80, 34.15, 0, 90) if False else None
w.put(("boat", 6, 23), ("boat", 90, 24, 1), ("truck", 20, 53), ("truck", 48, 84), ("bigcrate", 60, 22), ("stall", 14, 34), ("stall", 20, 43, 1), ("cart", 17, 39), ("silo", 94, 84), ("tank", 88, 64))
w.cover((28, 25), (46, 20), (76, 24), (12, 44), (22, 33), (70, 47), (93, 39), (80, 54), (12, 21), (52, 46), (29, 40))
w.button("south", 36, 28, 56, "ferry", 25, ("FERRY", "HORN"), bg=(60, 110, 150)) if False else w.button("south", 34, 28, 56, "ferry", 25, ("FERRY", "HORN"), bg=(60, 110, 150))
w.noise_at("ferry", "horn", 40, 8, 280, EVERYWHERE)
w.sign("south", 12, 28, 190, ["PORT CITY", "PLEASE FEED THE GULLS"], bg=(60, 110, 150), fg=(255, 255, 245), w=192, h=96)
w.sign("north", 17, 57 + 3, 0, ["x"]) if False else w.sign("south", 26.5, 60 - 3, 170, ["SAILORS' HOME", "NO KNOTS AFTER TEN"], bg=(190, 90, 60), fg=(255, 250, 235))
w.dress(("to",), frame=(60, 110, 130), pane=(140, 170, 180))
for n, q in {"west street": (4, 70, 0), "back street": (60, 84, 0), "quay": (54, 23, 0), "container yard": (77, 41.4, 0), "net court": (17, 36, 0), "middle lane": (54, 36, 0), "water": (22, 10, D), "drain": (32, 40, -192)}.items():
    w.place(n, *q)
import synth as sy
gull = sum(sy.at(9, (s, sy.fade(sy.tone(1500 + 500 * sy.np.sin(sy.np.pi * sy.t(.32) / .32), .32) * .5, .03, .1))) for s in (.4, .8, 1.2, 1.6, 5.1, 5.5))
w.sounds = {"horn": (fx.horn((82, 98), 3), False), "sea": (sy.noise(9, .06) * (.6 + .4 * sy.np.sin(2 * sy.np.pi * sy.t(9) / 4.5)) * .5 + gull * .35, True)}
w.hum("sea", 40, 16, 60, LARGE, 4)
w.hum("sea", 84, 22, 100, LARGE, 3)
w.finish()
