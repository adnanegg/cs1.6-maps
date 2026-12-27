"""de_powercut: a salt mine under the ground. Two switches turn off every lamp for 15 seconds."""
from big import *

k = {"sa": (("rock", (232, 214, 208)), ("flat", (206, 188, 184), 18), (214, 200, 200)), "pi": (("rock", (226, 168, 158)), ("flat", (200, 160, 154), 18), (210, 170, 168)), "gr": (("rock", (168, 176, 192)), ("flat", (150, 156, 170), 18), (140, 148, 164)),
     "tu": (("plank", (110, 80, 56)), ("plate", (120, 116, 112)), (84, 66, 50)), "di": (("wall", (236, 226, 206), (120, 70, 50), (200, 150, 80)), ("tile", (220, 200, 180), (150, 90, 76)), (200, 186, 168))}
w = Big("de_powercut", "The Power Cut", """
Terrorists: the crystal hall (north) or the miners' canteen (south).
Counter-Terrorists: remember where the walls are.
Two main switches turn off ALL lamps for 15 seconds. Only the green emergency lights stay.
""", (74, 70), k, sky="black", sun=(0, 0, 0, 0), amb=(0, 0, 0, 0), frames="timber", kit=("boulder", "cart", "case", "sacks", "cask", "gascage"), lamp=(255, 226, 180), pal={"stone": (226, 206, 200)})
w.meta["flicker"] = True
w.mains = "mains"
w.room(0, 24, 12, 38, "sa", 0, 224)
w.room(16, 26, 28, 40, "pi", 0, 256)
w.door(12, 30, 16, 34, "tu", h=144)
w.room(32, 20, 50, 36, "gr", 0, 320)
w.door(28, 30, 32, 33, "tu", h=144)
w.lane(14, 46, 54, 52, "sa", h=224)
w.door(20, 40, 23, 46, "tu", h=144)
w.room(2, 6, 10, 12, "pi", 0, 208)
w.lane(10, 6, 36, 12, "pi", h=208)
w.door(4, 12, 7, 24, "tu", h=144)
w.room(22, 56, 42, 70, "gr", 0, 300)
w.door(36, 52, 39, 56, "tu", h=144)
w.room(40, 0, 60, 14, "di", 0, 256)
w.door(36, 7, 40, 10, "tu", h=144)
w.room(58, 44, 74, 56, "sa", 0, 224)
w.door(54, 47, 58, 50, "tu", h=144)
w.lane(62, 6, 68, 44, "gr", h=208)
w.door(60, 8, 62, 11, "tu", h=144)
w.door(44, 14, 47, 20, "tu", h=144)
w.door(50, 28, 62, 31, "tu", h=144)
w.lane(3, 42, 9, 64, "pi", h=208)
w.door(5, 38, 8, 42, "tu", h=144)
w.door(9, 58, 22, 61, "tu", h=144)
w.lane(46, 60, 70, 66, "pi", h=208)
w.door(42, 62, 46, 65, "tu", h=144)
w.door(63, 56, 66, 60, "tu", h=144)
w.door(40, 36, 43, 46, "tu", h=144)
w.room(16, 16, 28, 22, "sa", 0, 192)
w.door(20, 12, 23, 16, "tu")
w.door(22, 22, 25, 26, "tu")
w.pipe([(28, 18), (36, 18), (36, 20)])
w.grate("west", 28.1, 18, 0)
w.sign("west", 28, 20.4, 80, ["9WADS", "PEPPER MINE"], bg=(60, 70, 50), fg=(210, 230, 150))
w.marks = {"A": ("bulb", "OUT OF ORDER", (250, 220, 90)), "B": ("ladle", "MORE SALT?", (120, 150, 180))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)

