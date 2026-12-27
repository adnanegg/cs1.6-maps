"""de_crossing: a freight train cuts the yard in two, on time, every time."""
from big import *

k = {"ya": (("brick", (140, 96, 78), (80, 66, 60)), ("rock", (130, 122, 112)), "sky"), "tr": (("wall", (120, 124, 128), (70, 74, 80)), ("flat", (96, 88, 80), 34), "sky"), "tu": (("brick", (92, 90, 90), (50, 50, 52)), ("flat", (80, 74, 70), 34), (40, 40, 44)),
     "st": (("wall", (226, 214, 180), (30, 90, 80), (190, 60, 50)), ("tile", (200, 190, 170), (60, 90, 86)), (170, 160, 140)), "sh": (("plate", (150, 104, 60), (110, 60, 30)), ("plate", (110, 108, 104)), (80, 74, 70)), "in": (("brick", (150, 110, 90), (90, 74, 66)), ("pave", (130, 126, 120)), (90, 84, 80))}
w = Big("de_crossing", "The Crossing", """
Terrorists: the waiting room (station, northwest) or the engine shed (southeast).
Counter-Terrorists: one site is on your side of the rails, the other is not.
The freight train comes about every 45 seconds. It does not brake. Listen for the horn.
Bridge and drain are always safe.
""", (76, 60), k, sky="morning", sun=(255, 220, 180, 100), angle=30, amb=(180, 196, 220, 84), longest=4700, frames="dark", kit=("logs", "drums", "case", "spool", "pipes", "bigcrate"), skyrgb=(196, 206, 214))
w.room(35, 0, 41, 60, "tr")
w.door(35, -15, 41, 0, "tu", h=176)
w.door(35, 60, 41, 75, "tu", h=176)


def both(f, x0, y0, x1, y1, *a, **kv):
    """The yard is the same turned by half a circle, but the buildings are not."""
    f(x0, y0, x1, y1, *a, **kv)
    f(76 - x1, 60 - y1, 76 - x0, 60 - y0, *a, **kv)


both(w.room, 0, 2, 12, 16, "ya")
both(w.lane, 12, 3, 30, 9, "ya")
both(w.lane, 5, 16, 11, 44, "ya")
both(w.lane, 17, 9, 23, 28, "ya")
both(w.room, 17, 28, 30, 40, "ya")
both(w.door, 11, 30, 17, 33, "in", h=144)
both(w.door, 30, 33, 35, 37, "in", h=160)
both(w.door, 20, 40, 23, 44, "in", h=144)
both(w.lane, -6, 20, -1, 56, "ya")
both(w.door, -1, 24, 5, 27, "in", h=144)
both(w.door, -1, 50, 8, 53, "in", h=144)
w.door(30, 4, 35, 8, "in", h=160)
w.door(41, 52, 46, 56, "in", h=160)
w.room(8, 44, 26, 60, "st", 0, 300)
w.room(50, 0, 68, 16, "sh", 0, 340)
w.door(26, 50, 35, 54, "in", h=160)
w.door(41, 12, 50, 15, "in", h=160)
# footbridge
w.ramp("east", 23, 40.3, 31, 43.3, "in", 0, 208)
w.room(31, 40.3, 35, 43.3, "in", 208, 160)
w.B(35, 40.3, 196, 41, 43.3, 208, "metal", world="float")
for y in (40.3, 43.15):
    w.B(35, y, 208, 41, y + .15, 244, "yellow", world="float")
