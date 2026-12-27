"""de_carpark: a multi-storey car park. Three decks, feet under cars, and alarms that tell on you."""
from big import *

k = {"st": (("brick", (120, 104, 98), (80, 76, 74)), ("road", (70, 72, 78)), "sky"), "dk": (("wall", (150, 152, 154), (196, 160, 40), (90, 92, 96)), ("flat", (112, 114, 118), 14), (104, 106, 110)),
     "rf": (("wall", (150, 152, 154), (196, 160, 40)), ("flat", (96, 98, 104), 14), "sky"), "tn": (("tile", (190, 196, 196), (140, 150, 150)), ("plate", (104, 108, 112)), (90, 94, 98))}
w = Big("de_carpark", "The Car Park", """
Terrorists: the ticket office on the ground deck (A) or the sports car on the roof (B).
Counter-Terrorists: look under the cars. Feet do not lie. Alarms sometimes do.
Lost your car? So did everybody.
""", (76, 66), k, sky="evening" if False else "city", frames="steel", longest=4300, kit=("jersey", "tyres", "drums", "gascage"), sun=(255, 206, 170, 100), crate_rgb=(120, 100, 80))
w.levels = [0, 160, 320]
w.lane(0, 0, 76, 8, "st", h=576)
w.lane(0, 58, 76, 66, "st", h=576)
w.lane(0, 8, 7, 58, "st", h=576)
w.lane(69, 8, 76, 58, "st", h=576)
w.room(15, 15, 61, 50, "dk", 0, 144)
w.room(15, 15, 61, 50, "dk", 160, 144)
w.room(15, 15, 61, 50, "rf", 320, 256)
w.ramp("north", 15, 19, 20, 36, "dk", 0, 160, h=140)
w.ramp("south", 56, 28, 61, 45, "dk", 160, 320, h=140)
w.ramp("south", 36, 50, 40, 58, "tn", 0, 160, h=140, steps=True)
w.ramp("north", 24, 8, 28, 15, "tn", 0, 160, h=140, steps=True)
for r in ((7, 38, 15, 42), (61, 20, 69, 24), (50, 50, 54, 58), (44, 8, 48, 15)):
    w.door(*r, "tn", h=136)
# the stair well from the ground deck to the roof
w.room(44, 50, 47, 55, "tn", 0, 480)
w.B(44, 52, 144, 47, 55, 160, "tn_f", world="float")
w.climb("south", 45.5, 55, 160, 326)
w.rope("east", 44, 51, 0, 326)
w.room(19, 46, 21, 50, "dk", 160, 200, lit=False)
w.climb("east", 19, 48, 160, 326)
# walls and pillars: a car park without straight views
for x0, y0, x1, y1 in ((26, 22, 27, 32), (27, 31, 33, 32), (42, 20, 43, 29), (43, 36, 50, 37), (30, 40, 31, 47), (50, 26, 55, 27)):
    w.B(x0, y0, 0, x1, y1, 144, "dk_w", world=True, top="NULL")
for x0, y0, x1, y1 in ((22, 38, 32, 39), (33, 19, 34, 28), (44, 22, 45, 33), (48, 38, 49, 46), (24, 24, 29, 25), (36, 40, 42, 41)):
    w.B(x0, y0, 160, x1, y1, 304, "dk_w", world=True, top="NULL")
for x in (23, 38, 53):
    for y in (18, 34, 48):
        w.pillar(x, y, 0, 144, 20, "dk_w", 4)
        w.pillar(x, y, 160, 304, 20, "dk_w", 4)
w.paper, w.blockers, w.kiosks = "cool", ["bus", "conts", "kiosk"], [["TICKETS", "EAT YOUR TICKET"], ["LOST CARS", "TRY DECK 2"]]
w.marks = {"A": ("wheel", "PAY HERE. PLEASE", (220, 180, 40)), "B": ("banana", "FAST CAR, NO KEYS", (240, 210, 60))}
w.team("T", 2, 1.4, 18, 6.6, yaw=0)
w.team("CT", 58, 59.4, 74, 64.6, yaw=180)
w.site("A", "TICKET OFFICE", 32, 23, 41, 38, 0, (37, 30), [-3, 9])
w.site("B", "ROOF", 30, 24, 48, 40, 320, (40, 33), [-3, 9])
w.board("A", "north", 41.6, 8, 150) if False else w.board("A", "south", 50, 8, 150)
w.board("A", "east", 7, 36, 150)
w.board("B", "south", 22, 8, 180)
w.board("B", "north", 42, 58, 180)
# ticket office
for r in ((33, 33.6, 0, 39.6, 34, 100), (33, 34, 0, 33.4, 37.4, 100), (39.2, 35.6, 0, 39.6, 37.4, 100)):
    w.B(*r, "white", world="float")
