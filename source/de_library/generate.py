"""de_library: an old library where the floor talks. Hidden bells make it lie."""
from big import *

k = {"ha": (("wall", (204, 180, 140), (86, 48, 34), (150, 110, 60)), ("tile", (196, 176, 146), (110, 70, 54)), (170, 150, 120)), "st": (("books", 1), ("plank", (120, 78, 48)), (96, 74, 54)), "s2": (("books", 7), ("plank", (104, 70, 50)), (96, 74, 54)),
     "ma": (("wall", (60, 96, 104), (70, 42, 30), (190, 150, 70)), ("plank", (140, 94, 58)), (120, 110, 96)), "ar": (("brick", (130, 110, 92), (80, 66, 56)), ("pave", (126, 116, 102)), (80, 72, 62))}
w = Big("de_library", "The Library", """
Terrorists: the map room (northwest) or the archive in the cellar (northeast).
Counter-Terrorists: old boards creak when somebody walks on them. Every creak has a place.
Small brass bells on the walls make a far away board creak. So was that a friend, a foe or a finger?
""", (80, 68), k, sky="morning", frames="timber", kit=("desk", "sofa", "longbox", "desk", "carpets", "crate"), lamp=(255, 226, 170), pal={"cloth": (130, 40, 44), "stone": (190, 176, 150)}, crate_rgb=(120, 80, 50))
D = -208
w.room(30, -4, 46, 6, "ha", 0, 256)
w.room(24, 10, 50, 34, "ha", 0, 480)
w.door(34, 6, 38, 10, "ha", h=160)
w.lane(4, -2, 30, 4, "ha", h=224)
w.lane(46, -2, 74, 4, "ha", h=224)
w.room(2, 8, 20, 40, "st", 0, 272)
w.door(8, 4, 11, 8, "ha", h=144)
w.door(20, 12, 24, 15, "ha", h=144)
w.door(20, 27, 24, 30, "ha", h=144)
w.room(54, 12, 78, 44, "s2", 0, 176)
w.door(66, 4, 69, 12, "ha", h=144)
w.door(50, 16, 54, 19, "ha", h=144)
w.door(50, 28, 54, 31, "ha", h=144)
w.room(4, 46, 26, 64, "ma", 0, 256)
w.door(10, 40, 13, 46, "ha", h=144)
w.lane(26, 46, 54, 52, "ha", h=224)
w.door(46, 34, 49, 46, "ha", h=144)
w.door(27, 34, 30, 46, "ha", h=144)
w.door(54, 47, 60, 50, "ha", h=144)
w.door(57, 44, 60, 47, "ha", h=144)
w.room(30, 58, 44, 72, "ma", 0, 224)
w.door(35, 52, 39, 58, "ha", h=144)
w.lane(4, 64, 30, 70, "ha", h=224)
# cellar
w.room(56, 56, 80, 72, "ar", D, 176)
w.ramp("south", 70, 44, 74, 56, "ar", D, 0)
w.ramp("west", 44, 62, 56, 66, "ar", D, 0)
w.sewer((36, 24, 38, 60), (38, 58, 56, 60.2), z=D, h=112)
w.shaft(37, 24, D, 0, "north")
w.sign("north", 37, 10, 150, ["9WADS", "INK DRAIN"], bg=(60, 70, 50), fg=(210, 230, 150))
# gallery of the hall and the upper stacks
w.B(24, 30, 196, 50, 34, 208, "ha_w", world="float", top="st_f")
w.B(46, 12, 196, 50, 30, 208, "ha_w", world="float", top="st_f")
w.ramp("north", 41, 17, 44, 30, "ha", 0, 208, room=False)
w.door(50, 22, 54, 25, "ha", 208, 144)
w.room(54, 14, 64, 42, "s2", 208, 176)
w.room(58, 38, 61, 41, "s2", 176, 32, lit=False)
w.marks = {"A": ("snail", "YOU ARE HERE", (190, 150, 80)), "B": ("cheese", "DO NOT FILE", (240, 200, 80))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)

w.paper, w.blockers = "warm", ["crates"]
w.flat(13, 40, """
###EE##############EE#######
#......#LLLLLLLLL#.........#
#.SSS..#.........#..tt..tt.#
#......D..dd..dd.D..tt..tt.#
#.rrr..D..c...c..D.........#
#####DD######DD######DD#####
#..........................#
#..........................#
####DD######DD#######DD#####
#.......#..........#.......#
#.KKKO..D.LL....LL.D..BB...#
#.......D.LL....LL.D..BB.l.#
###EE#######################
""", radio="Shhh.")
w.meta["allowed"] = 4800
w.team("T", 27, 11, 47, 14, yaw=90, cols=8)
w.team("CT", 31, 59, 43, 71, yaw=270)
w.site("A", "MAP ROOM", 4, 46, 26, 64, 0, (11, 57), [-1, 9])
w.site("B", "ARCHIVE", 56, 56, 80, 72, D, (69, 66), [-1, 14])
w.board("A", "west", 26, 58, 150)
w.board("A", "south", 6, 40, 180)
w.board("B", "south", 65, 72, D + 110)
w.board("B", "south", 65, 44, 110)
# book cases, no two rows the same
w.add("bk", shelves(3), 1.4)
w.add("bk2", shelves(5), 1.4)
for i, (x0, y0, x1, y1) in enumerate(((5, 12, 6, 20), (9, 14, 10, 24), (13, 11, 14, 19), (16.6, 17, 17.6, 25), (5, 24, 6, 33), (12, 23, 13, 31), (8.6, 29, 9.6, 36), (15, 30, 19, 31), (3, 36, 7, 37))):
    w.B(x0, y0, 0, x1, y1, 208, "bk" if i % 2 else "bk2", world=True)
