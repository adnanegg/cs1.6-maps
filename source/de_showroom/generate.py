"""de_showroom: a furniture store. The model flats look the same, the arrows on the floor lie."""
from big import *

k = {"pk": (("plate", (40, 84, 150), (230, 200, 60)), ("road", (88, 90, 94)), "sky"), "sh": (("wall", (238, 236, 228), (240, 200, 50), (40, 84, 150)), ("tile", (214, 212, 206), (190, 188, 182)), (226, 226, 222)),
     "wh": (("plate", (170, 176, 184), (120, 126, 134)), ("flat", (142, 142, 140), 12), (96, 100, 106)), "re": (("wall", (232, 210, 180), (180, 60, 50)), ("tile", (226, 220, 206), (200, 90, 70)), (214, 206, 192)), "co": (("wall", (206, 208, 210), (110, 120, 130)), ("tile", (168, 170, 172), (150, 152, 156)), (180, 182, 184))}
w = Big("de_showroom", "The Showroom", """
Terrorists: the store restaurant (A, northwest) or the self-service hall (B, east).
Counter-Terrorists: you come from the loading yard. Follow the arrows. Or do not.
Every bedroom looks like the last bedroom. Count the lamps.
""", (78, 69), k, sky="city", frames="white", kit=("case", "longbox", "planks", "sofa", "shelf"), crate_rgb=(186, 148, 100), pal={"cloth": (40, 84, 150)})
w.lane(0, 0, 78, 9, "pk")
w.lane(0, 60, 78, 69, "pk")
w.lane(0, 9, 6, 60, "pk")
w.lane(72, 9, 78, 60, "pk")
w.room(24, 9, 36, 16, "sh", 0, 240)
w.room(42, 12, 68, 40, "wh", 0, 336)
w.room(10, 42, 30, 56, "re", 0, 224)
w.lane(34, 42, 68, 48, "co", h=208)
for r in ((38, 22, 42, 25), (38, 31, 42, 34), (68, 18, 72, 22), (68, 33, 72, 36), (50, 9, 54, 12), (6, 46, 10, 49), (18, 56, 21, 60), (30, 44, 34, 47), (46, 40, 50, 42), (61, 40, 64, 42), (40, 48, 44, 60), (68, 43, 72, 46), (16, 36, 19, 42), (34, 36, 37, 42), (6, 24, 10, 27)):
    w.door(*r, "co", h=136)
w.paper, w.blockers = "cool", ["conts", "bus", "crates"]
w.flat(10, 16, """
############EEEEEE##############################EEEEE###
#BB..l#BB..l#....#BB..l#BB..l#BB..l#..........#......#.#
#BB...#BB...#....#BB...#BB...#BB...#.SSS..TT..D......#P#
#.....D.....D....D.....D.....D.....D..........D......D.#
#..CC.#..CC.#....#..CC.#..CC.#..CC.#...rrr....#......#.#
####DD####DD#....#DD#####DD#####DD##...rrr....#......###
#......................................................#
#......................................................#
#..P.............................................P.....#
#DD#####DD#####DD####DD#####DD####....####DD#####DD#####
#KKKOF#KKKOF#KKKO.#LLL..#LLL..#..#....#..#dd...#dd...LL#
#.....#.....#.....#.....#.....#..#....#..#.c...#.c.....#
#.tt..#.tt..#.tt..#.SSS.#.SSS.#..D....D..#.....#.......#
#.tt.cD.tt.cD.tt.cD.....D.....D..D....D..D.....D.......#
#.....#.....#.....#..TT.#..TT.#..#....#..#..LL.#..P....#
#############DD####DD##########DD#....#DD#####DD########
#......................................................#
#......................................................#
E..........tt.tt.........SSS..SSS........tt.tt.........#
E..........tt.tt.........................tt.tt..........
E.......................SSS..SSS.......................#
#......................................................#
#......................................................#
##DD####DD####DD####DD####....####DD####DD####DD####DD##
#b..o#b..o#b..o#b..o#..R.#....#BB..l#BB...#BB..l#BB..l.#
#b...#b...#b...#b...#....#....#BB...#BB...#BB...#BB....#
#b..sDb..sDb..sDb..sD....D....D.....D.....D.....D......E
#....#....#....#....#....D....D.....D.....D.....D......E
#.M..#.M..#....#.M..#.pp.#....#..CC.#..CC.#..CC.#..CC..E
##########################....###############DD#########
#......................................................#
#..XX...........................................XXX....#
#..XX...pppp..pppp................pppp..pppp....XXX....#
#......................................................#
####DD##########DD########....########DD###########DD###
#.......#..............#........#...............#......#
#.dd....#.SSS...rrr....#........#..rrr..SSS.....#..kk..#
#..c....D.......rrr....D........D..rrr..........D......#
#.......#......TT......#........#........TT.....#......#
############################EEEEEE######################
""", light=140, radio="Customer in row 9: your trolley is ticking.")
w.marks = {"A": ("donut", "ONE PER PERSON", (200, 70, 60)), "B": ("key", "ONE SCREW MISSING", (40, 90, 160))}
w.team("T", 6, 1.5, 22, 7.5, yaw=90)
w.team("CT", 46, 61.5, 62, 67.5, yaw=270)
w.site("A", "RESTAURANT", 12, 44, 28, 54, 0, (20, 50), [-3, 9])
w.site("B", "SELF SERVICE", 46, 16, 64, 34, 0, (55, 25), [-2, 9])
w.board("A", "south", 24, 42, 150)
w.board("A", "west", 6, 52, 180)
w.board("B", "east", 38, 28.6, 90) if False else w.board("B", "north", 46, 9, 180)
w.board("B", "south", 55, 48, 150)
# warehouse racks: walk under, stand between, no straight aisle
for i, (x0, y0, x1, y1) in enumerate(((44.5, 15, 46, 21), (48.5, 13, 50, 20), (58, 14, 66, 15.5), (59, 18.5, 60.5, 23), (63, 19, 64.5, 28), (45, 25, 51, 26.5), (47, 30, 48.5, 37), (51.5, 32, 59, 33.5), (52, 36.4, 60, 37.8), (62.5, 31, 64, 37), (52.6, 17, 54, 22))):
    for h in (0, 96, 184):
        w.B(x0, y0, h, x1, y1, h + 8, "red", world="float")
        n = max(1, round(max(x1 - x0, y1 - y0) / 2))
        for j in range(n):
            if (i * 3 + j * 5 + h) % 7 < 5:
                a = (x0 + .1 + (x1 - x0) * j / n, y0 + .15, x0 - .1 + (x1 - x0) * (j + 1) / n, y1 - .15) if x1 - x0 > y1 - y0 else (x0 + .15, y0 + .1 + (y1 - y0) * j / n, x1 - .15, y0 - .1 + (y1 - y0) * (j + 1) / n)
                w.B(a[0], a[1], h + 8, a[2], a[3], h + (70 if (i + j) % 2 else 58), ("wood", "crate", "wood", "blue")[(i + j) % 4], world="float")
    for x, y in ((x0, y0), (x1 - .15, y0), (x0, y1 - .15), (x1 - .15, y1 - .15)):
        w.B(x, y, 0, x + .15, y + .15, 250, "blue")
