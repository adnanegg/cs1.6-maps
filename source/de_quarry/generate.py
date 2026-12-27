"""de_quarry: two open pits with terraces. Drop in fast, climb out slowly, and mind the crane."""
from big import *

k = {"ri": (("rock", (206, 190, 164)), ("flat", (196, 180, 152), 22), "sky"), "te": (("rock", (184, 160, 132)), ("rock", (178, 160, 134)), "sky"), "bo": (("rock", (150, 132, 116)), ("flat", (150, 134, 118), 26), "sky"),
     "tu": (("plank", (120, 88, 58)), ("flat", (120, 106, 92), 26), (70, 56, 44)), "of": (("plate", (222, 168, 60), (120, 90, 40)), ("plate", (120, 120, 118)), (110, 104, 90))}
w = Big("de_quarry", "The Quarry", """
Terrorists: the drill at the bottom of the west pit, or the crusher on the east terrace.
Counter-Terrorists: everybody can drop in. Nobody can jump out.
The crane panels push a container across the pit floor: cover for you, or for them.
""", (76, 64), k, sky="desert", sun=(255, 234, 204, 80), angle=210, pitch=-62, frames="timber", kit=("boulder", "pipes", "bigrock", "tyres", "drums", "jersey"), longest=5600)
T, B0 = -176, -352
w.lane(0, 0, 8, 64, "ri")
w.lane(68, 0, 76, 64, "ri")
w.lane(8, 56, 68, 64, "ri", houses=False)
w.lane(8, 0, 68, 8, "ri", houses=False)
w.room(32, -8, 44, 0, "of", 0, 192)
w.room(32, 64, 44, 72, "of", 0, 192)
for x in (8, 42):
    w.room(x, 8, x + 26, 56, "te", T, 176 + 384)
    w.room(x + 6, 16, x + 20, 48, "bo", B0, 352 + 384)
w.ramp("north", 8, 44, 12, 56, "ri", T, 0, room=False)
w.ramp("south", 30, 8, 34, 20, "ri", T, 0, room=False)
w.ramp("north", 64, 44, 68, 56, "ri", T, 0, room=False)
w.ramp("south", 42, 8, 46, 20, "ri", T, 0, room=False)
w.ramp("south", 14, 16, 18, 30, "te", B0, T, room=False)
w.ramp("north", 24, 34, 28, 48, "te", B0, T, room=False)
w.ramp("south", 58, 16, 62, 30, "te", B0, T, room=False)
w.ramp("north", 48, 34, 52, 48, "te", B0, T, room=False)
# through the ridge
w.door(34, 22, 42, 26, "tu", T, 144)
w.door(34, 44, 42, 47, "tu", T, 128)
w.door(28, 24, 48, 28, "tu", B0, 144)
w.pipe([(8, 34), (4, 34), (4, 30)], z=T) if False else None
for x0, x1, o in ((8, 34, 0), (42, 68, 34)):
    e = x0 if x0 == 8 else x1 - .8
    f = x1 - .8 if x0 == 8 else x0
    for a, b in ((8, 20), (26, 43)):
        w.B(e, a, T, e + .8, b, 384, "ri_w", world=True, top="NULL")
    for a, b in ((13, 34),) if x0 == 8 else ((42, 63),):
        w.B(a, 55.2, T, b, 56, 384, "ri_w", world=True, top="NULL")
    for a, b in ((8, 16), (22, 29.5)) if x0 == 8 else ((46.5, 54), (60, 68)):
        w.B(a, 8, T, b, 8.8, 384, "ri_w", world=True, top="NULL")
w.marks = {"A": ("snail", "DRILL TEAM", (190, 120, 70)), "B": ("cheese", "ROCK. NOT CHEESE", (240, 200, 70))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)

w.paper, w.blockers = "wood", ["rock", "shed", "conts", "crates"]
w.flat(46, 64, """
##############################
#.AAAAAAAA..#BB.BB.BB.BB.BB..#
#...........#BB.BB.BB.BB.BB..#
#...........D................#
#...........D................#
#.AAAAAAAA..#.CC.CC.CC.......#
#####DD######......######DD###
#..................#.........#
#..................#.b..o.o..#
#..>>>>>>>.........#.b.......#
#..>>>>>>>.........D.....s.s.#
#..................D.........#
#####DD#############.........#
#.........#..VV..#######DD####
#.dd..dd..D......D..tt..tt...#
#.c...c...D......D..tt..tt...#
#......$..#......#......KKKOF#
###EE########EE########EE#####
""", """
##############################
#..LLLLLL...#TT..SSS..SSS....#
#...........#................#
#..tttt.....D....rrrr........#
#..tttt.....D....rrrr........#
#...........#...........R....#
#####DD######......######DD###
#..................#.........#
#..................#.BB..CC..#
#..:::::::.........#.BB......#
#..:::::::.........D.........#
#..................D...l.....#
#####DD#############.........#
#.........#......#######DD####
#.dddd....D..PP..D...........#
#.c.......D......D..kkkk.....#
#.........#......#...........#
###NNN#######WW######NNN######
""", radio="Lunch is rock soup. Remove the rock first.")
# ---- roofs and ropes
for x, y, side, lo, hi in ((8, 23, "east", T, 4), (68, 23, "west", T, 4), (14, 41, "east", B0, T + 4), (28, 24.6, "west", B0, T + 4), (48, 26, "east", B0, T + 4), (62, 40, "west", B0, T + 4)):
    w.rope(side, x, y, lo, hi)
