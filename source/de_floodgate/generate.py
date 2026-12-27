"""de_floodgate: a canal cuts the town in two. One lever empties it, opens the lock tunnels and pulls the bridge away."""
from big import *

k = {"br": (("brick", (146, 76, 60), (100, 84, 76)), ("pave", (124, 122, 122), (70, 70, 74)), "sky"), "ca": (("brick", (110, 116, 118), (66, 74, 74)), ("plate", (92, 100, 98), (70, 90, 60)), "sky"),
     "pu": (("wall", (84, 120, 124), (40, 60, 66), (230, 200, 90)), ("plate", (116, 120, 118)), (88, 100, 100)), "wa": (("plank", (120, 96, 72)), ("plank", (110, 84, 58)), (86, 68, 50))}
w = Big("de_floodgate", "The Floodgate", """
Terrorists: pump hall (A) in the north, or the dry dock (B) at the bottom of the canal in the south.
Counter-Terrorists: watch the levers.

FLOOD LEVER: for 20 seconds the water falls, the lock tunnels open and the bridge is gone.
""", (64, 64), k, sky="city", sun=(230, 226, 220, 90), amb=(160, 176, 200, 60), angle=20, frames="steel", kit=("drums", "spool", "cask", "case", "pipes", "bagpile"), skyrgb=(176, 184, 196), longest=4050)
D = -176
w.room(28, 0.5, 36, 52, "ca", D, 176 + 384)                       # canal
w.room(12, 0.5, 17, 54, "br")
w.room(47, 0.5, 52, 54, "br")
w.room(21, 6, 28, 18, "br")
w.room(21, 25, 28, 38, "br")
w.room(36, 9, 43, 19, "br")
w.room(36, 24, 43, 36, "br")
w.room(36, 41, 43, 49, "br")
for y0, y1 in ((10, 13), (28, 31)):
    w.door(17, y0, 21, y1, "wa", h=144)
for y0, y1 in ((12, 15), (32, 35), (43, 46)):
    w.door(43, y0, 47, y1, "wa", h=144)
w.ramp("west", 17, 0.5, 28, 4, "ca", D, 0)
w.ramp("east", 36, 0.5, 47, 4, "ca", D, 0)
w.room(17, 54, 47, 63, "pu", 0, 240)                               # A over the canal's source
w.room(12, 54, 17, 58, "br")
w.room(47, 54, 52, 58, "br")
w.door(30, 52, 34, 54, "pu", h=144)
w.B(28, 49, -14, 36, 52, 0, "pu_f", world="float")                  # balcony over the water
w.room(1, 19, 10, 33, "br")
w.door(10, 24, 12, 28, "wa", h=160)
w.room(54, 27, 63, 41, "br")
w.door(52, 32, 54, 36, "wa", h=160)
# the two locks: walls across the canal, walkway on top, tunnels at the bottom
for i, y in enumerate((20, 40)):
    w.B(28, y, D, 31, y + 2, 0, "ca_w", world=True, top="ca_f")
    w.B(33, y, D, 36, y + 2, 0, "ca_w", world=True, top="ca_f")
    w.B(31, y, D + 96, 33, y + 2, 0, "ca_w", world="float", top="ca_f")
    w.gate("flood", 31, y + .8, D, 33, y + 1.1, D + 96, "strip", "up", stay=19, speed=60)
w.B(28, 18, -14, 29.4, 20, 0, "wood", world="float")
# side ledges join the locks to the banks
w.B(26.2, 38, -14, 28, 41.4, 0, "wood") if False else None
w.room(26, 38, 28, 42, "br")
w.room(26, 18, 28, 22, "br")
w.room(36, 36, 38, 42, "br")
w.room(36, 19, 38, 24, "br")
# water in the middle and north part; it sinks when the lever is pulled
w.add("!canal", liquid((60, 96, 84)), 2)
for y0, y1 in ((22, 40), (42, 49)):
    b = []
    w.m.box(w.X(28), w.Y(y0), D, w.X(36), w.Y(y1), -60, {"top": "!canal", "*": "NULL"}, b)
    w.m.ent("func_water", b, targetname="flood", skin=-3, rendermode=2, renderamt=170, WaveHeight=2, speed=60, lip=14, wait=19, angles="0 -2 0")
