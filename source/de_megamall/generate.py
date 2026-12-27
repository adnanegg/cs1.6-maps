"""de_megamall: a dead mall on a Sunday. Escalators still run: fast with them, hopeless against them."""
from big import *

k = {"st": (("wall", (206, 196, 190), (150, 70, 90), (240, 220, 180)), ("road", (92, 92, 98)), "sky"), "ma": (("wall", (236, 230, 220), (90, 150, 150), (230, 150, 90)), ("tile", (222, 214, 204), (190, 150, 150)), (222, 222, 220)),
     "at": (("wall", (236, 230, 220), (90, 150, 150), (230, 150, 90)), ("tile", (200, 210, 206), (90, 150, 150)), "sky"), "el": (("wall", (60, 70, 90), (230, 150, 90), (240, 230, 220)), ("tile", (90, 96, 110), (70, 76, 90)), (70, 76, 86)),
     "fc": (("wall", (246, 226, 190), (200, 90, 60)), ("tile", (236, 226, 206), (210, 130, 90)), (226, 220, 206)), "co": (("wall", (176, 180, 180), (110, 116, 120)), ("plate", (120, 122, 124)), (130, 134, 136))}
w = Big("de_megamall", "The Mega Mall", """
Terrorists: the electronics shop on the ground floor (A) or the food court on the third (B).
Counter-Terrorists: everything is 70% off. Including your walls.

Escalators carry you one way. Against them you walk on the spot and look silly.
""", (76, 70), k, sky="city", frames="white", longest=4700, kit=("planter", "case", "longbox", "stall", "bigcrate"), crate_rgb=(180, 150, 120), pal={"cloth": (150, 70, 90)})
w.levels = [0, 160]
w.lane(0, 0, 76, 10, "st", h=480)
w.lane(0, 62, 76, 70, "st", h=480)
w.lane(0, 10, 6, 62, "st", h=480)
w.lane(70, 10, 76, 62, "st", h=480)
w.room(26, 22, 50, 46, "at", 0, 512)                                  # atrium
for z in (0, 160):
    w.room(10, 14, 66, 22, "ma", z, 144)
    w.room(10, 46, 66, 54, "ma", z, 144)
    w.room(10, 36, 26, 46, "ma", z, 144)                              # toy corner
w.room(54, 24, 68, 44, "el", 0, 144)
w.room(54, 24, 66, 44, "ma", 160, 144)
w.room(20, 46, 48, 60, "fc", 320, 192)
for r in ((18, 10, 22, 14), (46, 10, 50, 14), (6, 30, 10, 32), (68, 30, 70, 34), (50, 28, 54, 31), (60, 22, 63, 24), (60, 44, 63, 46), (26, 54, 30, 62), (6, 48, 10, 51)):
    w.door(*r, "co", h=136)
for r in ((50, 40, 54, 43), (57, 22, 60, 24), (57, 44, 60, 46)):
    w.door(*r, "co", 160, 136)
# escalators and bridges in the atrium
w.ramp("north", 29, 24, 32, 36, "at", 0, 160, steps=True, room=False)
w.ramp("south", 44, 32, 47, 44, "at", 0, 160, steps=True, room=False)
w.B(29, 36, 146, 32, 46, 160, "at_f", world="float")
w.B(44, 22, 146, 47, 32, 160, "at_f", world="float")
w.B(32, 36, 146, 44, 39, 160, "at_f", world="float")
w.B(41, 39, 146, 50, 43, 160, "at_f", world="float")
w.B(47, 30, 146, 50, 37, 160, "at_f", world="float") if False else None
w.ramp("west", 48, 54, 60, 57, "ma", 160, 320, h=150, steps=True)
w.room(7, 50, 10, 59, "co", 160, 144)
w.ramp("east", 10, 56, 20, 59, "co", 160, 320, h=140, steps=True)
w.ramp("south", 38, 54, 41, 62, "co", 0, 160, h=130, steps=True)
w.rope("south", 34, 46, 160, 326)
w.room(26, 46, 48, 46.1, "at", 320, 192, lit=False)
def moving(x0, y0, z0, x1, y1, z1, yaw, speed=150):
    w.zone_later("trigger_push", x0, y0, z0, x1, y1, z1, angles=(0, yaw, 0), speed=speed)
# each escalator is a chain of low push boxes that follow the steps
for i in range(6):
    moving(29, 24 + 2 * i, 0 + 27 * i, 32, 26 + 2 * i, 27 * i + 70, 90)
    moving(44, 42 - 2 * i, 0 + 27 * i, 47, 44 - 2 * i, 27 * i + 70, 90)
    moving(58 - 2 * i, 54, 160 + 27 * i, 60 - 2 * i, 57, 160 + 27 * i + 70, 180)
