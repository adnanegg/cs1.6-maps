"""de_spiral: two streets curl into each other like a snail. A is the centre, weak walls are the shortcuts."""
from big import *

k = {"tt": (("wall", (206, 98, 74), (130, 50, 46), (240, 190, 120)), ("pave", (176, 140, 110)), "sky"), "ct": (("wall", (110, 160, 170), (44, 84, 110), (240, 220, 170)), ("pave", (150, 150, 140)), "sky"),
     "mid": (("wall", (238, 208, 120), (160, 90, 40), (60, 90, 120)), ("tile", (220, 196, 150), (180, 100, 70)), "sky"), "b": (("wall", (150, 120, 170), (80, 60, 110), (240, 210, 130)), ("tile", (190, 180, 190), (140, 120, 160)), "sky"),
     "in": (("brick", (150, 100, 80), (90, 70, 60)), ("plank", (120, 86, 56)), (84, 62, 46))}
w = Big("de_spiral", "The Snail", """
Terrorists: follow the red street to the centre (A), or stop halfway at the garden (B).
Counter-Terrorists: follow the blue one.

The boarded walls break. That is the fast way, and everybody hears it.
""", (74, 70), k, sky="morning", frames="white", kit=("planter", "cask", "spool", "cart", "gascage", "crate"), sun=(255, 230, 190, 110))
w.room(0, 0, 54, 7, "tt")
w.room(47, 7, 54, 44, "tt")
w.room(28, 37, 47, 44, "tt")
w.room(10, 53, 64, 60, "ct")
w.room(10, 16, 17, 53, "ct")
w.room(17, 16, 36, 23, "ct")
w.room(25, 25, 39, 35, "mid", h=448)
w.door(31, 35, 34, 37, "tt")
w.door(30, 23, 33, 25, "ct")
# garden B, outside the snail
w.room(57, 20, 64, 40, "b")
w.door(54, 23, 57, 26, "in")
w.door(54, 36, 57, 38, "in", h=112)
w.door(59, 40, 62, 53, "in", h=160)
# shortcuts
cuts = (("a", 25, 7, 28, 16, 25, 11, 28, 11.3), ("b", 36, 44, 39, 53, 36, 48.7, 39, 49), ("c", 39, 28, 47, 31, 43, 28, 43.3, 31), ("d", 17, 29, 25, 32, 20.7, 29, 21, 32))
for n, x0, y0, x1, y1, a, b, c, d in cuts:
    w.door(x0, y0, x1, y1, "in", h=120)
    w.weak(a, b, 0, c, d, 120, "wood", f"cut_{n}", health=110, material=1)
    w.noise_at(f"cut_{n}", "crash", (a + c) / 2, (b + d) / 2, 60, EVERYWHERE)
    w.lamp_at((x0 + x1) / 2 + (1.5 if n in "cd" else 0), (y0 + y1) / 2 + (1.5 if n in "ab" else 0), 100, 80)
for r in ((18, 0, 21, 4), (33, 3, 36, 7), (47, 12, 50.5, 15), (50.5, 31, 54, 34)):
    w.house(*r, "tt")
for r in ((42, 56, 45, 60), (28, 53, 31, 57), (13.5, 40, 17, 43)):
    w.house(*r, "ct")