for i, (x0, y0, x1, y1) in enumerate(((57, 16, 64, 17), (57, 21, 62, 22), (66, 15, 67, 24), (70, 18, 77, 19), (70, 24, 76, 25), (57, 27, 64, 28), (66, 30, 67, 38), (58, 33, 64, 34), (70, 31, 77, 32), (69, 38, 75, 39))):
    w.B(x0, y0, 0, x1, y1, 176, "bk" if i % 2 else "bk2", world=True, top="NULL")
for x0, y0, x1, y1 in ((56.6, 18, 57.6, 26), (60, 24, 61, 34), (62, 16, 63, 21)):
    w.B(x0, y0, 208, x1, y1, 384, "bk", world=True, top="NULL")
for x, y in ((60, 60), (66, 60), (74, 61), (60, 68), (74, 69)):
    w.pillar(x, y, D, D + 176, 30, "ar_w", 4)
for i in range(4):
    w.table(28 + (i % 2) * 7, 15 + (i // 2) * 8, 32 + (i % 2) * 7, 16.6 + (i // 2) * 8)
w.m.cyl("z", w.X(16), w.Y(59), 60, 40, 150, {"*": "blue"}, 12, 60)
w.m.cyl("z", w.X(16), w.Y(59), 10, 0, 40, {**NB, "*": "wood"}, 6)
w.cover((6, 48), (23, 48), (23.6, 62), (7, 61.6), (18, 50), (25.4, 12), (25.4, 28), (34, 12), (44.6, 32), (32, 60), (42, 60))
w.cover((58, 58), (78, 58), (64, 70), (72, 62), (78, 70), (58, 65), z=D, kit=("longbox", "cask", "crate", "bigcrate"))
w.cover((56, 15.4), (62.6, 30), (55.4, 40), z=208)
# talking boards: (x0, y0, x1, y1), bell far away
boards_ = {"west stacks": (10.4, 24, 12.4, 28, "south", 31, 6), "hall": (30, 19.4, 40, 21, "west", 26, 52.8), "east stacks": (64.4, 24, 66, 30, "south", 50, 4), "corridor": (40, 46, 43, 52, "east", 2, 34)}
for i, (n, (x0, y0, x1, y1, side, bx, by)) in enumerate(boards_.items()):
    t = f"creak{i}"
    w.B(x0, y0, 0, x1, y1, 1, "wood")
    w.zone_later("trigger_multiple", x0, y0, 0, x1, y1, 60, target=t, wait=2)
    w.noise_at(t, "creak", (x0 + x1) / 2, (y0 + y1) / 2, 30, LARGE)
    w.button(side, bx, by, 60, t, 4, ("SHHH", str(i + 1)), bg=(150, 110, 40), tex="yellow")
w.button("north", 72, 12, 56, "librarian", 8, ("ASK", "HERE"), bg=(86, 48, 34), tex="wood")
w.noise_at("librarian", "bell", 72, 14, 80)
w.say("librarian", "LIBRARIAN: 25 years late. The fine is one bomb defusal.")
w.sign("north", 40, 34 + 0, 0, ["x", "x"]) if False else None
w.sign("south", 34, 34, 160, ["SILENCE", "YES, THE AK TOO"], bg=(86, 48, 34), fg=(240, 210, 140))
w.sign("west", 20, 20, 160, ["FICTION", "'I HAD HIM ONE HP'"], bg=(86, 48, 34), fg=(240, 210, 140))
w.sign("east", 54, 24, 130, ["HISTORY", "OF YOUR EXCUSES"], bg=(86, 48, 34), fg=(240, 210, 140))
w.sign("south", 48, 52, 140, ["ARCHIVE", "DOWN, DOWN, DOWN"], bg=(86, 48, 34), fg=(240, 210, 140))
for n, q in {"west stacks": (11, 21), "reading hall": (33, 25), "east stacks": (68, 28), "corridor": (32, 49), "back lane": (16, 67)}.items():
    w.place(n, *q)
w.place("gallery", 48, 20, 208)
w.place("ink drain", 37, 40, D)
w.sounds = {**sfx("creak"), "bell": (fx.bell(900, 1.4), False)}
w.finish()
