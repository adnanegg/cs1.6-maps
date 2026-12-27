"""de_rooftops: an old medina with three storeys of war: roofs, alleys and the drains below."""
from big import *

k = {"al": (("wall", (240, 236, 226), (60, 110, 170), (30, 70, 130)), ("pave", (170, 168, 164)), "sky"), "sq": (("wall", (236, 214, 178), (60, 110, 170)), ("tile", (206, 200, 188), (90, 140, 180)), "sky"),
     "ry": (("wall", (246, 242, 234), (220, 170, 70)), ("flat", (222, 216, 204), 10), "sky"), "rb": (("wall", (236, 214, 178), (60, 110, 170)), ("tile", (196, 110, 80), (180, 96, 70)), "sky"), "in": (("wall", (236, 226, 206), (60, 110, 170), (200, 160, 80)), ("tile", (190, 170, 150), (60, 100, 140)), (150, 110, 76))}
w = Big("de_rooftops", "The Rooftops", """
Terrorists: the pigeon loft on the western roofs (A), or the dye court in the middle of the medina (B).
Counter-Terrorists: whoever owns the roofs sees everything. Whoever owns the drains is never seen.
The awnings are only cloth: jump and you fall straight through.
""", (74, 66), k, sky="morning", longest=4150, frames="arch", kit=("pots", "carpets", "cart", "cask", "sacks", "stall"), pal={"cloth": (200, 60, 70), "leaf": (90, 140, 70)}, crate_rgb=(160, 116, 70))
w.levels = [0, 224]
w.meta["allowed"] = 5300
# alleys: crooked on purpose
for r in ((0, 0, 30, 6), (26, 6, 31, 18), (30, 0, 74, 5), (0, 6, 5, 34), (5, 22, 26, 26), (22, 26, 26, 44), (0, 34, 7, 62), (7, 40, 22, 44), (7, 57, 40, 62), (36, 47, 40, 57), (40, 58, 74, 66), (68, 5, 74, 30), (64, 30, 69, 58), (46, 12, 68, 16), (43, 5, 47, 22), (50, 44, 64, 48), (46, 44, 50, 58)):
    w.lane(*r, "al", h=448)
w.room(31, 22, 50, 40, "sq", 0, 448)                                   # dye court
for r in ((26, 30, 31, 33), (50, 28, 54, 31), (36, 40, 39, 47), (38, 18, 41, 22), (31, 14, 43, 17)):
    w.door(*r, "in", h=144)
