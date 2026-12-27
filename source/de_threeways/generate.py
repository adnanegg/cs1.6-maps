"""de_threeways: an observatory at night. Three sites; the third is far away and lonely."""
from big import *

k = {"du": (("rock", (92, 92, 122)), ("flat", (120, 116, 132), 18), "sky"), "wh": (("wall", (196, 204, 220), (52, 60, 96), (120, 180, 220)), ("tile", (120, 126, 146), (90, 96, 120)), "sky"),
     "in": (("wall", (170, 180, 206), (40, 46, 84), (230, 190, 90)), ("tile", (70, 76, 110), (110, 116, 150)), (60, 66, 100))}
w = Big("de_threeways", "Three Ways", """
Terrorists: telescope A (west), antenna B (east), or the lonely generator C in the far northwest.
Counter-Terrorists: you cannot be everywhere. That is the idea.
""", (73, 64), k, longest=3000, sky="night", sun=(130, 150, 220, 34), amb=(90, 110, 170, 30), night=True, lamp=(200, 220, 255), frames="white", kit=("case", "boulder", "planter", "sacks", "spool"), skyrgb=(20, 26, 52), pal={"leaf": (50, 84, 80), "stone": (150, 156, 176)}, crate_rgb=(120, 104, 96))
w.room(25, 0, 39, 8, "du")
w.room(30, 8, 34, 20, "wh")
w.room(22, 20, 42, 34, "wh")
w.room(8, 3, 25, 8, "du")
w.room(8, 8, 13, 20, "du")
w.room(3, 20, 18, 34, "in", 0, 300)
w.door(18, 30, 22, 33, "in")
w.room(39, 3, 56, 8, "du")
w.room(51, 8, 56, 20, "du")
w.room(46, 20, 62, 32, "wh")
w.door(42, 28.5, 46, 31.5, "in")
w.door(27, 34, 30, 40, "in")
w.room(23, 40, 43, 50, "wh")
w.room(10, 38, 23, 42, "wh")
w.door(13, 34, 16, 38, "in")
w.room(43, 42, 59, 47, "du")
w.door(54, 32, 57, 42, "in", h=144)
# the long walk to C
w.room(1, 34, 6, 54, "du")
w.room(1, 54, 16, 64, "du")
w.room(16, 57, 32, 61, "du")
w.door(28, 50, 31, 57, "in", h=144)
w.sewer((7.2, 31, 9.2, 57))
w.shaft(8.2, 32, -192, 0, "north")
w.shaft(8.2, 56.2, -192, 0, "south")
w.pipe([(32, 8 + 5), (38, 13), (44, 13), (51, 13)])
w.grate("east", 34.1, 13, 0)
w.lane(66, 6, 72, 60, "du")
w.door(56, 12, 66, 15, "in", h=144)
w.door(62, 25, 66, 28, "in")
w.door(59, 43, 66, 46, "in", h=144)
w.lane(36, 54, 66, 60, "du")
w.door(32, 57.5, 36, 60, "in")
w.meta["allowed"] = 3700
w.marks = {"A": ("camera", "SMILE, PLANET", (120, 180, 220)), "B": ("umbrella", "ANTENNA. TRUST US", (210, 80, 90)), "C": ("sock", "NOBODY COMES", (110, 160, 90))}
w.house(28.6, 9, 31, 11.5, "du") if False else None
w.B(16.2, 23.5, 0, 17, 34, 300, "in_w", world=True, top="NULL")
w.B(31.5, 28, 0, 32.5, 34, 384, "wh_w", world=True)
w.house(30, 10, 32, 11.8, "wh")
w.house(32, 15.4, 34, 17.2, "wh")
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.paper, w.blockers = "cool", ["rock", "shed", "conts"]
w.flat(6, 42, """
####EE############################
#.........#LLLLL.#........#......#
#..SSS....#......D..dd.dd.D..$...#
#.........D......D..c..c..D......#
E..tt.....D...LL.#........#..LL..#
E.........#...LL.######DD#########
#......P..#......#...............#
####DD########DD##...............#
#..............................P.#
#.AAAA...........................#
#........>>>>>>>....######DD######
#........>>>>>>>....#............#
####DD######DD#######..tt..tt....#
#.......#.........##...tt..tt....#
#.KKKOF.#.b...o...#..............#
#.......D.b.......D.....VV.......#
#..tt...D.......s.D..............#
#..tt...#..MM.....#..............#
#########..........############DD#
#...................#............#
#.............................XX.#
#.XX...XXX..........#..kkkk....X.#
#...................#............#
############EE############EE######
""", """
##################################
#BB...CC#BB...CC#BB...CC#BB...CC.#
#BB...CC#BB...CC#BB...CC#BB...CC.#
W.......#.......#.......#........#
W....l..#....l..#....l..#....l...#
#.......#.......#.......#........#
###DD######DD######DD######DD#####
#................................#
#................................#
#........:::::::.................#
#........:::::::.................#
####DD###.......#####DD####DD#####
#.......#.......#.........#......#
#.b..o..#..SSS..#.LLLLLLL.#.dd...#
#.b.....D.......D.........D.c....#
#....s..D..rrr..D.LLLL....D......#
#.......#..rrr..#.........#..P...#
#########..TT...#####DD###########
#...............#................#
#.KKKKO.F.......D....f...........W
W...............D................W
W..tt..tt..R....#..SSS..SSS......#
#..tt..tt.......#................#
##########################NNN#####
""", radio="Tonight: stars. Tomorrow: more stars.")
# ---- roofs and ropes
w.kinds["roof"] = (("wall", (180, 188, 206), (50, 58, 92)), ("tile", (110, 116, 138), (90, 96, 118)), "sky")
w.roof(6, 42, 23, 54, 256, "roof", hatch=(18, 49.5, "north"), ways=[("west", 23.05, 47.5, 0)], solid=[(6, 49, 13, 54)], gaps=[("south", 15, 18)],
       things=[("scope", 9, 44), ("scope", 12, 47, 1), ("dish", 21, 44), ("solar", 17.5, 45.5), ("hut", 15.4, 51.4), ("seat", 10.5, 45.8)], name="star roof")
