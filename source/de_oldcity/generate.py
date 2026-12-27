"""de_oldcity: a walled hill town. The lower street runs around the hill, the citadel sits on it, the cistern sleeps under it."""
from big import *

k = {"lo": (("brick", (186, 160, 126), (140, 116, 90)), ("pave", (156, 140, 120)), "sky"), "up": (("wall", (226, 206, 172), (150, 60, 50), (210, 170, 90)), ("tile", (196, 172, 138), (170, 142, 110)), "sky"),
     "in": (("wall", (214, 190, 154), (110, 80, 60)), ("tile", (156, 126, 100), (130, 102, 82)), (110, 84, 64)), "ba": (("tile", (90, 150, 160), (70, 124, 140)), ("tile", (206, 200, 186), (90, 150, 160)), (130, 150, 150)), "ry": (("wall", (226, 206, 172), (150, 60, 50)), ("tile", (184, 96, 70), (164, 84, 62)), "sky")}
w = Big("de_oldcity", "The Old City", """
Terrorists: the citadel court (A) or the old bath house (B). Four guides are locked in the governor's house.
Counter-Terrorists: stop the bomb, or lead the guides down to the harbour gate.
Warning: if the time runs out, the bombsites are safe and the Counter-Terrorists win.
All roads lead up. Except the drains.
""", (94, 90), k, sky="morning", frames="arch", kit=("cask", "pots", "cart", "ruin", "bigcrate", "column", "sacks"), sun=(255, 230, 190, 116), angle=200, crate_rgb=(150, 116, 80), pal={"cloth": (150, 60, 50), "leaf": (90, 130, 64)}, longest=4300)
U = 128
w.room(8, 0, 30, 14, "lo")
w.room(64, 78, 90, 90, "lo")
for r in ((4, 14, 90, 22), (4, 22, 12, 70), (82, 22, 90, 70), (4, 70, 90, 78)):
    w.lane(*r, "lo", h=512)
w.levels = [0, U]
w.room(28, 36, 66, 58, "up", U)
w.ramp("north", 44, 22, 50, 36, "lo", 0, U, h=384)
w.ramp("west", 66, 43, 82, 49, "lo", 0, U, h=384)
w.ramp("south", 30, 58, 36, 70, "lo", 0, U, h=384)
w.ramp("east", 12, 41, 28, 46, "lo", 0, U, h=384, steps=True)
w.room(56, 24, 78, 38, "ba", 0, 224)
w.room(14, 24, 40, 35, "lo")                                          # potters' yard
for r in ((62, 22, 66, 24), (78, 28, 82, 32), (12, 28, 14, 31), (24, 22, 27, 24), (40, 26, 44, 28) if False else (34, 22, 37, 24), (44, 66, 48, 70), (54, 66, 58, 70), (68.5, 66, 70.5, 70), (76.5, 66, 78.5, 70)):
    w.door(*r, "in", h=144)
w.room(42, 61, 62, 66, "in", 0, 160)                                  # vaulted store under the citadel wall
w.climb("east", 42, 63.5, 0, U + 6) if False else None
w.room(58.4, 58, 59.8, 61.4, "in", 0, U + 200, lit=False)
w.rope("south", 59.1, 61.4, 0, U + 6) if False else w.rope("north", 59.1, 58, 0, U + 6)
w.sewer((17, 16, 19, 34), (19, 31.6, 60, 33.6), z=-192)
w.shaft(18, 17, -192, 0, "north")
w.shaft(18, 33, -192, 0, "west") if False else None
w.shaft(59, 32.6, -192, 0, "east")
w.shaft(37, 32.6, -192, 0, "east")
w.paper, w.blockers, w.kiosks = "warm", ["ruin", "kiosk", "crates", "shed"], [["GUIDES", "ALL BUSY"], ["MAPS", "OLDER THAN THE CITY"], ["LEMONADE", "NO REFUNDS"]]
# the governor's house: its first floor opens to the citadel terrace
w.flat(66, 52, """
######EE##############EE########
#.........#..........#.........#
#.pppp....D..tt..tt..D....XX...#
#.........D..tt..tt..D....XXX..#
#.pppp....#..........#.........#
####DD#####..........#####DD####
#..............................#
#..............................E
#...P..........................E
####DD#####...^^...######DD#####
#.........#...^^...#...........#
#.AAAA....#...^^...#.KKKKK.OFF.#
#.........D...^^...D...........#
#.........D...^^...D...tt.tt...#
#..G.G....#...^^...#...tt.tt...#
#.........#........#...........#
###########........#############
#..............................#
#..............................#
####DD####...........#####DD####
#........#...........#.........#
#.HHHH...D..SSS.SSS..D.b..b..o.#
#.HHHH...D...rrrr....D.b.......#
#........#...rrrr....#......s..#
#..XX....#...........#.........E
#..XX....#..P........#.........E
#........#...........#.........#
################################
""", """
################################
#BB..CC.#BB..CC.#BB..CC.#.b..o.#
#BB.....#BB.....#BB.....#.b....#
#.......#.......#.......#....s.#
###DD######DD######DD#####DD####
#..............................#
#..............................W
#..............................W
####DD#####...::...######DD#####
#.........#...::...#...........#
#.LLLLLL..D...::...D..kkk.kkk..#
#.........D...::...D...........#
#..dd..$..#...::...#...........#
#..c......#...::...#.pppp.pppp.#
###########...::...#############
#..............................W
E..............................W
E..............................#
#...P......................P...#
E........#######################
E........#..........#..........#
E........D..tttttt..D..SSSSS...#
#........D..tttttt..D...rrrr...#
#..SSS...#..tttttt..#...rrrr...W
#........#..........#..........W
#...R....#..LLLLLL..#...TT..P..#
#........#..........#..........#
################################
""", radio="Governor: the taxes are safe. The guides, less.")
w.roof(66, 52, 82, 66, 256, "ry", ways=[("east", 65.95, 56.6, U)], gaps=[("east", 58, 61)], solid=[(66, 60, 72, 66)], lip=42, things=[("chimney", 74, 63), ("laundry", 71, 55), ("hut", 78, 56), ("seat", 80, 63), ("watertank", 76, 59.4)], name="governor roof")
for x, y in ((68.1, 64.5), (72, 64.6), (76, 64.6), (80, 64.4)):
    w.hostage(x, y, U)
