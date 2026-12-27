"""de_dam: valley below, road on top, galleries inside the wall. Down is quick, up is work."""
from big import *

k = {"va": (("rock", (142, 134, 122)), ("flat", (128, 132, 104), 20), "sky"), "cr": (("plate", (176, 176, 172), (140, 140, 138)), ("road", (130, 130, 128)), "sky"), "ga": (("wall", (150, 156, 158), (80, 100, 110)), ("plate", (110, 114, 116)), (110, 116, 118)),
     "tu": (("wall", (206, 210, 200), (50, 110, 90), (230, 200, 70)), ("tile", (150, 156, 150), (120, 126, 122)), (120, 126, 124)), "co": (("wall", (220, 214, 196), (60, 90, 120)), ("tile", (180, 176, 164), (150, 146, 136)), (170, 170, 164))}
w = Big("de_dam", "The Dam", """
Terrorists: the turbine hall in the valley (A) or the valve house on top of the wall (B).
Counter-Terrorists: you start on the crest. Falling down is allowed.

The freight lift is slow and everybody hears it. The drop shaft is fast, wet and one way.
""", (74, 68), k, sky="morning", frames="steel", kit=("pipes", "case", "boulder", "drums", "spool", "machine"), amb=(160, 180, 210, 64), crate_rgb=(120, 110, 90))
H = 288
w.levels = [0, H]
w.lane(0, 0, 74, 9, "va", h=672)
w.lane(0, 9, 7, 30, "va", h=672)
w.lane(67, 9, 74, 30, "va", h=672)
w.ramp("north", 0, 30, 7, 46, "va", 0, H, h=384)
w.ramp("north", 67, 30, 74, 46, "va", 0, H, h=384)
w.lane(0, 46, 74, 54, "cr", H)
w.room(4, 54, 28, 64, "cr", H)
w.room(39, 54, 44, 64, "cr", H)
w.room(54, 54, 72, 66, "co", H, 192)
w.room(12, 14, 44, 32, "tu", 0, 320)
w.room(50, 14, 62, 30, "va", 0, 672)
for r in ((18, 9, 22, 14), (36, 9, 40, 14), (22, 32, 26, 34), (38, 32, 42, 34), (44, 20, 50, 24), (62, 17, 67, 21), (54, 9, 58, 14), (54, 30, 58, 34)):
    w.door(*r, "ga", h=128)
w.lane(8, 34, 66, 38, "ga", h=128)                                    # lower gallery
w.lane(8, 40, 56, 44, "ga", 144, h=128)                               # upper gallery
w.door(4, 40, 8, 43, "ga", 144, 128) if False else None
w.ramp("east", 12, 38, 21, 40, "ga", 0, 144, h=128, steps=True)
w.ramp("west", 28, 44, 38, 46, "ga", 144, H, h=136, steps=True)
w.ramp("east", 44, 44, 54, 46, "ga", 144, H, h=136, steps=True)
w.door(30, 32, 33, 40, "ga", 144, 128)                                # balcony door of the turbine hall
w.B(28, 28.6, 130, 36, 32, 144, "ga_f", world="float")
w.B(28, 28.6, 144, 36, 28.7, 176, "strip", world="float")
w.climb("west", 27.95, 30.4, 0, 150)
# drop shaft with water, one way
w.room(57, 38, 60, 46, "ga", -40, 40 + H + 120)
w.wet(57, 38, -40, 60, 46, -6)
w.meta["pads"].append((w.X(58.5), w.Y(42), 400))
# freight lift: 3 x 8 cells, slow, loud
w.room(62, 38, 65, 46, "ga", -16, 16 + H + 130)
w.gate("lift", 62.05, 38.05, -16, 64.95, 45.95, 0, "strip", stay=6, speed=48, shut=False, lip=16 - H, dmg=0, glow=(63.5, 36, 60))
w.button("north", 60.6, 34, 56, "lift", 20, ("LIFT", "SLOW"), bg=(200, 150, 40), tex="strip")
w.button("north", 61, 46, H + 56, "lift", 20, ("LIFT", "SLOWER"), bg=(200, 150, 40), tex="strip")
w.noise_at("lift", "motor", 63.5, 42, 100, LARGE)
w.rope("south", 47.4, 32 - 18, 0, 0 + 60) if False else None
w.paper, w.blockers = "cool", ["rock", "conts", "crates"]
# keeper's house on the crest, drawn by hand
w.flat(28, 54, """
#WW#####NN####WW######
#BB..CC#....#KKKO..F.#
#BB....#....#........#
#......D....D..tt....#
#.l....D....D..tt.c..#
####DD##....####DD####
#...................P#
E....................#
E....................E
####DD####..####DD###E
#........#..#........#
#.dd.LLL.#..#.SSS.TT.#
#.c......D..D........#
#........D..D..rrr...#
#.b.o..s.#..#..rrr.R.#
##########..##########
#....................#
#.AAAA........pppp...#
#....................#
####EE##########EE####
""", z=H, radio="Water level: high. Mood: low.")
w.meta["allowed"] = 3800
w.marks = {"A": ("fish", "FISH LADDER, OUT", (80, 150, 190)), "B": ("umbrella", "DO NOT TURN", (200, 60, 60))}
w.team("T", 48, 1.2, 66, 6.8, yaw=180)
w.team("CT", 6, 55, 24, 62.5, z=H, yaw=0)
w.site("A", "TURBINES", 16, 16, 34, 28, 0, (25, 22), [-9, 10])
w.site("B", "VALVES", 56, 56, 70, 65, H, (63, 60.6), [-6, 10])
w.board("A", "south", 28, 9, 170)
w.board("A", "north", 32, 34, 90) if False else w.board("A", "east", 50, 26, 150)
w.board("B", "east", 67, 25, 170) if False else w.board("B", "west", 67, 25, 170)
w.board("B", "south", 44, 54, H + 200) if False else w.board("B", "south", 52.6, 54, H + 150)
w.B(54, 54, H, 59, 54.5, H + 192, "cr_w", world=True, top="NULL")
w.B(64, 54, H, 72, 54.5, H + 192, "cr_w", world=True, top="NULL")
# turbines
for x, y in ((18, 26), (30, 18), (38.6, 25)):
    X, Y = w.X(x), w.Y(y)
    w.solid_spots.append((X - 110, Y - 110, X + 110, Y + 110, 0))
    w.m.cyl("z", X, Y, 110, 0, 70, {**NB, "*": "green"}, 12)
    w.m.cyl("z", X, Y, 78, 70, 150, {**NB, "*": "blue"}, 12, 50)
    w.m.cyl("z", X, Y, 14, 150, 320, {**NB, "top": "NULL", "*": "metal"}, 6)