w.gate("flood", 28, 30, -14, 36, 33, 0, "wood", "east", stay=19, speed=180, shut=False, lip=-1, dmg=0)
w.meta["shut"] = [q for q in w.meta["shut"]]
for y, side in ((26, "east"), (36, "east"), (47, "east")):
    w.climb("east", 28, y, D, 4)
    w.climb("west", 36, y - 1, D, 4)
w.climb("east", 28, 10, D, 4)
w.button("east", 21, 34, 56, "lever", 28, ("FLOOD", "LEVER"))
w.button("west", 43, 28, 56, "lever", 28, ("FLOOD", "LEVER"))
w.plan("lever", s_flood=0, t_flood=0, flood=.6)
w.noise_at("s_flood", "sluice", 32, 32, 40, EVERYWHERE)
w.say("t_flood", "WATER OFF for 20 seconds. Lock tunnels OPEN. Bridge GONE.", everyone=True)
# 9wads from the west street into the dock
w.sewer((18, 14.5, 28, 16.5), z=D, h=104)
w.shaft(18.8, 15.5, D, 0, "east") if False else None
w.room(14.2, 14.7, 18, 16.3, "sewer", D, 104, lit=False)
w.shaft(14.9, 15.5, D, 0, "north")
for x0, x1, a, b in ((-5, 3, 1, 12), (61, 69, 63, 52)):
    w.lane(x0, 36 if x0 < 0 else 44, x1, 62, "br")
    w.lane(x0, 2, x1, 16 if x0 < 0 else 24, "br")
    e = (x1, 12) if x0 < 0 else (52, x0)
    w.door(e[0], 55, e[1], 57.5, "wa")
    w.door(e[0], 8, e[1], 11, "wa")
w.door(1, 33, 3, 36, "wa")
w.door(1, 16, 3, 19, "wa")
w.door(61, 41, 63, 44, "wa")
w.door(61, 24, 63, 27, "wa")
w.house(39, 29, 41, 34.5, "br")
w.house(23, 27, 25, 31.5, "br")
w.marks = {"A": ("ladle", "SOUP LEVEL: LOW", (90, 150, 170)), "B": ("anchor", "NOT A FISH", (180, 60, 50))}
w.B(28, 48.8, -14, 36, 49, 72, "ca_w", world=True, top="ca_f")
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)

w.paper, w.blockers, w.kiosks = "poor", ["conts", "kiosk", "silo", "crates"], [["LIFE VESTS", "SOLD OUT"], ["SOUP", "FROM THE CANAL"]]
w.flat(3, 33, """
##################
#KKKO.F#BB..CC#b.#
#......#BB....#b.#
#..tt..D......D.o#
#..tt..D..l...D.s#
####DD#####DD#####
E................#
E................E
#RR..............E
#####DD#...#DD####
#......#...#.....#
#.SSS..#.^^#.dd..#
#......D.^^D.c...#
W.rrr..D.^^D.....#
W......#.^^#.LLL.#
#.TT...#.^^#######
########.^^#.....#
#pppp..#.^^#.M.M.#
#......D...D.....#
#..X...D...D..G..#
#.XX...#...#.....#
####DD##...##DD###
#................#
E................#
E................E
#..AAAA..........E
#####DD####DD#####
#.......#........#
#.VV....#.BB..BB.#
#.......D.BB..BB.#
#..tt...D........#
#..tt...#..CC....#
####DD########DD##
#................#
#.kkkk......pppp.#
#................#
#................E
#......XX........E
#.....XXX...G.G..#
#................#
#.pppp......kkkk.#
#................#
#................#
##EE##############
""", """
##################
#BB..CC#SSS.TT#b.#
#BB....#......#b.#
W......D.rrr..D.o#
W..l...D......D.s#
####DD#####DD#####
#................#
#................N
#................N
#####DD#...#DD####
#......#.::#.....#
#.dddd.#.::#.BB..#
#.c....D.::D.BB..#
#......D.::D.....#
#.LLLL.#.::#..CC.#
#......#.::#######
########.::#KKKOF#
#.BB...#...#.....#
#.BB...D...D.tt..#
W......D...D.tt..W
W..CC..#...#.....W
####DD##...##DD###
#................#
#...P.......P....#
#................#
#................#
#####DD####DD#####
#.......#........#
W.b..o..#.SSS....W
W.b.....D..rrr...W
#....s..D..rrr...#
#.......#..TT..R.#
####DD########DD##
#................#
#.LLLL....dd..dd.#
#.........c...c..#
#................#
W................W
W....SSS.........W
#...........$....#
#..tttt..........#
#................#
#................#
####NNN####NNN####
""", radio="Water level: yes.")
# ---- roofs and ropes
w.kinds["roof"] = (("brick", (130, 80, 66), (90, 76, 70)), ("plate", (104, 108, 110)), "sky")
w.roof(3, 33, 12, 55, 256, "roof", hatch=(10.5, 40.5, "north"), ways=[("west", 12.05, 47.5, 0, "rope"), ("east", 2.95, 38, 0)], solid=[(3, 50.5, 12, 55), (3, 33, 8, 36)], gaps=[("east", 43, 45)],
       things=[("watertank", 5, 47), ("watertank", 5, 44.6), ("chimney", 10, 37), ("laundry", 7.5, 41.6), ("ac", 9.5, 49)], name="keeper roof")
