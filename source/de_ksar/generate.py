"""de_ksar: rings in rings. Desert road, courtyard (A), and the keep in the middle (B)."""
from big import *

k = {"sa": (("rock", (196, 150, 100)), ("flat", (212, 176, 122), 18), "sky"), "fo": (("wall", (190, 118, 78), (150, 82, 54)), ("flat", (196, 156, 110), 16), "sky"),
     "ke": (("wall", (214, 160, 110), (36, 104, 110), (230, 190, 90)), ("tile", (206, 180, 140), (60, 120, 124)), (96, 60, 40)), "ga": (("brick", (176, 108, 72), (130, 80, 56)), ("pave", (170, 130, 94)), (100, 66, 46))}
w = Big("de_ksar", "The Ksar", """
Terrorists: blow up the courtyard (A) or the keep inside it (B).
Counter-Terrorists: B is inside A. Watch your back.

Everything here is a circle. Whoever chases can also be chased.
""", (72, 72), k, sky="desert", sun=(255, 214, 150, 130), kit=("boulder", "pots", "ruin", "hay", "sacks", "column"), frames="stone", crate_rgb=(170, 116, 66), pal={"cloth": (180, 50, 60), "leaf": (84, 120, 52)})
w.room(0, 0, 14, 14, "sa")
w.room(3, 14, 11, 50, "sa")
w.room(3, 50, 24, 61, "sa")
w.room(24, 54, 50, 61, "sa")
w.room(48, 50, 64, 62, "sa")
w.room(53, 14, 61, 50, "sa")
w.room(40, 3, 61, 14, "sa")
w.room(14, 3, 40, 10, "sa")
# courtyard and gates
w.room(16, 16, 48, 48, "fo")
w.door(11, 34, 16, 38, "ga", h=160)
w.door(24, 10, 28, 16, "ga", h=144)
w.door(48, 20, 53, 23, "ga")
w.door(30, 48, 33, 54, "ga", h=160)
w.door(43, 48, 46, 50, "ga", h=144)
w.door(18, 48, 20, 50, "ga", h=112)
# the keep is a solid block with a hall in it
w.zones[:] = [q for q in w.zones if q != w.zones[8]]
for r in ((16, 16, 48, 23), (16, 41, 48, 48), (16, 23, 23, 41), (41, 23, 48, 41)):
    w.room(*r, "fo")
w.room(25, 25, 39, 39, "ke", 0, 320)
w.door(23, 26, 25, 29, "ke")
w.door(39, 35, 41, 38, "ke")
w.door(35, 23, 37, 25, "ke", h=112)
# wall walk along the east side, with a plank into the upper window
w.B(45, 23, 0, 48, 41, 144, "fo_w", world=True, top="fo_f")
w.ramp("south", 45, 41, 48, 47, "fo", 0, 144, room=False)
w.B(41, 30, 132, 45, 32, 144, "wood", world="float")
w.door(39, 29.5, 41, 32.5, "ke", 144, 128)
w.pipe([(11, 20), (16, 20)])
w.grate("west", 11.1, 20, 0)
w.pipe([(40, 48), (40, 54)])
w.grate("north", 40, 53.9, 0)
w.sign("west", 11, 22.4, 80, ["9WADS", "DUCK, NOT SWIM"])
w.lane(3, 66, 66, 72, "sa")
w.lane(66, 20, 72, 72, "sa")
for r in ((8, 61, 11, 66), (30, 61, 33, 66), (56, 62, 59, 66), (61, 24, 66, 27), (64, 55, 66, 58)):
    w.door(*r, "ga", h=144)
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.paper, w.blockers = "warm", ["ruin", "rock", "crates"]
w.flat(28, 10, """
#######EE######EE#######
#KKKO..............pppp#
#..................pppp#
#..tt....########......E
#..tt....#X..HHH#......E
#........D......D......#
##DD######......####DD##
#........#......#......#
#.vv..PP.###DD###..SSS.#
#.vv..............rrr..#
#.vv..............rrr..#
########EE####WW########
""", """
########################
#BB..CC#..........#BB..#
#BB....D..........D..CC#
#......D..........D..CC#
#......#..######..#....#
#......#..#dd.L#..#....#
####DD##..D....#..##DD##
#.........D....#.......#
#.::......######...TT..#
#.::...............rrr.#
#.::..P..SSS.......rrr.#
####NN####WWWW####WW####
""", radio="Sand forecast: sand.")
w.flat(11, 38, """
##########
#pppp.pp.#
#........#
#........#
####DD####
#..X..XX.#
#.....XX.#
#........#
#...tt...#
#...tt...#
#........#
###DD#####
E........#
E..HHH...#
#........E
#........E
####DD####
#kkkk....#
#........#
#....PP..#
#........E
#.X......E
#.X....G.#
##########
""", radio="Potter's hour: today we break things.")
# ---- roofs and ropes
w.kinds["roof"] = (("wall", (204, 132, 90), (160, 92, 62)), ("flat", (206, 160, 112), 16), "sky")
w.roof(28, 10, 40, 16, 256, "roof", hatch=(33.5, 14, "south"), ways=[("west", 40.05, 12, 0)], gaps=[("south", 32, 34)], lip=40, things=[("laundry", 31, 13), ("seat", 37.5, 14.5), ("chimney", 36, 11.5)], name="house roof")
w.roof(11, 38, 16, 50, 128, "roof", ways=[("east", 10.95, 46.5, 0, "rope"), ("west", 16.05, 45, 0)], gaps=[("east", 39, 41.5)], lip=40, things=[("hut", 13, 40.5), ("chimney", 14.6, 47.6), ("laundry", 13.5, 43.8)], name="potter roof")
w.team("T", 1, 1, 12, 9, yaw=45)
w.team("CT", 51, 51, 62, 60, yaw=225)
w.site("A", "COURTYARD", 16, 41, 45, 48, 0, (24, 45), [0, 7])
for r in ((3, 27, 7.5, 31), (6.5, 40, 11, 43), (44, 9, 47, 14), (57, 34, 61, 38), (27, 3, 31, 7), (38, 56, 42, 61), (22, 56.5, 25, 61), (50, 10, 54, 14), (13, 50, 17, 55)):
    w.house(*r, "sa")