for x, y in ((13, 45), (13, 48.5), (17, 45.5), (24, 45), (24, 49), (27, 52), (15, 52.5)):
    w.table(x, y, x + 1.8, y + 1.2)
w.B(20, 53.5, 0, 29, 54.6, 44, "wood")
w.B(27, 54.6, 0, 28, 56, 40, "metal")
w.put(("truck", 30, 65), ("truck", 66, 63, 1), ("bigcrate", 38, 63), ("spool", 24, 63), ("tyres", 74, 30))
for x, y, c in ((38, 5.6, "red"), (27, 5.8, "blue"), (56, 1.4, "white"), (64, 5.6, "green"), (70, 1.6, "yellow")):
    w.car(x, y, c)
w.cover((36, 46.6), (56, 43.4), (65, 46.4), (26, 14.6), (34, 10.4), (57, 28.6), (66, 38))
w.button("south", 29, 16, 56, "tannoy", 12, ("CALL", "STAFF"), bg=(40, 84, 150), tex="yellow")
w.noise_at("tannoy", "gong", 40, 45, 120, LARGE)
w.say("tannoy", "TANNOY: the owner of a ticking bag, please come to the exit. Any exit.", everyone=True)
w.button("west", 42, 27.4, 56, "fall", 20, ("DO NOT", "PUSH"), tex="red")
w.noise_at("fall", "crash", 62, 30, 100, LARGE)
w.say("fall", "Something heavy fell down in self-service. Or did it?")
w.sign("south", 32, 16, 180, ["EXIT", "THAT WAY. NO, THAT"], bg=(240, 200, 50), fg=(40, 84, 150))
w.sign("north", 30, 9, 190, ["SOFA CITY", "SIT. ASSEMBLE. CRY."], bg=(240, 200, 50), fg=(40, 84, 150), w=192, h=96) if False else w.sign("south", 40, 9, 190, ["SOFA CITY", "SIT. ASSEMBLE. CRY."], bg=(240, 200, 50), fg=(40, 84, 150), w=192, h=96)
w.sign("west", 68, 26, 170, ["AISLE 5", "THE LONG ONE"], bg=(240, 200, 50), fg=(40, 84, 150))
w.dress(("pk",), doors=True, frame=(230, 200, 60), pane=(120, 150, 180), every=8)
for n, q in {"car park": (40, 4.5), "loading yard": (30, 64), "entrance": (28, 12), "store alley": (3, 34), "row 9": (24, 26.4), "corridor": (52, 45)}.items():
    w.place(n, *q)
w.sounds = {**sfx("crash"), "gong": (fx.bell(520, 1.2), False)}
w.finish()
