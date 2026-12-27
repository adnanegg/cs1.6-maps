"""de_watchtower: site A stands exactly above site B. A ring street runs around the tower, bridges reach the upper floor."""
from big import *

S = ("wall", (206, 172, 124), (150, 104, 66), (90, 60, 40))
k = {"st": (S, ("pave", (168, 146, 114)), "sky"), "tw": (("brick", (176, 138, 96), (120, 92, 66)), ("tile", (196, 178, 146), (150, 116, 84)), (110, 84, 60)),
     "te": (("wall", (226, 206, 168), (60, 120, 130), (40, 80, 90)), ("tile", (190, 160, 120), (170, 130, 96)), "sky"), "in": (("wall", (190, 160, 130), (120, 70, 50)), ("plank", (120, 84, 54)), (90, 66, 48))}
w = Big("de_watchtower", "The Watchtower", """
Terrorists: blow up the lookout (A) or the store right below it (B).
Counter-Terrorists: listen to the ceiling.

The floor of A is weak in the middle. Shoot it, fall into B.
""", (69, 54), k, sky="morning", frames="arch", longest=4100, kit=("carpets", "pots", "cask", "crate", "cart", "stall"), pal={"cloth": (40, 110, 120)})
# ring street
w.room(14, 14, 20, 48, "st")
w.room(14, 42, 50, 48, "st")
w.room(44, 14, 50, 48, "st")
w.room(14, 14, 50, 20, "st")
# starts
w.room(0, 24, 10, 38, "st", h=320)
w.door(10, 29, 14, 32, "st")
w.room(2, 12, 10, 24, "st", h=320)
w.door(10, 15, 14, 18, "st")
w.room(54, 46, 64, 60, "te", 208, 320)
# tower
w.room(23, 23, 41, 39, "tw", 0, 176)
w.room(23, 23, 41, 39, "tw", 208, 224)
w.room(30, 29, 34, 33, "tw", 176, 32, lit=False)
w.door(20, 26, 23, 29, "tw")
w.door(20, 35, 23, 37, "tw")
w.door(30, 20, 33, 23, "tw")
w.door(41, 33, 44, 36, "tw")
w.door(34, 39, 37, 42, "tw")
# stairs inside the tower wall: from B up to A
w.room(41, 24, 43, 27, "tw", 0, 128, lit=False)
w.room(37.5, 23, 39, 24.5, "tw", 176, 32, lit=False)
w.climb("south", 38.25, 24.5, 0, 214)
# terraces and bridges to A
w.room(24, 50, 54, 55, "te", 208, 320)
w.door(29, 48, 32, 50, "te", 208)
w.B(29, 42, 196, 32, 48, 208, "wood", world="float")
w.door(29, 39, 32, 42, "tw", 208)
w.room(24, 6, 44, 12, "te", 208, 320)
w.door(38, 12, 41, 14, "te", 208)
w.B(38, 14, 196, 41, 20, 208, "wood", world="float")
w.door(38, 20, 41, 23, "tw", 208)
w.ramp("east", 10, 7, 24, 10, "in", 0, 208)
w.room(4, 7, 10, 12, "st", h=320)
w.ramp("south", 45, 8, 49, 14, "in", 0, 128)
w.ramp("west", 44, 5, 49, 8, "in", 128, 208)
w.ramp("north", 54, 34, 58, 46, "in", 0, 208)
w.door(50, 35, 54, 38, "in")
w.sewer((5.25, 18.9, 27.2, 21.1), (25, 21.1, 27.2, 29))
w.shaft(6.2, 20, -192, 0, "north")
w.shaft(26.1, 28, -192, 0, "south")
w.sign("east", 2, 20, 90, ["9WADS", "SMELLS LIKE B"], bg=(60, 70, 50), fg=(210, 230, 150))
w.meta["contact"] = 4.5
# market in the east, lane in the north, back road in the south
w.lane(56, 8, 69, 31, "st")
w.door(50, 24, 56, 27, "in", h=144)
w.door(50, 15, 56, 18, "in", h=144)
w.ramp("north", 60, 31, 64, 46, "in", 0, 208)
w.lane(2, 38, 8, 56, "st")
w.room(8, 50, 20, 56, "st")
w.door(16, 48, 19, 50, "st", h=144)
w.room(20, 51, 22.5, 54, "in", 0, 384)
w.climb("west", 22.5, 52.5, 0, 214)
w.door(22.5, 51, 24, 54, "te", 208)
w.room(4, -6, 10, 7, "st")
w.lane(10, -6, 56, 0, "st")
w.room(56, -6, 62, 2, "st")
w.door(58, 2, 61, 8, "in", h=144)
w.meta["near"] = True
w.marks = {"A": ("teapot", "TEA UPSTAIRS", (60, 150, 160)), "B": ("boot", "SHOES OFF", (150, 90, 50))}
w.meta["budget"] = 900
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.paper, w.blockers, w.kiosks = "warm", ["kiosk", "crates", "ruin"], [["LOST GOATS", "FOUND GOATS"], ["TICKETS", "TOWER IS SHUT"]]
w.flat(8, 38, """
############
#AAAA..kkk.#
#..........#
#..........E
E..........E
E..tt......#
#..tt..P...#
####DD######
#....#KKKOF#
#.vv.#.....#
#.vv.D.....#
#.vv.D..tt.#
#.vv.#..tt.#
#....#.....#
##DD####DD##
E..........#
E..........E
#RR........E
####DD######
#.X.....X..#
#.XX...XX..#
#..........#
#..........#
############
""", """
############
#BB..BB..BB#
#BB..BB..BB#
W..........W
W..........W
#CC......CC#
#..........#
###DD#######
#......#b.o#
#.::...#b..#
#.::...D...#
#.::...D...#
#.::...#..s#
#......#####
###DD###dd$#
#......#...W
W......D...W
W.SSS..D...#
#......#LLL#
####DD######
#.TT....SSS#
#...rrr....#
#...rrr....#
############
""", radio="Tower guard: nothing to see. Everything seen.")
# ---- roofs and ropes
w.kinds["roof"] = (("wall", (200, 164, 116), (140, 96, 60)), ("pave", (176, 150, 112)), "sky")
w.roof(8, 38, 14, 50, 256, "roof", hatch=(10.5, 43, "south", "rope"), ways=[("west", 14.05, 45, 0)], gaps=[("east", 39, 41)], lip=44, things=[("scope", 12.5, 39.4), ("seat", 10, 48.6), ("chimney", 12.4, 47)], name="barracks roof")
w.team("T", 1, 25, 7, 37, yaw=0)
w.team("CT", 55, 48, 63, 58, z=208, yaw=180)
w.site("A", "LOOKOUT", 23, 23, 41, 39, 208, (26, 35), [2, 9])
w.site("B", "STORE", 23, 23, 41, 39, 0, (28, 33), [-9, 6])
w.weak(30, 29, 192, 34, 33, 208, "wood", "hole", health=90, material=1, bottom="wood")
w.noise_at("hole", "crash", 32, 31, 190)
w.say("hole", "The floor of A is gone. B has a skylight now.", everyone=True)
w.board("A", "south", 28, 39, 330)
w.board("B", "south", 27, 39, 110)
w.board("A", "west", 14 + 36, 24, 300)
for x, y in ((25, 25), (36, 36), (39, 29), (24, 32)):
    w.pillar(x, y, 0, 176, 22, "stone")