for y in (57, 60, 63):
    w.B(55, y, H, 55.6, y + 1.4, H + 60, "blue")
for x, y in ((59, 62.6), (66, 58), (67.6, 63)):
    X, Y = w.X(x), w.Y(y)
    w.m.cyl("z", X, Y, 34, H, H + 56, {**NB, "*": "metal"}, 9)
    w.m.cyl("z", X, Y, 44, H + 66, H + 74, {"*": "red"}, 10)
    w.m.cyl("z", X, Y, 7, H + 56, H + 66, {"*": "dark"}, 6)
for x in range(2, 74, 6):
    if not 27 < x < 57 and not 3 < x < 26:
        w.B(x, 53.7, H, x + 3, 53.95, H + 40, "strip")
w.climb("east", 0, 12, 0, 200) if False else None
w.put(("bigrock", 24, 4), ("truck", 40, 5), ("machine", 56, 20), ("machine", 56, 26), ("spool", 60, 28), ("tank", 14.6, 16), ("tank", 42, 30), ("bigrock", 3.4, 22), ("silo", 71, 14))
w.put(("truck", 20, 50), ("tyres", 40, 49), ("case", 57, 65), ("spool", 70, 56), z=H)
w.cover((28, 7), (12, 5), (70, 25), (52, 16), (40, 17), (22, 20), (35, 27))
w.cover((30, 51.6), (46, 48.4), (10, 48), (62, 48.4), (69, 61), z=H)
w.cover((16, 36), (47, 35.2), z=0, kit=("pipes", "case"))
w.sign("south", 14, 9, 180, ["DAM", "PLEASE DO NOT LEAN"], bg=(50, 110, 90), fg=(240, 240, 220), w=160, h=80)
w.sign("south", 58.5, 54 - 0, H + 170, ["DROP SHAFT", "FIRST STEP 288 UNITS"], bg=(200, 60, 50), fg=(255, 250, 230)) if False else None
w.sign("north", 36, 34, 100, ["GALLERY 2", "LEAKS SINCE GALLERY 1"], bg=(60, 90, 120), fg=(240, 240, 220))
w.dress(("cr",), windows=False, doors=False)
for n, q in {"valley west": (3, 14, 0), "yard": (52, 26, 0), "lower gallery": (30, 36, 0), "upper gallery": (20, 42, 144), "crest": (40, 50, H), "hall balcony": (31, 30.4, 144)}.items():
    w.place(n, *q)
import synth as sy
e = sy.t(4)
w.sounds = {"motor": (sy.fade(sy.noise(4, .08) * .7 + sy.tone(62 + 3 * sy.np.sin(e * 9), 4, "saw") * .3, .2, .6), False)}
w.finish()