w.door(41, 40.3, 45, 43.3, "in", 208, 160)
w.ramp("west", 45, 40.3, 53, 43.3, "in", 0, 208)
# drain
w.sewer((19, 11.5, 57, 13.6))
w.shaft(20, 12.5, -192, 0, "north")
w.shaft(56, 12.5, -192, 0, "south")
w.sign("west", 23, 15, 90, ["9WADS", "TRAIN-FREE WAY"], bg=(60, 70, 50), fg=(210, 230, 150))
w.B(21.4, 44, 0, 22, 56, 300, "st_w", world=True, top="NULL")
w.B(53, 10.6, 0, 68, 11.2, 340, "sh_w", world=True, top="NULL")
w.marks = {"A": ("umbrella", "WAITING ROOM", (60, 130, 120)), "B": ("wheel", "SPARE PARTS", (200, 120, 50))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.paper, w.blockers = "poor", ["conts", "logs", "shed", "ruin"]
w.flat(23, 14, """
########################
#KKKKOF..#BB..#BB..#b.o#
#........#BB..#BB..#b..#
#..tt..c.D....D....D..s#
#..tt....D.l..D..l.D...#
#G......P#CC..#..AA#..M#
####DD######DD##########
#......................#
E......................E
E......................E
#P....>>>>>>>......AAAA#
#.....>>>>>>>..........#
###DD#####DD######DD####
#.......#......#.......#
#.dd.dd.#.tt.c.#.pppp..#
#.c..c..D.tt...D.......#
#.......D......D.pppp..#
#$...LLL#VV..SS#....X..#
#########......#########
#.TT...P..SSS..R..kkkk.#
W......................W
########################
""", """
########################
#BB..BB..BB..BB..#b...b#
#BB..BB..BB..BB..#b...b#
W................D.....W
W................D..o.s#
#CC..CC..CC..AAAA#M...M#
#######DD#########DD####
#......................#
N......................N
N......................N
#.....:::::::..........#
#R....:::::::.........P#
####DD#####DD######DD###
#......#........#......#
#.TT...D..dddd..D..SS..#
#......D...c....D......#
#.rrr..#........#..rr..#
#.SSS.P#LLLL....#.KKO.F#
#####DD##......##DD#####
#......................#
W......................W
########################
""", radio="Signal box: green means go. Red means go faster.")
w.flat(41, 32, """
########################
#pppp.pppp.pppp.#KKKO.F#
#...............D......#
#pppp.pppp.pppp.D..tt.c#
#...............#..tt..#
#########DD#######DD####
E......................#
E......................E
#P....<<<<<<<....VV....E
#.....<<<<<<<..........#
###DD######DD####DD#####
#......#........#......#
#.XX.X.#.tt.tt..#..o..s#
#....X.D.tt.tt..#......#
#.XX...D......c.#..o...#
############EE####WW####
""", """
########################
#BB..l#....LLL#TT..SSS.#
#BB...#.......#........#
W.....D..dd...D..rrr...W
#..CC.D..c....D..rrr..R#
####DD####DD#####DD#####
W......................#
W......................N
#.....:::::::..........N
#.....:::::::.........P#
###DD######DD####DD#####
#b.o..#........#.......#
#b....#..SSS...#.BB.BB.#
#....s#........D.BB.BB.#
#..M..#.P.TT...D.....CC#
##########WW####WW#NN###
""", radio="Lost and found: one train.")
# ---- roofs and ropes
w.kinds["roof"] = (("brick", (120, 84, 70), (80, 70, 66)), ("flat", (92, 94, 98), 16), "sky")
w.roof(23, 14, 35, 25, 256, "roof", hatch=(30, 19, "south"), ways=[("east", 22.95, 17.5, 0), ("west", 35.05, 22, 0)], gaps=[("north", 27, 30)],
       things=[("vent", 27, 22), ("solar", 26, 16.5), ("hut", 32.5, 16.6), ("ac", 25, 20.4), ("dish", 33.8, 23.8)], name="signal roof")
w.roof(41, 32, 53, 40, 256, "roof", ways=[("east", 40.95, 34, 0, "rope")], hatch=(47.5, 35, "south", "rope"), gaps=[("east", 35, 37)],
       things=[("watertank", 43.5, 37.6), ("ac", 50, 34), ("ac", 50, 37.5, 1), ("vent", 45, 33.3)], name="depot roof")
w.team("T", 1, 4, 11, 15, yaw=0)
w.team("CT", 65, 45, 75, 56, yaw=180)
w.site("A", "WAITING ROOM", 8, 44, 26, 60, 0, (16, 54), [-4, 6])
w.site("B", "ENGINE SHED", 50, 0, 68, 16, 0, (63, 5), [-3, 12])
w.board("A", "south", 13, 60, 180)
w.board("A", "north", 28, 28, 170)
w.board("B", "north", 60, 0, 190)
w.board("B", "south", 48.5, 32, 170)
# rails, sleepers and the train
for x in (36.9, 39):
    w.B(x, -15, 0, x + .1, 75, 6, "metal")
for y in range(-14, 75, 3):
    w.B(36.4, y, 0, 39.6, y + .6, 3, "wood")
m, b = w.m, []
c0 = -8.5
for i, t in enumerate(("red", "cont_blue", "cont_green")):
    y = c0 + 6 - 6 * i
    if t.startswith("cont"):
        w.add(t, container((52, 88, 160) if i == 1 else (70, 120, 70)), 1.9)
    m.box(w.X(36.8), w.Y(y - 2.8), 22, w.X(39.2), w.Y(y + 2.4), 150 if i else 128, t, b)
    m.box(w.X(37), w.Y(y - 2.6), 8, w.X(39), w.Y(y + 2.2), 22, "dark", b)
m.box(w.X(37), w.Y(c0 + 3.6), 128, w.X(39), w.Y(c0 + 6), 160, "red", b)
m.box(w.X(37.2), w.Y(c0 + 8.4), 80, w.X(38.8), w.Y(c0 + 8.45), 112, "lamp", b)
mid = w.Y((c0 - 8.8 + c0 + 8.45) / 2)
stops = [("t0", mid, 36, "", "t1"), ("t1", mid + 8, 4, "t_horn", "t2"), ("t2", w.Y(68), 1, "", "t0")]
for n, y, wait, msg, nxt in stops:
    m.ent("path_corner", targetname=n, target=nxt, origin=(w.X(38), y, 84), wait=wait, **({"message": msg} if msg else {}), **({"spawnflags": 2} if n == "t0" else {}))
m.ent("func_train", b, target="t0", speed=760, dmg=500, movesnd=0, stopsnd=0)
w.noise_at("t_horn", "trainhorn", 38, 30, 150, EVERYWHERE)
w.after(w.plan, "t_horn", t_rails=3)
w.noise_at("t_rails", "rails", 38, 30, 90, EVERYWHERE)
w.after(w.say, "t_horn", "TRAIN!", everyone=True, hold=2)
w.dress(("ya",), frame=(70, 54, 44), pane=(120, 140, 150))
for x, y in ((12, 47), (12, 57), (22, 47)):
    w.B(x, y, 0, x + 3, y + .9, 34, "wood")
w.put(("truck", 27, 30, 1), ("truck", 49, 27, 1), ("tower", 19, 38), ("tower", 57, 22), ("tank", 64, 13), ("machine", 53, 3), ("machine", 66, 3), ("spool", 24.5, 58), ("bigcrate", 10, 46), ("silo", 28, 38), ("silo", 48, 22))
w.cover((25, 36), (21, 31), (51, 24), (55, 29), (64, 10), (55, 13), (20, 57), (24, 51), (10, 52), (2, 14), (74, 46))
w.button("east", 8, 48, 56, "board", 6, ("NEXT", "TRAIN"), bg=(30, 90, 80), tex="green")
w.noise_at("board", "buzz", 9, 48, 100)
w.say("board", "TIMETABLE: Next train: yes.")
w.sign("west", 26, 57, 150, ["PLATFORM 1", "THERE IS NO 2"], bg=(30, 90, 80), fg=(250, 240, 210))
w.sign("north", 32.5, 33, 100, ["STOP", "IT WILL NOT"], bg=(220, 180, 40), fg=(20, 20, 20)) if False else None
w.sign("south", 27, 40, 170, ["LOOK LEFT, RIGHT", "THEN LEFT AGAIN"], bg=(220, 180, 40), fg=(20, 20, 20))
w.sign("north", 49, 20, 170, ["LOOK RIGHT, LEFT", "TOO LATE"], bg=(220, 180, 40), fg=(20, 20, 20))
for n, q in {"west street": (8, 30), "east street": (68, 30), "west yard": (24, 33), "east yard": (52, 28), "rails": (38, 30), "back lane": (-3.5, 38)}.items():
    w.place(n, *q)
w.place("footbridge", 38, 41.8, 208)
w.levels = [0]
w.sounds = {**sfx("rails", "buzz"), "trainhorn": (synth.at(3, (0, fx.horn(sec=1.0)), (1.2, fx.horn(sec=1.7))), False)}
w.finish()