w.dress(("st", "te"))
w.crates((33, 24), (34, 24, 48, 48), (24.2, 37), (36, 30), (27, 31))
w.crates((24, 24), (36, 34), (37, 34, 48, 40), (25, 30), (35, 25), z=208)
w.crates((15, 22), (18.5, 33), (15, 40), (25, 46.5), (39, 43), (44.5, 40), (48.5, 28), (45, 18), (28, 15), (36, 18.5), (22, 14.2, 64, 40))
w.put(("tower", 47, 25), ("stall", 21.5, 44.5), ("bigcrate", 47, 46), ("cart", 32, 15.4))
w.crates((30, 51), (44, 53), (30, 9), (36, 6.3), (60, 47), z=208)
w.crates((3, 14), (8, 20), (0.3, 24.3))
w.sign("west", 14, 36, 140, ["TOWER", "TEA UP, SHOES DOWN"])
w.sign("east", 14, 25, 140, ["WAY OUT", "VIA THE BRIDGE"])
w.sign("south", 34, 42 - .001 if False else 48, 150, ["BRIDGE HOUSE", "MIND YOUR HEAD"])
w.sign("north", 34, 14, 150, ["CARPETS", "THEY DO NOT FLY"])
for x, y in ((17, 21), (47, 44), (30, 17)):
    w.palm(x, y)
w.hang(w.X(20.6), w.Y(26), w.X(20.65), w.Y(29), 60, 128, "cloth")
for n, q in {"west street": (17, 30), "north street": (30, 45), "east street": (47, 30), "south street": (30, 17)}.items():
    w.place(n, *q)
w.place("north bridge", 30.5, 45, 208)
w.place("south terrace", 34, 9, 208)
w.sounds = sfx("crash")
w.finish()