w.site("B", "THE KEEP", 25, 25, 39, 39, 0, (33, 34.5), [-5, 7])
w.board("A", "north", 35, 41, 170)
w.board("B", "south", 32, 39, 170)
w.board("B", "west", 23, 34, 150)
for x, y in ((28.5, 28.5), (35.5, 28.5), (28.5, 35.5), (35.5, 35.5)):
    w.pillar(x, y, 0, 320, 30, "white", 8)
w.basin(w.X(32), w.Y(32), 60, 74, 0, 30, 24, "stone", w.add("!water", liquid((50, 130, 150)), 2), wave=1)
w.dress(("fo",), doors=True, frame=(110, 66, 40), pane=(40, 60, 70))
w.crates((26, 36), (37.5, 26), (31, 26, 64, 48), (25.2, 31))
w.crates((17, 20), (22, 16.2), (26, 21), (37, 17), (38, 17, 64, 40), (42, 21), (17, 30), (21.5, 38), (20, 44), (31, 43), (41, 46), (33, 47), (24, 42, 64, 40))
w.crates((4, 20), (9.5, 28), (3.5, 38), (9.5, 45), (18, 8.6), (32, 4), (46, 12.6), (58, 18), (54, 27), (59.5, 36), (54, 43), (44, 59), (30, 55), (14, 58), (6, 54))
w.put(("cart", 34, 8), ("tent", 9, 47), ("tent", 5, 34), ("bigrock", 55, 45), ("bigrock", 20, 8.7), ("stall", 58, 24))
for x, y in ((6, 24), (8, 42), (22, 7), (50, 6), (57, 22), (56, 40), (36, 58), (18, 57), (5, 10)):
    w.palm(x, y)
for x, y, z in ((20, 26, 0), (28, 45, 0), (43, 27, 0)):
    w.palm(x, y, z)
w.B(16, 24, 0, 18, 27, 40, "cloth")
w.sign("south", 26, 16, 170, ["KSAR", "NOT A SANDCASTLE"], bg=(60, 120, 124), fg=(255, 240, 200))
w.sign("west", 16, 36, 190, ["WEST GATE", "NO CAMELS AFTER 9"], bg=(60, 120, 124), fg=(255, 240, 200))
w.sign("south", 34, 48, 150, ["CARETAKER", "BACK IN 900 YEARS"])
# The well in the yard answers.
w.basin(w.X(20), w.Y(35), 26, 38, 0, 36, 20, "stone", "!water", wave=0)
w.button("east", 23 + .0, 24.6, 60, "well", 5, ("PULL", "ROPE")) if False else None
w.button("west", 23, 37.5, 60, "well", 5, ("ASK THE", "WELL"))
w.noise_at("well", "whoosh", 20, 35, 60)
w.say("well", "THE WELL: They went left. Or right. It is a circle, does it matter?")
w.hum("wind", 32, 57, 120)
for n, q in {"west gate": (13, 36), "south gate": (26, 13), "north gate": (31.5, 51), "east road": (57, 34), "courtyard north": (30, 45)}.items():
    w.place(n, *q)
w.place("wall walk", 46.5, 32, 144)
w.sounds = sfx("whoosh", "wind")
w.finish()