for x0, x1, y0, y1, z0, z1, ax in ((29, 32, 24, 36, 0, 160, "n"), (44, 47, 32, 44, 0, 160, "s")):
    for a in (x0, x1 - .12):
        w.after(w.m.prism, "x", [(w.Y(y0), z0 + 34 if ax == "n" else z1 + 34), (w.Y(y1), z1 + 34 if ax == "n" else z0 + 34), (w.Y(y1), z1 if ax == "n" else z0), (w.Y(y0), z0 if ax == "n" else z1)], w.X(a), w.X(a + .12), {"*": "dark"})
for q in ((26, 45.9, 29, 46), (32, 45.9, 50, 46), (26, 22, 44, 22.1), (47, 22, 50, 22.1), (29, 36, 29.1, 46), (31.9, 39, 32, 46), (32, 38.9, 41, 39), (41, 42.9, 50, 43), (44, 39, 50, 39.1), (41, 39, 41.1, 43), (44, 22, 44.1, 32), (46.9, 22, 47, 32), (32, 36, 44, 36.1)):
    w.B(q[0], q[1], 160, q[2], q[3], 194, "metal", world="float")
w.B(26, 46, 320, 48, 46.1, 354, "metal", world="float")
w.paper, w.blockers, w.kiosks = "cool", ["kiosk", "hedge", "kiosk"], [["PHONE CASES", "FOR BRICKS"], ["CORN", "HOT-ISH"], ["WATCHES", "ALL WRONG"], ["SOCKS", "ONE EACH"]]
w.flat(10, 22, """
#####DD######DD#######DD####DD##
#.........#.......#............#
#.pppp.pp.#..SSS..#..LLL..LLL..#
#.........D.......D............D
#.pppp.pp.D..SSS..D..LLL..LLL..D
#.........#.......#............#
####DD#######DD#######DD########
#..............................D
E..............................D
E....P......SSS.......P........#
E..............................#
#####DD########...#######DD#####
#..........#..........#........#
#.KKKKKKK..#..^^......#.dd.dd..#
#..........D..^^......D.c..c...#
#..tt..tt..D..^^......D........#
#..tt..tt..#..^^......#........#
#..........#..^^......#.dd..$..#
#..tt..tt..#..^^......####DD####
#..tt..tt..D..^^......#........#
#..........D..........D..XX....#
#....VV....#..........D..XX.X..#
####DD######...########........#
#..............................#
#......................pppp....#
#......................pppp....#
#..............................#
##DD######DD#######DD######DD###
""", """
#####DD######DD#######DD####DD##
#..........#..........#........#
#..BB..BB..#..CC.CC...#.TT..TT.#
#..BB..BB..D..........D........D
#..........D..CC.CC...D.TT..TT.D
#...CC.CC..#..........#........#
#####DD########DD########DD#####
#..............................D
#..............................D
#...P.....................P....#
#####DD####...........####DD####
#..........#..........#........#
#.LLL.LLL..#..::......#.pppp...#
#..........D..::......D........#
#.LLL.LLL..D..::......D.pppp...#
#..........#..::......#........#
#...dd.....#..::......#.pppp...#
#...c......#..::......#........#
#####DD#####..::......####DD####
#..........#..........#........#
#.SSS.SSS..D..........D..kkkk..#
#..rrrrr...D..........D........#
#..........#..........#..kkkk..#
####DD######..........####DD####
#..............................#
#......SSS...........SSS.......#
#..............................#
##DD######DD#######DD######DD###
""", fh=160, radio="Lost child at the info desk. The child is a grenade.")

w.marks = {"A": ("camera", "SPECIAL OFFER", (90, 150, 220)), "B": ("icecream", "MELTED. SORRY", (220, 120, 150))}
w.team("T", 8, 1.4, 30, 8, yaw=90)
w.team("CT", 44, 63, 66, 69, yaw=270)
w.site("A", "ELECTRONICS", 55, 26, 67, 42, 0, (62, 33), [-2, 10])
w.site("B", "FOOD COURT", 22, 48, 46, 59, 320, (34, 53), [-3, 11])
w.board("A", "south", 54, 10, 170)
w.board("A", "west", 26, 24, 260) if False else w.board("A", "north", 56, 14, 100)
w.board("B", "south", 24, 10, 180)
w.board("B", "north", 34, 62, 190)
# electronics shop: walls of televisions
flats.art(w, "h_tv")
flats.art(w, "h_vend")
for i, (x0, y0, x1, y1) in enumerate(((56.5, 27, 57.3, 32), (59.4, 29.6, 60.2, 35), (63.6, 26.6, 64.4, 31), (57, 37, 62, 37.8), (64.6, 35, 65.4, 40), (57.4, 40.4, 61, 41.2))):
    w.B(x0, y0, 0, x1, y1, 92, "dark")
    long_y = y1 - y0 > x1 - x0
    for j in range(int(max(x1 - x0, y1 - y0) / 1.2)):
        for h in (30, 66):
            c = (y0 if long_y else x0) + .7 + j * 1.2
            for side, px, py in ((("west", x0, c), ("east", x1, c)) if long_y else (("south", c, y0), ("north", c, y1))):
                w.m.sign(side, w.X(px), w.Y(py), h, 56, 32, "h_tv")