w.rescue(9, 1, 28, 6)
w.meta["allowed"] = 5100
w.marks = {"A": ("umbrella", "SHADE IS EXTRA", (150, 60, 60)), "B": ("sock", "TOWEL NOT INCLUDED", (80, 150, 160))}
w.team("T", 68, 79.5, 88, 89, yaw=270)
w.team("CT", 9, 6.6, 29, 13.4, yaw=90)
w.site("A", "CITADEL", 40, 41, 56, 54, U, (48, 50), [-3, 11])
w.site("B", "BATH HOUSE", 58, 26, 76, 37, 0, (68, 32), [-5, 11])
w.board("A", "south", 47 - 5, 22, 190)
w.board("A", "west", 82, 40, 190)
w.board("B", "south", 60, 22, 170)
w.board("B", "west", 82, 26, 170)
# the citadel: a broken keep, columns, trees
for q in ((36, 48, 38, 56), (38, 54, 44, 56), (52, 38, 54, 44), (54, 38, 60, 40), (43, 40, 45, 44), (58, 49, 60, 55)):
    w.B(q[0], q[1], U, q[2], q[3], U + 190, "up_f" if False else "lo_w", world=True)
for x, y in ((34, 40), (40, 47), (47, 45), (55, 48), (62, 44), (50, 55)):
    w.pillar(x, y, U, U + 170, 22, "stone", 8)
    w.m.box(w.X(x) - 30, w.Y(y) - 30, U + 170, w.X(x) + 30, w.Y(y) + 30, U + 184, {"*": "stone"})
for x, y in ((31, 54), (64, 38), (33, 45)):
    w.tree(x, y, U)
for q in ((28, 36, 44, 36.15), (50, 36, 66, 36.15), (36, 57.85, 57.6, 58), (60.4, 57.85, 66, 58)):
    pass
# bath house: two pools and a warm stone in the middle
for x0, y0, x1, y1 in ((59, 27, 65, 30.4), (70.6, 32, 76, 36.4)):
    w.B(x0, y0, 0, x1, y0 + .4, 30, "white"), w.B(x0, y1 - .4, 0, x1, y1, 30, "white"), w.B(x0, y0 + .4, 0, x0 + .4, y1 - .4, 30, "white"), w.B(x1 - .4, y0 + .4, 0, x1, y1 - .4, 30, "white")
    w.wet(x0 + .4, y0 + .4, 0, x1 - .4, y1 - .4, 22, rgb=(90, 180, 190))
for x, y in ((67, 27), (67, 36), (61, 33.6), (73, 28.4)):
    w.pillar(x, y, 0, 224, 24, "ba_w", 8)
w.put(("ruin", 18, 26), ("cart", 30, 28), ("silo", 86, 50), ("stall", 40, 74, 1), ("stall", 16, 73), ("cart", 7, 52), ("bigcrate", 58, 17), ("ruin", 86, 18), ("hay", 24, 4), ("tent", 72, 86), ("military", 84, 84))
w.cover((16, 30), (22, 33), (33, 33), (37, 26), (44, 64), (50, 62.4), (60, 64), (12, 9), (70, 18), (30, 16), (85, 34), (20, 76))
w.cover((38, 39), (46, 56), (58, 46), (32, 49), (63, 54), (50, 41), z=U)
w.button("west", 14, 33, 56, "gong", 15, ("GATE", "BELL"), bg=(150, 60, 50)) if False else w.button("north", 40, 14, 56, "gong", 15, ("GATE", "BELL"), bg=(150, 60, 50))
w.noise_at("gong", "bell", 47, 47, 300, EVERYWHERE)
w.say("gong", "The gate bell rings. Somebody comes. Or somebody is bored.", everyone=True)
w.sign("south", 32 - 1, 22, 180, ["OLD CITY", "NEW PROBLEMS"], bg=(150, 60, 50), fg=(255, 240, 210), w=192, h=96)
w.sign("south", 70, 22, 170, ["BATH HOUSE", "BOMBS MUST SHOWER"], bg=(70, 124, 140), fg=(255, 250, 240))
w.sign("north", 60, 70, 170, ["GOVERNOR", "OUT FOR LUNCH SINCE 1612"], bg=(150, 60, 50), fg=(255, 240, 210))
w.dress(("lo",), frame=(110, 74, 48), pane=(90, 110, 120))
for n, q in {"west street": (8, 46, 0), "south street": (56, 18, 0), "east street": (86, 58, 0), "north street": (50, 74, 0), "potters yard": (28, 30, 0), "vault": (52, 64, 0), "terrace corner": (62, 40, U), "drain": (30, 32.6, -192)}.items():
    w.place(n, *q)
w.sounds = {"bell": (fx.bell(330, 2.6), False)}
w.finish()