w.team("T", 27, 1, 37, 7)
w.team("CT", 25, 42, 41, 49, yaw=270)
w.site("A", "TELESCOPE", 3, 20, 18, 34, 0, (10, 30), [-1, 8])
w.site("B", "ANTENNA", 46, 20, 62, 32, 0, (57, 28), [-1, 8])
w.site("C", "GENERATOR", 1, 54, 16, 64, 0, (9, 60), [2, 14])
for a, s, x, y in (("A", "west", 22, 30), ("B", "east", 42, 30), ("C", "south", 9, 64), ("A", "south", 7, 34), ("B", "south", 50, 32)):
    w.board(a, s, x, y, 170)
# the great dome in the plaza, the telescope and the dish
m = w.m
w.solid_spots.append((w.X(32) - 190, w.Y(27) - 190, w.X(32) + 190, w.Y(27) + 190, 0))
m.cyl("z", w.X(32), w.Y(27), 200, 0, 170, {**NB, "top": "NULL", "*": "wh_w"}, 12, to=m.world)
m.cyl("z", w.X(32), w.Y(27), 210, 170, 260, {"*": "white", "bottom": "white"}, 12, 160)
m.cyl("z", w.X(32), w.Y(27), 160, 260, 330, {**NB, "*": "white"}, 12, 60)
m.cyl("z", w.X(8), w.Y(27), 70, 0, 40, {**NB, "*": "stone"}, 10)
m.hull([(w.X(8) + a * 26, w.Y(27) + b * 26 + c, z) for a in (-1, 1) for b in (-1, 1) for c, z in ((-60, 60), (110, 210))], "metal")
m.cyl("z", w.X(53), w.Y(24.5), 20, 0, 120, {**NB, "*": "metal"}, 6)
m.cyl("z", w.X(53), w.Y(24.5), 14, 120, 170, {"*": "white"}, 12, 120)
w.put(("tank", 4, 62), ("machine", 12, 57), ("bigrock", 3, 47), ("bigrock", 20, 5), ("bigrock", 47, 6.5), ("truck", 47, 45.5, 0), ("bigcrate", 40, 47), ("bigcrate", 61, 21))
w.cover((10, 14), (12, 10), (54, 12), (52.4, 17), (23.5, 22), (40.5, 22), (40, 21.5), (24, 33), (5, 22), (16, 21.5), (16.5, 33), (49, 30.5), (59.6, 22), (12, 40.5), (20, 39), (51, 43), (57.6, 45.6), (5, 38), (2, 42), (4.6, 52), (14, 62), (20, 58), (25, 60), (31, 11), (33.2, 17), (26, 6.8), (30, 48.5), (2.5, 57))
w.sign("south", 28, 8, 160, ["OBSERVATORY", "STARS: PLENTY"], bg=(30, 34, 70), fg=(200, 220, 255))
w.sign("south", 11, 20, 0 + 160, ["TELESCOPE  A", "DO NOT LOOK AT CT"], bg=(30, 34, 70), fg=(200, 220, 255))
w.sign("west", 6, 45, 140, ["C: 900 STEPS", "NOBODY COMES HERE"], bg=(30, 34, 70), fg=(200, 220, 255))
w.button("east", 3, 25, 56, "star", 6, ("LOOK", "UP"), bg=(52, 60, 96), tex="blue")
w.noise_at("star", "buzz", 11, 24, 100)
w.say("star", "TELESCOPE: You see a star. It is camping.")
w.hum("wind", 3, 49, 100)
w.hum("hum", 9, 60, 60)
for n, q in {"dome plaza": (25, 25), "west dune": (10, 12), "east dune": (53, 13), "long walk": (3.5, 44), "north path": (22, 59)}.items():
    w.place(n, *q)
w.sounds = sfx("buzz", "wind", "hum")
w.finish()