# upper shop: carpets and shoes; toy corners; food court tables and counters
for x0, y0, x1, y1 in ((56, 28, 57, 34), (59, 26, 64, 27), (60, 30, 61, 38), (62.6, 33, 63.6, 42), (55.6, 39, 59, 40)):
    w.B(x0, y0, 160, x1, y1, 160 + 100, ("cloth", "orange", "wood")[int(x0) % 3])
w.cover((14, 39), (19, 43), (23, 39.6), (12, 44), z=0, kit=("bigcrate", "case", "longbox"))
w.cover((13, 43), (18, 39), (23, 42.6), z=160, kit=("carpets", "longbox", "shelf"))
for x, y in ((23, 49), (27, 50.4), (31, 48.6), (36.6, 50.6), (41, 48.4), (44, 51), (24, 53)):
    w.table(x, y, x + 1.6, y + 1.2, 320)
for i, (x0, x1) in enumerate(((21, 27), (28.4, 34.4), (36, 42))):
    w.B(x0, 57, 320, x1, 57.8, 362, ("red", "green", "orange")[i])
    w.B(x0, 57, 430, x1, 57.4, 470, ("red", "green", "orange")[i], world="float")
    w.sign("south", (x0 + x1) / 2, 57, 450, (["SHAWARMA", "MOVING TARGET"], ["JUICE", "NO MERCY, NO SUGAR"], ["NOODLES", "SPRAY PATTERN"])[i], bg=(250, 236, 200), fg=(120, 40, 30), w=160, h=34)
w.B(36, 27, 0, 41, 32, 26, "at_w", world=True)
w.B(36.4, 27.4, 26, 40.6, 31.6, 28, "blue")
w.tree(38.5, 29.5, 28, 50, 90)
w.cover((28, 42), (47, 26), (39, 42), (34, 24), z=0)
w.cover((14, 16), (28, 20.6), (38, 15.4), (54, 20.4), (62, 15.6), (14, 52), (34, 47.6), (46, 52.6), (58, 48), z=0)
w.cover((14, 20.4), (26, 15.6), (38, 20), (56, 15.6), (30, 52.4), (52, 47.6), (62, 52.4), z=160)
for x, y, c in ((34, 5.6, "red"), (50, 1.6, "blue"), (62, 5.8, "white"), (8, 64, "green"), (30, 67, "yellow")):
    w.car(x, y, c)
w.put(("truck", 24, 65), ("bigcrate", 73, 40), ("tyres", 3, 44), ("spool", 73, 22))
w.button("north", 44, 14, 56, "sale", 15, ("BIG", "SALE"), bg=(200, 60, 80))
w.noise_at("sale", "crash", 40, 50, 200, EVERYWHERE)
w.say("sale", "SALE: shutters fall, shoppers run. That noise was me. Or them.", everyone=True)
w.sign("south", 34, 10, 200, ["MEGA MALL", "MOST OF IT IS CLOSED"], bg=(150, 70, 90), fg=(255, 240, 220), w=192, h=96)
w.sign("south", 40, 46, 100, ["UP", "IS ALSO DOWN"], bg=(90, 150, 150), fg=(255, 250, 240)) if False else None
w.sign("west", 50, 40, 100, ["SHOES", "RUN LIKE YOU BOUGHT 'EM"], bg=(90, 150, 150), fg=(255, 250, 240))
w.dress(("st",), frame=(130, 60, 80), pane=(150, 180, 190))
for n, q in {"fountain": (38, 25, 0), "south hall": (30, 18, 0), "upper hall": (30, 18, 160), "north hall": (20, 50, 0), "carpet shop": (58, 36, 160), "bridge": (38, 37.4, 160), "west street": (3, 26, 0), "back stairs": (8.5, 54, 160)}.items():
    w.place(n, *q)
w.sounds = {**sfx("crash")}
w.finish()