w.room(54, 20, 62, 40, "in", 0, 160)                                   # covered market
w.door(56, 16, 59, 20, "in", h=144)
w.door(62, 32, 64, 35, "in", h=144)
w.door(57, 40, 60, 44, "in", h=144)
# drains
D = -192
w.sewer((28, 9, 30, 29), (30, 27, 40, 29), (38, 29, 40, 52), (10, 24, 28, 26) if False else (12, 23, 28, 25), z=D)
w.shaft(29, 10, D, 0, "north")
w.shaft(39, 51, D, 0, "south")
w.shaft(13, 24, D, 0, "east")
w.shaft(39, 36, D, 0, "north")
# roofs: every block has its own height
R = [(5, 6, 26, 22, 208, "ry"), (7, 26, 22, 40, 240, "rb"), (7, 44, 36, 57, 224, "ry"), (31, 5, 43, 14, 208, "rb"), (47, 16, 54, 28, 192, "ry") if False else (50, 16, 54, 28, 224, "ry"), (47, 5, 68, 12, 240, "ry"), (40, 48, 46, 58, 240, "rb") if False else (40, 47, 46, 58, 240, "rb"), (50, 48, 64, 58, 208, "ry"), (54, 20, 62, 40, 224, "rb"), (62, 16, 68, 30, 224, "ry")]
import flats
paths = {0: dict(ways=[("north", 12, 5.95, 0)], gaps=[("east", 10, 13), ("north", 10, 14)], things=[("laundry", 10, 13), ("watertank", 22, 9), ("dish", 18, 19), ("chimney", 8, 17), ("ac", 15, 9.4)]),
         1: dict(ways=[("west", 22.05, 36, 0, "rope")], gaps=[("south", 10, 14), ("north", 11, 15), ("east", 28, 31)], things=[("hut", 16, 36.6), ("seat", 9.4, 28.4), ("dish", 20, 28), ("chimney", 9, 37)]),
         2: dict(ways=[("east", 6.95, 50, 0), ("south", 28, 57.05, 0)], gaps=[("south", 11, 15), ("east", 52, 55)], things=[("laundry", 14, 48), ("laundry", 20, 53, 1), ("watertank", 30, 47), ("vent", 25, 47), ("chimney", 33, 54)]),
         3: dict(ways=[("west", 43.05, 11, 0)], gaps=[("west", 9, 12), ("east", 7, 9.5)], things=[("ac", 35, 7), ("laundry", 37, 11)]),
         4: dict(gaps=[("south", 50.5, 53), ("east", 20, 28), ("west", 24, 27)], things=[("chimney", 51.2, 18.6)]),
         5: dict(ways=[("south", 60, 12.05, 0, "rope")], gaps=[("west", 7, 9.5), ("north", 50.5, 53), ("north", 63, 66)], things=[("watertank", 55, 8), ("hut", 63.6, 7), ("vent", 58, 10.6)]),
         6: dict(gaps=[("west", 52, 55), ("east", 50, 53)], things=[("chimney", 43, 56), ("seat", 43, 49)]),
         7: dict(ways=[("west", 64.05, 54, 0)], gaps=[("west", 50, 53), ("south", 57, 60)], things=[("laundry", 57, 54), ("ac", 53, 56), ("ac", 61, 50.4), ("dish", 62.6, 56)]),
         8: dict(gaps=[("west", 20, 28), ("east", 20, 30), ("north", 57, 60)], things=[("vent", 58, 25), ("hut", 57, 34), ("seat", 60.6, 31)]),
         9: dict(gaps=[("west", 20, 30), ("south", 63, 66)], ways=[("west", 68.05, 21, 0)], things=[("chimney", 66.4, 27), ("ac", 64, 18)])}
for i, (x0, y0, x1, y1, z, kd) in enumerate(R):
    flats.roof(w, x0, y0, x1, y1, z, kd, name=f"roof {i + 1}", **paths[i])
# planks and arches over the alleys: (x0, y0, x1, y1, z)
for x0, y0, x1, y1, z in ((26, 10.6, 31, 12.4, 208), (11, 22, 12.6, 26, 224), (12, 40, 13.6, 44, 232), (36, 52.6, 40, 54.2, 232), (46, 50.6, 50, 52.2, 224), (43, 7.4, 47, 9, 224), (51, 12, 52.6, 16, 232), (63.6, 12, 65.2, 16, 232), (57.6, 40, 59.2, 48, 216), (22, 28.6, 31, 30.2, 232)):
    w.B(x0, y0, z - 10, x1, y1, z, "wood", world="float")