w.dress(("tt", "ct", "b"))
w.pipe([(21, 7), (21, 11), (23.5, 11), (23.5, 16)])
w.grate("south", 21, 7.1, 0)
w.pipe([(43, 53), (43, 49), (41, 49), (41, 44)])
w.grate("north", 43, 52.9, 0)
w.pipe([(54, 30), (57, 30)])
w.sign("south", 22.8, 7, 70, ["9WADS", "KNEES ONLY"])
w.sign("west", 54, 28.4, 70, ["9WADS", "GARDEN, WET"])
w.lane(0, 12, 5, 50, "b", houses=False)
w.door(2, 7, 5, 12, "in")
w.door(5, 32, 10, 35, "in")
w.door(5, 45, 10, 48, "in")
w.lane(68, 10, 74, 50, "b")
w.lane(54, 0, 74, 5, "tt")
w.door(70, 5, 73, 10, "in", h=144)
w.door(64, 25, 68, 28, "in")
w.door(64, 36, 68, 38, "in")
w.room(64, 54, 74, 60, "ct")
w.door(69, 50, 72, 54, "in", h=144)
w.lane(20, 64, 60, 70, "ct")
w.door(22, 60, 25, 64, "in", h=144)
w.door(55, 60, 58, 64, "in", h=144)
w.marks = {"A": ("snail", "ARRIVED. FINALLY", (200, 110, 70)), "B": ("cactus", "HUG ME", (80, 150, 80))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.blockers, w.kiosks = ["kiosk", "bus", "crates"], [["SNAIL MAIL", "ARRIVES IN MAY"], ["ICE", "MOSTLY WATER"], ["KEYS CUT", "FINGERS TOO"], ["TODAY'S NEWS", "FROM TUESDAY"]]
w.flat(54, 5, """
############################
#BB.l#TT.P..SSS#KKKO#b.o.CC#
#BB..#.........#....#b...CC#
#BB..D...rrr...D....#b.....#
#....D...rrr...D..tt#.....s#
#CC..#.........#F.tt##DD####
###DD#####DD#####DD##......#
E.....................P....#
E..........................E
#RR.....>>>>>>>............E
#P......>>>>>>>........LLLL#
######DD#####DD######DDD####
#.........#......#.........#
#VV....tt.D..XX..D...dd...$#
#......tt.D..XX..D...c.....#
#.........#......#........L#
#pppp.pppp#......#........L#
#.........#..X.kk#.........#
#pppp..pp.#......#.PSSS..l.#
##EE##WW##########WW##EE####
""", """
############################
#TT..SSS#BB..l#BB..#M.b..os#
#.......#BB...#BB..D..b....#
W..rrr..#BB...#BB..D..b....#
W..rrr..#.....#....#.......#
#L.....P#CC..R#CC.d#......P#
##DD######DD####DD####DD####
N..........................#
N..........................N
#P......:::::::............N
#RR.....:::::::......LLLL..#
####DD########DD######DD####
#........#........#........#
#BB......#KKKO.F..#..SSS...#
#BB......D........D........#
#BB...CC.D....tt..D..rrr...#
#.....CC.#....tt..#..rrr..L#
#........#........#.......L#
#l.dd....#G....c..#P..TT...#
###WW###NN####WW#####NN#####
""", radio="Traffic: one snail, both lanes.")
w.flat(17, 40, """
######WW####EE########
#KKKOF..#....#SSS..TT#
#.......#....#.......#
#..tt...D....D..rrr..#
#..tt...D....D..rrr..#
#c......#....#......P#
###DD####....#####DD##
#BB.....#....#b..o.s.#
#BB.....#..^^#b......#
#BB.....D..^^#b......#
#.....CCD..^^#....M..#
#..l..CC#..^^#########
#########..^^D..BB..l#
W..SSS..#..^^D..BB...#
W.......#..^^#..BB...#
#.rrr...D....#.......#
#.rrr...D....#d...CC.#
#..TT..R#....#....CC.#
#########....#########
E................P...E
E....................E
#AAAA..............kk#
######DD#######DD#####
#M.M.M....#X..XX..G.G#
#........s#XX........#
######################
""", """
###WW####NN###WW######
#BB...l.#....#KKKO..F#
#BB.....#....#.......#
#BB.....D....D..tt...#
#....CC.D....D..tt.c.#
#L...CC.#....#G......#
####DD###....###DD####
#b....o.#....#SSS..TT#
#b....s.#..::#.......#
#b......D..::D..rrr..#
#......M#..::D..rrr..#
#########..::#P....R.#
#dd..LL.#..::#########
Wc......D..::D..SSS..#
W.......D..::D.......#
#.$.....#....#.rrr...#
#....P..#....#....TT.#
#########....#########
W....................W
W....................W
#P..>>>>>>>........LL#
#...>>>>>>>..........#
##DD##########DD######
#.....X..XX#..BB...CC#
#..pppp....#..BB.....#
######################
""", """
####WW###WW####WW#####
#TT..SSS#....#BB..CC.#
#.......#....#BB..CC.#
#..rrr..D....D.......#
#..rrr..D....D..l...d#
#P.....R#....#########
####DD###....#b...o.s#
#KKKO...#....#b......#
#......FD....D.......#
#.tt....D....D......M#
#.tt.c..#....#########
#########............#
W....................#
W....................#
##DD#####....###DD####
#......X#....#....XX.#
#.XX....#....#.......#
#########....#########
#............P.......W
N....................W
N...:::::::..........#
#P..:::::::.....SSS..#
######################
######################
######################
######################
""", radio="Neighbours on floor 3: stop planting things.")
w.flat(36, 7, """
######################
E...........#KKKO.F..#
E...........D........#
#..X.XX.....D..tt..G.#
#####DD#######DD######
#..................P.#
#.tt.c..tt.c..tt.c...#
#.tt....tt....tt.....#
#....................#
#c..................R#
#.tt.c..tt.....KKKKKK#
#.tt....tt.....K.....#
#..............K..VV.#
#....................E
#....................E
#SSS..SSS..<<<<<<<...#
#..........<<<<<<<..P#
####DD#######DD#######
#o..o.#..............#
#....s#..tt..c..tt...#
#.....#..tt.....tt...#
#######WW###EE###WW###
""", """
######################
W.SSS...#BB..CC#b.o.s#
W.......#BB..CC#b....#
#..rrr..#BB....#....M#
#..rrr..D......D.....#
#P..TT..D..l...D.....#
####DD#####DD#########
#....................#
#....................#
#LLLL.......#KKKO..F.#
#...........#........#
#..SSS......D..tt....#
#...........D..tt.c..#
#..rrr......#........N
#..rrr......#........N
#..........:::::::####
#....TT....:::::::####
#....................#
#.dd....R.......BB..l#
#..c............BB...#
#...............BB..A#
####NN####WW####WW####
""", radio="Cafe of the day: closed for shooting. Film shooting. Maybe.")
w.sign("south", 58.5, 5, 150, ["HOTEL SNAIL", "CHECK OUT BY 2041"], bg=(60, 90, 120), fg=(255, 240, 200))
w.sign("south", 45.6, 7, 150, ["CAFE", "TEA FIRST, BOMB LATER"], bg=(160, 90, 40), fg=(255, 240, 200))
# ---- roofs and ropes
w.meta["allowed"] = 3800
w.kinds["roof"] = (("wall", (214, 120, 86), (150, 70, 50)), ("tile", (196, 120, 90), (170, 96, 70)), "sky")
w.roof(54, 5, 68, 15, 256, "roof", hatch=(62, 9.5, "south"), ways=[("east", 53.95, 8, 0), ("west", 68.05, 13, 0, "rope")], gaps=[("south", 57, 59.5)],
       things=[("watertank", 65, 6.5), ("laundry", 58, 12.5), ("ac", 60, 7), ("chimney", 56, 9.5), ("seat", 66, 13.6), ("ac", 64.8, 10.4, 1)], name="hotel roof")
w.roof(36, 7, 47, 18, 256, "roof", hatch=(39, 15, "south"), ways=[("west", 47.05, 16.5, 0)], gaps=[("south", 40, 42), ("east", 8, 10)],
       things=[("vent", 42, 12), ("chimney", 38, 9), ("dish", 45, 13.5), ("laundry", 43.5, 15.4)], name="cafe roof")
w.team("T", 1, 1, 13, 6, yaw=0)
w.team("CT", 32, 54, 40, 59, yaw=180)
w.site("A", "THE CENTRE", 25, 25, 39, 35, 0, (31, 30), [-1, 9])
w.site("B", "THE GARDEN", 57, 20, 64, 40, 0, (60, 30), [1, 8])
w.board("A", "south", 28, 35, 150)
w.board("A", "north", 36, 25, 150)
w.board("B", "west", 64, 27, 150)
w.board("B", "west", 54, 29, 150)
w.pillar(35, 30, 0, 120, 44, "stone", 8)
w.basin(w.X(28), w.Y(27.6), 46, 58, 0, 30, 24, "stone", w.add("!water", liquid((50, 140, 150)), 2), wave=1)
w.crates((36.8, 33), (35, 26), (26, 32), (37.9, 28))
w.crates((16, 5.8), (22, 0.2), (31, 5), (37, 0.4), (38, 0.4, 64, 40), (44, 5.9), (52.4, 11), (47.2, 17), (47.2, 36), (43, 42.8), (38, 37.3), (31, 42.7), (16, 5.8, 64, 32))
w.crates((54, 53.3), (48, 58.8), (41, 53.3), (18, 58.8), (10.3, 46), (15.8, 38), (10.3, 27), (15.6, 20), (22, 21.7), (28, 16.4), (34.6, 21), (10.3, 17))
w.crates((57.3, 24), (62.8, 33), (57.2, 34), (61, 38.8))
w.crates((60, 22, 64, 48))
w.put(("bigcrate", 28, 5.7), ("stall", 44, 6.2), ("tower", 12, 34), ("planter", 50.5, 24), ("bigcrate", 38, 58.8))
w.tree(61.5, 27)
w.tree(58.6, 32, r=46)
w.tree(62, 21.6, r=40)
for x in (8, 20, 41):
    w.hang(w.X(x), w.Y(0), w.X(x + 3), w.Y(0) + 3, 130, 190, "cloth")
w.sign("south", 26.5, 7 + 0, 150, ["SHORT CUT", "BRING A HAMMER"]) if False else None
w.sign("south", 32, 7, 140, ["CENTRE", "1 LAP TO GO"])
w.sign("west", 54, 15, 140, ["CACTUS", "STRAIGHT ON"])
w.sign("north", 40, 53, 140, ["CENTRE", "TURN LEFT. AGAIN."])
w.sign("east", 10, 40, 140, ["YOU ARE", "STILL TURNING"])
w.button("south", 40, 44, 56, "snail", 6, ("RING", "SNAIL"))
w.noise_at("snail", "creak", 41, 42, 70)
w.say("snail", "THE SNAIL: I started in 1999. Nearly there.")
for n, q in {"red street": (30, 3.5), "red bend": (50, 20), "red inner": (36, 40), "blue street": (47, 56.4), "blue bend": (13, 30), "blue inner": (28, 19), "cut a": (26.5, 9), "garden path": (60.5, 47)}.items():
    w.place(n, *q)
w.sounds = sfx("crash", "creak")
w.finish()