w.team("T", 2, 20, 9, 32, yaw=0)
w.team("CT", 55, 28, 62, 40, yaw=180)
w.site("A", "PUMP HALL", 17, 54, 47, 63, 0, (32, 59), [-3, 6])
w.site("B", "DRY DOCK", 28, 0.5, 36, 20, D, (32, 9), [-4, 6])
w.board("A", "south", 32, 63, 150)
w.board("A", "south", 32, 52, 230)
w.board("B", "north", 32, 0.5, -60)
w.board("B", "east", 12, 6, 160)
w.board("B", "west", 52, 6, 160)
w.house(14.4, 18, 17, 22, "br")
w.house(12, 37, 14.6, 42, "br")
w.house(47, 20, 49.6, 25, "br")
w.house(49.4, 44, 52, 48, "br")
for x in (22, 42):
    w.B(x - 1.5, 57, 0, x + 1.5, 60, 90, "green", world=True)
    w.m.cyl("z", w.X(x), w.Y(58.5), 60, 90, 130, {**NB, "*": "green"}, 10, 40)
w.dress(("br",), frame=(60, 60, 64), pane=(90, 110, 120))
w.put(("boat", 32, 4.6, 0), ("tower", 26, 8.2), ("bigcrate", 41, 17.4), ("tank", 40, 26), ("bigcrate", 22.5, 36.4), ("bigcrate", 38, 47.6), ("truck", 14, 49, 1), ("truck", 50, 11, 1))
w.cover((13, 9), (15.8, 27), (13, 32), (15.6, 45), (48.2, 30), (50.6, 39), (48, 52), (15, 56), (49.4, 57), (23, 16.8), (26.4, 28), (23, 27), (42, 10), (37.4, 34), (42, 42.4), (26, 61.6), (38, 61.6), (30, 56), (35, 58), (18, 61.4), (45.6, 55.4), (3, 31), (61.6, 29))
w.cover((29.2, 12), (34.6, 15), (34.8, 6), z=D)
w.sign("west", 17, 24, 160, ["DRY DOCK", "RAMP: SOUTH END"], bg=(40, 60, 66), fg=(240, 220, 140))
w.sign("east", 47, 40, 160, ["PUMP HALL", "NORTH END"], bg=(40, 60, 66), fg=(240, 220, 140))
w.sign("east", 12, 16, 110, ["9WADS", "TO THE DOCK"], bg=(60, 70, 50), fg=(210, 230, 150))
w.hum("stream", 32, 46, -40, MEDIUM)
for n, q in {"west street": (14.5, 34), "east street": (49.5, 28), "west bank": (23, 34), "east bank": (37, 30), "south lock": (32, 21), "north lock": (32, 41), "bridge": (27, 32.5)}.items():
    w.place(n, *q)
w.place("canal floor", 32, 27, D)
w.sounds = {**sfx("stream"), "sluice": (synth.at(4, (0, clank()), (.4, synth.fade(synth.noise(3.4, .3), .3, 1.2))), False)}
w.finish()