w.B(31, 26, 214, 34, 32, 224, "wood", world="float")
w.rope("east", 31, 27, 0, 226) if False else w.climb("east", 31, 25, 0, 230)
w.ramp("south", 41, 31, 44, 40, "sq", 0, 128, room=False)
w.B(41, 29, 0, 50, 31, 128, "sq_w", top="sq_f")
w.B(47, 24.4, 0, 50, 29, 160, "sq_w", top="sq_f")
w.B(47.2, 22, 0, 50, 24.4, 192, "sq_w", top="sq_f")
w.ramp("west", 14, 26.4, 21, 29, "rb", 240, 304, room=False) if False else None
w.blockers, w.kiosks = ["shed", "kiosk", "crates"], [["PIGEONS", "USED"], ["MINT TEA", "FROM ABOVE"]]
w.marks = {"A": ("egg", "PIGEON HOTEL", (110, 150, 190)), "B": ("sock", "WAS WHITE", (200, 60, 110))}
w.team("T", 50, .8, 66, 4.6, yaw=180, cols=8)
w.team("CT", 44, 59, 62, 65, yaw=180)
w.site("A", "PIGEON LOFT", 8, 45, 30, 56, 224, (17, 50.6), [-3, 13])
w.site("B", "DYE COURT", 32, 23, 46, 38, 0, (36, 33), [-3, 10])
w.board("A", "north", 20, 57, 180) if False else w.board("A", "south", 24, 44, 170)
w.board("A", "west", 7, 53, 170)
w.board("B", "west", 31, 36.4, 180) if False else w.board("B", "west", 50, 36, 180)
w.board("B", "south", 48, 48, 0) if False else w.board("B", "north", 52, 12, 170)
for x, y, c in ((33.6, 24.4, "red"), (37.4, 24.2, "blue"), (34, 28, "yellow"), (39, 28.4, "green"), (43, 25, "red"), (45.4, 34.6, "blue")):
    X, Y = w.X(x), w.Y(y)
    w.m.cyl("z", X, Y, 60, 0, 34, {**NB, "*": "stone", "top": "NULL"}, 10)
    w.m.cyl("z", X, Y, 60, 34, 36, {"*": "stone", "top": c, "bottom": "NULL"}, 10, to=w.m.small)
aw = []
for x0, y0, x1, y1, z, c in ((5, 12, 0, 0, 0, ""),)[:0] + ((22, 32, 26, 35, 190, "red"), (22, 38, 26, 40, 180, "blue"), (14, 40, 17, 44, 186, "yellow"), (26, 7, 31, 9.4, 180, "red"), (43, 13, 47, 16, 190, "green"), (54, 12, 57, 16, 180, "red"), (47, 53, 50, 56, 190, "yellow")):
    w.m.box(w.X(x0), w.Y(y0), z, w.X(x1), w.Y(y1), z + 3, {"*": c}, aw)
w.m.ent("func_illusionary", aw)
w.cover((56, 24), (60, 37), (55.4, 33), (33, 38), (48.4, 39), (28.4, 16), (24, 41), (3, 56), (66.4, 46), (71, 20), (10, 24), (38.4, 50), (20, 60))
w.put(("stall", 70, 26, 1), ("cart", 34, 59.4), ("stall", 13, 3, 0), ("tent", 60, 62))
w.button("east", 22, 42.4, 56, "birds", 10, ("FEED", "BIRDS"), bg=(60, 110, 170)) if False else w.button("south", 9, 44, 56, "birds", 10, ("FEED", "BIRDS"), bg=(60, 110, 170))
w.noise_at("birds", "flap", 56, 52, 260, LARGE)
w.say("birds", "The pigeons leave roof 8. Somebody must be there. Or not.")
w.sign("north", 18, 6 - 6, 0, ["x"]) if False else None
w.sign("west", 5, 14, 160, ["MIND THE SOUP", "IT COMES FROM ABOVE"], bg=(60, 110, 170), fg=(255, 250, 235))
w.sign("south", 22, 62, 160, ["ROOF FOR RENT", "VIEW: EVERYBODY"], bg=(60, 110, 170), fg=(255, 250, 235))
w.dress(("al",), frame=(40, 90, 150), pane=(70, 110, 150))
for n, q in {"west alley": (2.6, 20, 0), "market": (58, 30, 0), "north alley": (24, 59.6, 0), "east alley": (66.4, 40, 0), "drains": (29, 20, D)}.items():
    w.place(n, *q)
import synth as sy
flap = sum(sy.at(1.6, (i * .11, sy.noise(.09, .5) * sy.decay(.09, 30))) for i in range(12))
w.sounds = {"flap": (sy.fade(flap * .6, .01, .2), False)}
w.finish()
