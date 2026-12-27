"""de_snowbase: an arctic station. White streets outside, warm tubes inside, an ice cave between them."""
from big import *

k = {"sn": (("rock", (190, 206, 226)), ("flat", (226, 234, 244), 7), "sky"), "mo": (("wall", (232, 236, 240), (220, 110, 40), (60, 70, 90)), ("plate", (150, 156, 164)), (196, 202, 208)),
     "la": (("wall", (226, 234, 236), (40, 140, 150), (240, 240, 240)), ("tile", (206, 214, 218), (160, 180, 186)), (200, 210, 214)), "ic": (("rock", (130, 176, 214)), ("rock", (170, 206, 232)), (120, 166, 206)), "ry": (("plate", (170, 176, 184)), ("flat", (226, 234, 244), 7), "sky")}
w = Big("de_snowbase", "The Snow Base", """
Terrorists: the reactor under the dome (A) or the seed vault (B). The scientists in the laboratory are your guests.
Counter-Terrorists: stop the bomb, or walk the scientists back to the landing pad.
Warning: if the time runs out, the bombsites are safe and the Counter-Terrorists win.
""", (96, 86), k, sky="snow", frames="steel", kit=("case", "drums", "sacks", "gascage", "spool", "military"), sun=(224, 234, 255, 90), amb=(170, 196, 236, 70), angle=230, pitch=-30, skyrgb=(206, 220, 236), crate_rgb=(110, 130, 150), pal={"leaf": (60, 120, 80), "cloth": (220, 110, 40)}, longest=4300)
w.room(0, 0, 20, 16, "sn")
for r in ((20, 2, 60, 10), (2, 16, 10, 60), (60, 2, 68, 34), (2, 60, 52, 68), (40, 68, 48, 84), (48, 76, 70, 84), (68, 26, 92, 34), (84, 34, 92, 66)):
    w.lane(*r, "sn")
w.room(38, 36, 58, 54, "la", 0, 288)
for r in ((10, 42, 38, 47), (46, 10, 51, 36), (58, 43, 84, 48), (46, 54, 51, 60)):
    w.lane(*r, "mo", h=144)
for r in ((26, 10, 32, 42), (28, 47, 34, 60)):
    w.lane(*r, "ic", h=176)
w.room(70, 66, 94, 86, "mo", 0, 256)
w.room(14, 70, 36, 86, "la", 0, 208)
for r in ((22, 68, 26, 70), (36, 76, 40, 79), (70, 48, 73, 50), (82, 55, 84, 58), (72, 64, 75, 66), (54, 34, 57, 36), (57, 31, 60, 34), (54, 31, 57, 34)):
    w.door(*r, "mo", h=136)
w.paper, w.blockers = "cool", ["conts", "rock", "crates"]
w.flat(62, 50, """
####################EEEEEE##############
#......#......#..............#.........#
#.AAAA.D......D..............D..MM.MM..#
#......D..VV..D....SSS.SSS...D.........#
#.AAAA.#......#..............#..b.b.o..#
#......#......#..............#..b.b.o..#
####DD###DD#######DD#############DD#####
#......................................#
#......................................#
#......................................#
####DD######DD#####....####DD###########
#........#........#....#.......#.......#
#.dd.dd..#.kkkkk..#....#.pppp..#.LLLL..E
#.c..c...D........D....D.......D.......E
#........D..tt.tt.D....D.pppp..D..dd...#
#..LLLL..#..tt.tt.#....#.......#..c....#
####DD#######DD####....#####DD####DD####
#......................................#
#..P................................P..#
#......................................#
#####DD######^^^...#######DD######DD####
#........#...^^^...#.........#.........#
#.KKKKOF.#...^^^...#.BB..BB..#.$..dd...#
#........D...^^^...D.BB..BB..D....c....#
#..tt.tt.D...^^^...D.........D.........#
#..tt.tt.#...^^^...#..CC.CC..#..R......#
#........#.........#.........#.........#
################EEEEEE##################
""", """
########################################
#BB..CC.#BB..CC.#BB..CC.#.b..o.s.#.LLL.#
#BB.....#BB.....#BB.....#.b......#.....#
#.......D.......D.......D........D.dd..#
#...l...D...l...D...l...D........D.c...#
###DD######DD######DD########DD#####DD##
#......................................#
#......................................#
#......................................#
####DD####DD###........####DD####DD#####
#.........#...#........#.......#.......#
#.kkkk....#...#........#.X.XX..#.AAAA..#
#.........D...D........D.......D.......#
#..tt.....D...D........D...XX..D.......#
#..tt.....#...#........#.......#.......#
###############........#################
#......................................#
#......................................#
#...P...............................P..#
####DD#######.:::.######DD######DD######
#..........#..:::..#...........#.......#
#.SSS..TT..#..:::..#.kkk..kkk..#..dd...#
#..rrr.....D..:::..D...........D..c....#
#..rrr.....D..:::..D..tt..tt...D.......#
#..........#.......#..tt..tt...#.LLLL..#
#..........#.......#...........#.......#
#..........#.......#...........#.......#
########################################
""", radio="Forecast: white, then white.")
w.roof(62, 50, 82, 64, 256, "ry", hatch=(70, 56.6 + .4, "south") if False else (75, 53.5, "north"), ways=[("west", 82.05, 62, 0)], solid=[(62, 60, 72, 64)], gaps=[("east", 53, 56)], things=[("dish", 66, 56), ("dish", 68, 58, 1), ("vent", 77, 60), ("hut", 71, 53), ("watertank", 64, 52), ("solar", 79, 56)], name="lab roof")
for x, y in ((65, 51.4), (74.3, 51.3), (79, 51), (69.4, 57.6)):
    w.hostage(x, y, 128)