w.paper, w.blockers = "wood", ["rock", "crates", "logs"]
w.flat(50, 14, """
#####EE##########EE#####
#......................#
#.AAAAAA........AAAAAA.#
#......................#
#####DD###....###DD#####
#........#....#........#
#.BB..BB.#....#.BB..BB.#
#.BB..BB.D....D.BB..BB.#
#........D....D........#
#.CC..CC.#....#.CC..CC.#
####DD####....####DD####
E......................#
E......................E
#......................E
####DD####....####DD####
#........#....#........#
#.KKKKO..#....#.b.b.o..#
#........D....D.b.b....#
#..tttt..D....D........#
#..tttt..#....#.s.s....#
#........#....#........#
####DD####....####DD####
#......................#
#...SSS...RR...SSS.....#
#......................#
#...P..............P...#
#......................#
#####EE##########EE#####
""", radio="Salt price up. Taste the same.")
w.flat(28, 36, """
###EE############EE#####
#......#........#......#
#.kkkk.D........D.pppp.#
#......D........D......#
#......#..XX....#.pppp.#
#..G.G.#..XX....#......E
####DD######DD#####DD##E
#......................#
#......................#
#####DD####..####DD#####
#.........#..#.........#
#..X...XX.D..D..MM.MM..#
#.XX......D..D.........#
#.........#..#....b.b..#
E.........#..#....b.b..#
E..pppp...#..#.........#
#####DD####..####DD#####
#......................#
#......................#
########################
""")
w.team("T", 1, 25, 11, 37, yaw=0)
w.team("CT", 60, 45, 73, 55, yaw=180)
w.site("A", "CRYSTAL HALL", 22, 56, 42, 70, 0, (31, 63), [0, 9])
w.site("B", "CANTEEN", 40, 0, 60, 14, 0, (50, 7), [0, 9])
w.board("A", "north", 33, 46, 130)
w.board("A", "south", 32, 70, 160)
w.board("B", "north", 50, 0, 150)
w.board("B", "south", 32, 12, 120)
w.add("crys", noisy(64, 64, (214, 226, 246), 14), 1.5)
# crystals, salt pillars, brine lake, long tables
for i, (x, y) in enumerate(((25, 67), (39.6, 67.6), (39, 59), (24.6, 58.4), (35, 66))):
    for a, b, h in ((0, 0, 190), (.5, .3, 120), (-.5, .35, 90)):
        w.m.cyl("z", w.X(x + a), w.Y(y + b), 24, 0, h, {**NB, "*": "crys"}, 5, 4)
for x, y in ((36, 24), (46, 24), (46, 32), (20, 31), (24, 36), (66, 48), (68, 52)):
    w.pillar(x, y, 0, 320 if 32 < x < 50 else 256 if x < 32 else 224, 46, "stone", 7)
w.basin(w.X(40), w.Y(28), 150, 166, 0, 26, 20, "stone", w.add("!water", liquid((120, 190, 190)), 2), n=10, wave=1)
for y in (3.4, 10.4):
    w.table(43, y, 48, y + 1.1)
    w.table(52, y, 57, y + 1.1)
w.button("east", 16, 38, 56, "power", 26, ("MAIN", "SWITCH"))
w.button("west", 68, 26, 56, "power", 26, ("MAIN", "SWITCH"))
w.after(w.plan, "power", mains=[0, 15], p_off=0, p_on=15)
w.noise_at("p_off", "powerdown", 38, 30, 120, EVERYWHERE)
w.noise_at("p_on", "buzz", 38, 30, 120, EVERYWHERE)
w.after(w.say, "p_off", "POWER CUT. Count to 15 and do not panic.", everyone=True)
w.cover((18, 20), (26, 17.4), (34, 34), (48, 21.6), (38, 34.6), (26.4, 28), (17.4, 27.4), (2, 7.4), (1.4, 36), (28, 57.4), (30, 68.6), (59, 2), (41.4, 12.6), (55, 12.8), (72, 45.4))
w.mains = None
for x, y in ((31, 57.2), (50, 12.8), (6, 25), (66, 55), (34, 49), (41, 21), (65, 24), (22, 9), (6, 53), (22, 39)):
    w.lamp_at(x, y, 120, 60, (70, 255, 130))
w.mains = "mains"
w.sign("east", 16, 34.8, 170, ["SAVE ENERGY", "FOR 15 SECONDS"], bg=(40, 60, 90), fg=(255, 240, 160))
w.sign("north", 27, 46, 140, ["SALT MINE", "TASTE THE WALL"], bg=(40, 60, 90), fg=(255, 240, 160))
w.sign("west", 68, 18, 140, ["CANTEEN", "EVERYTHING IS SALTY"], bg=(40, 60, 90), fg=(255, 240, 160))
for n, q in {"pink cave": (22, 33), "brine lake": (34.6, 27), "north gallery": (30, 49), "south gallery": (18, 9), "east shaft": (65, 32), "west drift": (6, 52), "tool room": (22, 19)}.items():
    w.place(n, *q)
w.sounds = {**sfx("buzz"), "powerdown": (synth.fade(synth.tone(synth.np.interp(synth.t(1.6), [0, 1.6], [190, 30]), 1.6, "saw") * .5, .01, .3), False)}
w.finish()