w.glass(w.X(39.36), w.Y(34), 36, w.X(39.44), w.Y(35.6), 100, "glass", 8)
w.B(39.2, 34, 0, 39.6, 35.6, 36, "white")
# cars: ground, deck one, roof
cars = {0: ((22, 41, "blue", "x"), (29, 34.4, "red", "y"), (45, 16, "white", "y"), (47, 38.2, "yellow", "x"), (34, 16.6, "green", "x"), (56, 34, "red", "y"), (22, 26.4, "white", "x"), (52, 21.6, "blue", "x"), (33, 43, "white", "x")),
        160: ((24, 42, "green", "y"), (36, 34, "blue", "y"), (47, 17, "red", "x"), (50, 33, "white", "y"), (28, 33.4, "yellow", "x"), (37, 22, "red", "x"), (22, 28, "blue", "x"), (43, 43, "white", "x")),
        320: ((39, 30.4, "red", "x"), (26, 19, "white", "y"), (47, 42, "blue", "x"), (22, 40, "yellow", "x"), (35, 44, "green", "y"), (50, 24, "white", "x"), (32, 30, "blue", "y"))}
for z, row in cars.items():
    for x, y, c, a in row:
        w.car(x, y, c, a, z)
w.after(flats.thing, w, 320, "hut", 25, 34)
w.after(flats.thing, w, 320, "vent", 44, 27)
w.after(flats.thing, w, 320, "watertank", 53, 45)
w.after(flats.thing, w, 320, "hut", 41, 19.6)
for q in ((15, 15, 61, 15.12), (15, 49.88, 43.6, 50), (47.4, 49.88, 61, 50), (15, 15, 15.12, 50), (60.88, 15, 61, 28)):
    w.B(q[0], q[1], 320, q[2], q[3], 356, "strip")
# alarms: walk too close and that car tells everybody
for i, (x, y, z) in enumerate(((22, 41, 0), (47, 38.2, 0), (36, 34, 160), (47, 17, 160), (22, 40, 320), (50, 24, 320))):
    t = f"alarm{i}"
    w.zone_later("trigger_multiple", x - .5, y - .5, z, x + 3, y + 3, z + 40, target=t, wait=14)
    w.noise_at(t, "alarm", x + 1, y + 1, z + 50, LARGE)
w.button("south", 34, 15, 56, "alarm3", 14, ("LOST", "CAR?"), bg=(40, 60, 110))
w.button("north", 32, 58, 56, "alarm1", 14, ("HONK", "HONK"), bg=(40, 60, 110))
w.sign("south", 30, 8, 170, ["CAR PARK", "FULL SINCE 1999"], bg=(196, 160, 40), fg=(30, 30, 34), w=160, h=80)
w.sign("west", 61, 40, 100, ["MAX HEIGHT", "BUNNYHOP: NO"], bg=(196, 160, 40), fg=(30, 30, 34))
w.sign("east", 15, 44, 260, ["DECK 1", "NOT YOUR DECK"], bg=(196, 160, 40), fg=(30, 30, 34))
w.put(("truck", 40, 62), ("bigcrate", 30, 4), ("tyres", 3, 30), ("spool", 72, 34), ("truck", 3.4, 50, 1), ("jersey", 60, 4))
w.cover((52, 5), (3, 20), (72, 16), (72, 48), (20, 62))
w.dress(("st",), frame=(80, 70, 64), pane=(140, 150, 130))
for n, q in {"south street": (36, 4, 0), "north street": (30, 62, 0), "west street": (3.5, 34, 0), "east street": (72, 40, 0), "deck one": (40, 26, 160), "roof corner": (57, 18, 320)}.items():
    w.place(n, *q)
import synth as sy
e = sy.t(3)
w.sounds = {"alarm": (sy.fade(sy.tone(900 + 500 * (sy.np.sin(2 * sy.np.pi * 2.2 * e) > 0), 3, "square") * .3, .02, .2), False)}
w.finish()
