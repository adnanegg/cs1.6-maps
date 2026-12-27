"""de_twinships: two cargo ships side by side. The gangways between them can be destroyed."""
from big import *

k = {"qu": (("plate", (120, 128, 134), (100, 90, 80)), ("pave", (138, 138, 136), (90, 90, 92)), "sky"), "se": (("plate", (44, 60, 76), (120, 60, 44)), ("flat", (60, 84, 88)), "sky"), "de": (("plate", (170, 58, 48), (90, 36, 32)), ("plank", (136, 112, 84)), "sky"),
     "ho": (("plate", (104, 60, 50), (70, 36, 30)), ("plate", (96, 100, 104), (110, 66, 40)), (56, 60, 66)), "dg": (("plate", (50, 96, 140), (30, 50, 80)), ("plank", (126, 118, 100)), "sky")}
w = Big("de_twinships", "Twin Ships", """
Terrorists: the cargo hold of the red ship, or the open deck of the blue ship.
Counter-Terrorists: there are three gangways between the ships. Two of them break.
Whoever goes swimming needs a ladder.
""", (80, 72), k, longest=4600, sky="green", sun=(255, 244, 224, 110), amb=(160, 196, 230, 64), angle=200, frames="steel", kit=("spool", "drums", "bigcrate", "gascage", "case"), pal={"cloth": (220, 160, 50)}, skyrgb=(170, 200, 224))
D = -208
w.lane(-3, -3, 83, 4, "qu")
w.lane(-3, 68, 83, 75, "qu")
w.lane(-3, 4, 4, 68, "qu")
w.lane(76, 4, 83, 68, "qu")
for r in ((22, 4, 27, 7), (52, 4, 57, 7), (28, 65, 33, 68), (47, 65, 52, 68), (4, 33, 8, 38), (72, 29, 76, 34)):
    w.room(*r, "qu")
# sea around the ships
for r in ((8, 7, 72, 13), (8, 59, 72, 65), (8, 13, 20, 59), (36, 13, 44, 59), (60, 13, 72, 59)):
    w.noblock.append(w.room(*r, "se", -128, 128 + 384))
    w.wet(r[0], r[1], -128, r[2], r[3], -52, rgb=(40, 90, 110), amount=170, wave=4)
for i, (x, d) in enumerate(((20, "de"), (44, "dg"))):
    w.room(x, 13, x + 16, 59, d)
    w.room(x + 2, 16, x + 14, 57, "ho", D, 176)
w.ramp("north", 31, 28, 34, 40, "de", D, 0)
w.ramp("north", 22, 44, 25, 56, "de", D, 0)
w.ramp("south", 46, 18, 49, 30, "dg", D, 0)
w.ramp("south", 55, 38, 58, 50, "dg", D, 0)
w.pipe([(34, 22), (40, 22), (40, 34), (46, 34)], z=D)
# gangways: quay to ship and ship to ship
for x0, y0, x1, y1 in ((23, 7, 26, 13), (53, 7, 56, 13), (29, 59, 32, 65), (48, 59, 51, 65), (8, 34, 20, 37), (60, 30, 72, 33), (36, 34, 44, 37)):
    w.B(x0, y0, -12, x1, y1, 0, "wood", world="float")
for i, (y0, y1) in enumerate(((17, 20), (51, 54))):
    w.weak(36, y0, -12, 44, y1, 0, "wood", f"gang{i}", health=170, material=1)
    w.noise_at(f"gang{i}", "crash", 40, y0 + 1, 20, EVERYWHERE)
    w.say(f"gang{i}", ("SOUTH", "NORTH")[i] + " gangway is now a swimming lesson.", everyone=True)
for side, x, y in (("south", 28.5, 65), ("south", 47.5, 65), ("north", 22.5, 7), ("north", 52.5, 7), ("east", 8, 33.5), ("west", 72, 29.5), ("east", 36, 27), ("west", 44, 44), ("west", 20, 46), ("east", 60, 22)):
    w.climb(side, x, y, -128, 4)
w.meta["allowed"] = 5400
w.marks = {"A": ("fish", "SMELLS FINE", (90, 150, 180)), "B": ("anchor", "HEAVY. TRUST ME", (40, 80, 130))}
w.team("T", 33, -2.4, 47, 2, yaw=90, cols=8)
w.team("CT", 33, 70, 47, 74.4, yaw=270, cols=8)
w.site("A", "RED HOLD", 22, 16, 34, 43, D, (26, 24), [-6, 8])
w.site("B", "BLUE DECK", 44, 38, 60, 59, 0, (51, 46), [0, 9])
w.board("A", "north", 28, 16, -110)
w.board("A", "south", 25, 75, 160)
w.board("B", "north", 57, -3, 170)
# superstructures and containers on deck
for x, t in ((20, "white"), (44, "white")):
    y = 25 if x == 20 else 32
    w.house(x + 5, y, x + 11, y + 5, "qu")
    w.m.cyl("z", w.X(x + 8), w.Y(y + 6.4), 34, 0, 300, {**NB, "*": "yellow"}, 10, to=w.m.world)
w.cont(21, 40, "red", "y")
w.cont(27, 47, "yellow", "x", l=4)
w.cont(30, 18, "green", "y", l=4)
w.cont(45.4, 15, "orange", "x", l=4)
w.cont(54, 24, "blue", "x", l=4)
w.cont(46, 53, "red", "x", l=4)
w.cont(46, 53.2, "green", "x", l=3, z=120)
w.cont(62, -2, "blue", "x")
w.cont(14, 72.6, "orange", "x")
w.B(52.5, 41.2, 0, 55, 42.4, 60, "blue")
w.cover((22, 15), (34, 45), (27, 38), (34.6, 57), (45.6, 28), (58, 20), (52, 35), (46, 47), (58, 57), (56.6, 52))
w.cover((24, 32), (31, 24), (28, 38), (32, 53), (29, 48), (24, 19), (50, 40), (55, 22), (52, 53), (48, 45), (56, 33), (51, 32), z=D)
w.sign("south", 40, 75, 170, ["HARBOUR", "NO DIVING. DIVE."], bg=(40, 80, 130), fg=(255, 255, 255))
w.sign("north", 28, -3, 170, ["RED SHIP", "SAILS TOMORROW"], bg=(170, 58, 48), fg=(255, 250, 240))
w.sign("north", 51, -3, 170, ["BLUE SHIP", "ALSO TOMORROW"], bg=(50, 96, 140), fg=(255, 250, 240))
w.button("south", 26.5, 25, 56, "foghorn", 9, ("FOG", "HORN"))
w.noise_at("foghorn", "foghorn", 28, 30, 200, EVERYWHERE)
w.say("foghorn", "CAPTAIN: Who touched it? WHO?", everyone=True)
w.hum("stream", 40, 40, -40, LARGE, 4)
for n, q in {"west quay": (1, 42), "east quay": (79, 40), "red deck": (28, 35), "blue deck": (52, 28), "middle gangway": (40, 35.5)}.items():
    w.place(n, *q)
w.place("blue hold", 52, 45, D)
w.sounds = {**sfx("crash", "stream"), "foghorn": (fx.horn((55, 82, 110), 3.2), False)}
w.levels = [0, D]
w.finish()