w.rescue(1, 1, 9, 9)
w.marks = {"A": ("bulb", "KEEP WARM", (240, 180, 60)), "B": ("watermelon", "SEEDS. MANY", (90, 160, 90))}
w.team("T", 74, 74, 92, 85, yaw=270)
w.team("CT", 2, 9.6, 19, 15.4, yaw=45, cols=8)
w.site("A", "REACTOR", 40, 38, 56, 52, 0, (52, 49), [-6, 9])
w.site("B", "SEED VAULT", 16, 72, 34, 84, 0, (24, 79), [-13, 6])
w.board("A", "west", 38, 39, 150) if False else w.board("A", "south", 44, 36, 100) if False else w.board("A", "west", 60, 20, 170)
w.board("A", "south", 20, 48, 0) if False else w.board("A", "south", 38, 60 + 8, 170)
w.board("B", "south", 32, 68, 170)
w.board("B", "west", 40, 73, 170) if False else w.board("B", "east", 48, 72, 170) if False else w.board("B", "east", 10 - 8, 40, 170)
# the reactor
X, Y = w.X(46.5), w.Y(44)
w.solid_spots.append((X - 150, Y - 150, X + 150, Y + 150, 0))
w.m.cyl("z", X, Y, 150, 0, 40, {**NB, "*": "strip"}, 14)
w.m.cyl("z", X, Y, 96, 40, 200, {**NB, "*": "metal"}, 12)
w.m.cyl("z", X, Y, 104, 90, 104, {"*": "green"}, 12)
w.m.cyl("z", X, Y, 60, 200, 288, {**NB, "top": "NULL", "*": "blue"}, 10)
w.light(X + 170, Y, 120, 160, (120, 255, 190))
w.light(X - 170, Y, 120, 160, (120, 255, 190))
for x0, y0, x1, y1 in ((17, 73, 18, 79), (20.5, 81, 28, 82), (21, 74, 22, 78), (28, 73, 29, 78), (32, 74.6, 33, 82)):
    w.B(x0, y0, 0, x1, y1, 110, "h_lock" if flats.art(w, "h_lock") else "", world=True)
w.put(("truck", 88, 72, 1), ("tank", 73, 84), ("silo", 78, 70), ("truck", 40, 5), ("bigcrate", 30, 65), ("military", 56, 80), ("bigrock", 5, 30), ("tower", 64, 14), ("tent", 88, 44, 1) if False else ("silo", 89, 46))
w.cover((41, 39), (55, 40), (42, 51), (90, 80), (82, 83), (76, 72), (87, 68), (5, 50), (45, 72), (12, 3))
w.wet(62, 26, 0, 62.1, 26.1, 1) if False else None
w.button("south", 42, 60 + 8, 56, "leak", 20, ("REACTOR", "TEST"), bg=(220, 110, 40))
w.noise_at("leak", "alarm", 48, 45, 200, EVERYWHERE)
w.say("leak", "REACTOR: this is only a test. The bomb is not.", everyone=True)
w.sign("south", 12, 16, 180, ["LANDING PAD", "ROTOR BITES"], bg=(220, 110, 40), fg=(255, 255, 255), w=160, h=80)
w.sign("north", 30, 2, 170, ["ICE CAVE", "LICKING FORBIDDEN"], bg=(40, 140, 150), fg=(255, 255, 255))
w.sign("west", 92, 50, 170, ["LABORATORY", "PLEASE WIPE BOOTS"], bg=(40, 140, 150), fg=(255, 255, 255))
for n, q in {"south road": (40, 7), "west road": (6, 44), "ice cave": (29, 24), "north ice": (31, 54), "west tube": (22, 44), "south tube": (48, 22), "east tube": (76, 46), "east road": (88, 58), "north road": (30, 64), "hangar gate": (60, 80)}.items():
    w.place(n, *q)
import synth as sy
e = sy.t(3)
w.sounds = {"alarm": (sy.fade(sy.tone(620 + 240 * sy.np.sin(2 * sy.np.pi * .9 * e), 3, "saw") * .3, .1, .4), False), "wind": ((lambda n: n * (.7 + .3 * sy.np.sin(2 * sy.np.pi * sy.t(8) / 4)))(sy.noise(8, .04)), True)}
w.hum("wind", 44, 6, 200, EVERYWHERE, 2)
w.finish()