w.kinds["roof"] = (("plate", (214, 160, 60), (120, 90, 40)), ("plate", (120, 120, 118)), "sky")
w.roof(46, 64, 61, 73, 256, "roof", ways=[("north", 55, 63.95, 0)], hatch=(50, 65.5, "north"), gaps=[("south", 48, 51)], things=[("watertank", 58.5, 70), ("vent", 53, 70), ("ac", 48, 70), ("solar", 58, 66)], name="office roof")
w.team("T", 33, -7.4, 43, -1, yaw=90)
w.team("CT", 33, 65, 43, 71.4, yaw=270)
w.site("A", "THE DRILL", 14, 28, 28, 48, B0, (20, 42), [-1, 9])
w.site("B", "THE CRUSHER", 42, 48, 64, 56, T, (56, 52), [2, 14])
w.board("A", "south", 20, 48, B0 + 110)
w.board("A", "west", 34, 32, T + 120)
w.board("B", "south", 57, 56, T + 100)
w.board("B", "east", 42, 32, T + 120)
# drill tower, crusher
w.m.cyl("z", w.X(16.6), w.Y(45), 46, B0, B0 + 50, {**NB, "*": "yellow"}, 8)
w.m.cyl("z", w.X(16.6), w.Y(45), 18, B0 + 50, B0 + 330, {**NB, "*": "metal"}, 6, 8)
w.B(47, 51, T, 51, 54.5, T + 120, "yellow", world=True)
w.m.hull([(w.X(x), w.Y(y), T + 120) for x in (47.6, 50.4) for y in (51.5, 54)] + [(w.X(x), w.Y(y), T + 210) for x in (46.4, 51.6) for y in (50.4, 55.1)], "metal")
# crane containers cross the pit floor
for i, (x, n) in enumerate(((19, "crane1"), (53, "crane2"))):
    w.add(f"cont_c{i}", container(((190, 70, 50), (60, 110, 160))[i]), 1.9)
    w.gate(n, x, 18.5, B0 + 1, x + 4.6, 20.5, B0 + 113, f"cont_c{i}", "north", stay=24, speed=120, shut=False, lip=-880, dmg=0)
    w.gate(n, x + 2.1, 19.3, B0 + 113, x + 2.4, 19.7, B0 + 600, "dark", "north", stay=24, speed=120, shut=False, lip=-1008, dmg=0)
    w.noise_at(n, "winch", x + 2, 26, B0 + 200, LARGE)
    w.B(x + 1.6, 8, 300, x + 2.9, 56, 330, "yellow", world="float")
w.button("east", 8, 24, T + 56, "crane1", 38, ("CRANE", "GO"), bg=(220, 160, 40))
w.button("west", 68, 24, T + 56, "crane2", 38, ("CRANE", "GO"), bg=(220, 160, 40))
w.put(("truck", 14, 4, 0), ("truck", 60, 60, 0), ("silo", 4, 40), ("silo", 72, 22), ("tower", 28, 60), ("tower", 48, 4), ("bigcrate", 36, 3.5), ("bigcrate", 40, 60.4))
w.cover((22, 3), (30, 5.4), (54, 2.6), (62, 5), (12, 60), (20, 61.6), (52, 58.6), (35, 57.6))
w.cover((20, 11), (11, 20), (31, 30), (31, 40), (22, 52), (14, 53), (10, 36), (45, 28), (50, 12), (60, 11), (65, 34), (44.4, 40), (54, 50), (62, 50.6), (65.6, 20), z=T)
w.cover((22, 24), (26, 31), (16, 34), (21, 46), (50, 22), (55, 33), (60, 40), (55, 44), (50.6, 30), z=B0)
w.sign("south", 26, 64, 160, ["QUARRY", "HOLE FOR SALE"], bg=(222, 168, 60), fg=(40, 30, 20))
w.sign("north", 50, 0, 160, ["HELMETS ON", "OR DO NOT, EHH"], bg=(222, 168, 60), fg=(40, 30, 20))
w.sign("west", 34, 21, T + 100, ["TUNNEL", "PROBABLY STABLE"], bg=(222, 168, 60), fg=(40, 30, 20))
w.hum("wind", 38, 60, 200, LARGE)
for n, q in {"south rim": (38, 4), "north rim": (32, 60), "west rim": (4, 32), "east rim": (72, 32)}.items():
    w.place(n, *q)
for n, (x, y, z) in {"west terrace": (31, 35, T), "east terrace": (45, 34, T), "low tunnel": (38, 26, B0), "east pit": (55, 38, B0)}.items():
    w.place(n, x, y, z)
w.levels = [0, T]
w.sounds = {**sfx("wind"), "winch": (synth.at(5, (0, clank()), (.4, synth.fade(synth.tone(74, 4.2, "saw") * .4 + synth.noise(4.2, .1) * .4, .2, .5))), False)}
w.finish()
