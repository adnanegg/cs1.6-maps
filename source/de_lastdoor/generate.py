"""de_lastdoor: one bombsite, five ways in, and a panel that lies about which one is being used."""
from big import *

k = {"ro": (("rock", (112, 116, 124)), ("flat", (196, 202, 212), 10), "sky"), "bu": (("wall", (128, 136, 128), (70, 84, 74), (210, 170, 50)), ("plate", (110, 116, 120)), (80, 86, 88)),
     "si": (("plate", (96, 106, 116)), ("tile", (120, 126, 130), (96, 100, 106)), (70, 74, 80)), "dr": (("brick", (82, 92, 84), (50, 58, 52)), ("flat", (74, 80, 74), 14), (54, 60, 56)),
     "of": (("wall", (196, 186, 160), (110, 80, 56)), ("tile", (160, 150, 130), (130, 116, 98)), (150, 146, 136))}
w = Big("de_lastdoor", "The Last Door", """
Terrorists: there is one target and five ways in. Pick one, fake the others.
Counter-Terrorists: every entrance has its own noise. Not every noise is true.

The panel in the guard hut plays any entrance you like.
""", (70, 62), k, sky="snow", frames="steel", kit=("jersey", "case", "drums", "military", "sacks"), sun=(220, 232, 255, 80), amb=(170, 190, 220, 60), angle=120, crate_rgb=(96, 112, 88), skyrgb=(196, 206, 220), pal={"leaf": (52, 86, 66)})
w.room(22, 0, 42, 8, "ro")
w.room(8, 8, 56, 15, "ro")
w.room(28, 15, 38, 25, "ro")
w.door(31, 25, 35, 31, "bu", h=144)                 # 1 blast door
w.room(8, 15, 14, 36, "ro")
w.door(14, 32, 19, 35, "bu")                        # 2 generator tunnel
w.room(16, 31, 21, 39, "bu")
w.door(21, 36, 24, 38.5, "bu")
w.room(50, 15, 56, 30, "ro")
w.door(52, 30, 54, 32, "of")                        # 3 offices
w.room(47, 32, 58, 38, "of")
w.door(42, 33, 47, 35, "of")
w.ramp("north", 58, 10, 62, 28, "bu", 0, 208)       # 4 roof gallery
w.door(56, 11, 58, 14, "bu")
w.room(58, 28, 62, 44, "bu", 208, 160)
w.room(44, 41, 62, 45, "bu", 208, 160)
w.door(42, 41, 44, 45, "si", 208, 112)
w.ramp("west", 14, 18, 24, 21, "dr", -160, 0, 128) if False else w.ramp("west", 14, 18, 25, 21, "dr", -160, 0, 144)   # 5 drain
w.room(25, 18, 28, 30, "dr", -160, 128)
w.ramp("north", 25, 30, 28, 40, "dr", -160, 0, 144)
w.room(17, 39, 20, 50, "bu")
w.room(17, 50, 31, 53, "bu")
w.room(24, 31, 42, 46, "si", 0, 352)                # the site
w.door(38, 46, 41, 50, "bu", h=144)
w.room(31, 50, 46, 60, "bu", 0, 208)
w.ramp("east", 46, 52, 56, 55, "bu", 0, 208)
w.room(56, 45, 60, 55, "bu", 208, 160)
for r in ((17, 11.5, 20, 15), (44, 8, 47, 12), (53, 24, 56, 27)):
    w.house(*r, "ro")
w.meta["contact"] = 4.5
w.lane(-2, 4, 3, 50, "ro")
w.room(-2, 50, 12, 56, "ro")
w.door(3, 10, 8, 13, "bu")
w.door(3, 28, 8, 31, "bu")
w.door(12, 51, 17, 53, "bu")
w.room(52, 2, 66, 8, "ro")
w.lane(66, 2, 72, 62, "ro")
w.door(58, 34, 66, 36, "of")
w.lane(46, 57, 66, 62, "ro")
w.marks = {"A": ("key", "WHO LOST THIS?", (230, 180, 50))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.paper, w.blockers = "cool", ["conts", "crates", "rock"]
w.flat(38, 15, """
#EE#####################
#......#dd.dd.dd#......#
#..AAA.#c..c..c.#.LLLL.#
#......D........D......#
#......D........D......#
####DD##........#......#
#......#dd.dd...###DD###
#.VV...#c..c....#......#
#......#........#..dd..E
#......###DD#####..c...E
####DD##.........D.....#
E......D.........D.....#
E......D..P...P..#.$...#
#......#.........#LLL..#
####DD####DD##DD####DD##
#.......#.......#......#
#.SSS...#..^^...#pppp..#
#.......#..^^...#......#
#..tt...D..^^...D.pppp.#
#..tt...D..^^...D......#
#.......#..^^...#.X.XX.#
###DD####.......####DD##
#.......D.......D......#
#.AAAA..D.......D..MM..#
E.......#...R...#......E
E.......#.......#..G.G.E
###DD####.......####DD##
#.......#.......#......#
#.b...o.D.......D.KKKO.#
#.b...s.D.......D......#
#.......#.......#..tt..#
#########EE###EE########
""", """
########################
#BB..BB#BB..BB..#......#
#BB..BB#BB..BB..#.dddd.#
#......D........D..c...W
#......D........D......W
#CC..CC#CC..CC..#LLLL..#
####DD####DD#######DD###
#......................#
#......................#
####DD####......####DD##
#......#..........#....#
#.SSS..D..........D.dd.#
#......D..........D.c..#
#.TT...#..........#..$.#
########..........######
#.......#..::...#......#
#.pppp..#..::...#b..o..#
W.......D..::...D......W
W.......D..::...D......W
#.pppp..#..::...#b..s..#
#.......#..::...#......#
###DD####.......####DD##
#......................#
#R.tt.tt...............#
#.tt.tt.........P......#
####DD###.......####DD##
#.......#.......#......#
#KKKKO..D.......D.BB.BB#
#.......D.......D.BB.BB#
#..tt.F.#.......#......#
#.......#.......#CC..CC#
###WW######WWW#####WW###
""", radio="Base: door 3 is closed. Or open. Or painted on.")
w.flat(3, 36, """
###EE#####################
#..........#..XX....XXX..#
#..kkkk....#.........X...#
#..........D.............#
E..........D.............#
E......G.G.#....pppp.....#
####DD##########...####DD#
#.......#......D...D.....#
#.>>>>>>>......D...#..AAA#
#.>>>>>>>......#...#.....#
#.......#......#...#.....#
#.......########...###DD##
#.......D..........D.....#
#..P....D..........D.....#
####DD####....#######....#
#.........#...#.....#....#
#..tt..tt.D...D.MM..#..P.#
E..tt..tt.D...D.....#....#
E.........#...#..b..#DD###
#KKKKOF...#...#..b.oD....#
####DD#####...#######....#
#.............#..........#
#.............D...SSS....#
#..VV.........D..........#
#.............#..........#
#R............#....TT....#
#.............#..........#
###########EE#############
""", """
##########################
#BB.BB.BB..#BB.CC#LLLLL..#
#BB.BB.BB..#BB...#.......#
W..........D.....D..dd...#
W..........D.....D..c....#
#CC.CC.CC..#.....#.......#
####DD#######DD#####DD####
#........................#
#.:::::::.........P......#
#.:::::::................#
#........................#
###DD####......####DD#####
#.......#......#.........#
#.SSS...D......D..BB..BB.#
W.......D......D..BB..BB.#
W..rrr..#......#.........#
#..rrr..#......#.CC...CC.#
#..TT...#......#.........#
#########......#####DD####
#b......D......D.........#
#b..o.s.D......D.........#
#########......#..kkkk...#
#..............#.........#
#..............#....X....#
#..............#...XX....#
W..............#.........#
W..SSS...tt....#.........#
##########################
""", radio="Snow today. Also yesterday. Also in the soup.")
# ---- roofs and ropes
w.kinds["roof"] = (("plate", (120, 126, 134)), ("flat", (206, 212, 222), 8), "sky")
w.roof(38, 15, 50, 31, 256, "roof", hatch=(45, 26.5, "north"), ways=[("east", 37.95, 17, 0), ("west", 50.05, 24, 0)], solid=[(38, 27, 42, 31)], gaps=[("south", 43, 46)],
       things=[("vent", 41, 20), ("vent", 41, 22), ("dish", 47.5, 18), ("dish", 48.5, 20.5), ("hut", 45, 23), ("ac", 48, 28.5)], name="office roof")
w.team("T", 24, 1, 40, 7, yaw=90)
w.team("CT", 34, 53, 45, 59.5, yaw=270)
w.site("A", "THE CORE", 24, 31, 42, 46, 0, (33, 39), [2, 9])
w.board("A", "south", 30, 46, 210, 160)
w.pillar(31, 42, 0, 352, 40, "metal", 8)
w.pillar(38, 42, 0, 352, 40, "metal", 8)
w.B(29, 35.4, 0, 36, 36.4, 352, "si_w", world=True, top="NULL")
w.crates((29.5, 32), (39, 32), (40, 32, 64, 44), (40.5, 39), (24.3, 44), (36, 44), (30, 33, 64, 40))
w.cont(29, 17, "red", "y")
w.cont(35, 20, "blue", "y", l=4)
w.crates((9, 18), (12.5, 25), (8.4, 31), (51, 20), (50.2, 27), (41, 8.2), (12, 9), (48, 13.6), (24, 5))
w.put(("truck", 37, 12, 0), ("silo", 10.5, 33))
w.put(("truck", 24, 12.5, 2), ("bigcrate", 33, 4))
for x, y in ((10, 13), (53, 17.5), (24, 13.6), (49, 9.4), (11, 29)):
    w.tree(x, y)
w.crates((17, 37.6), (19, 31.3), (56, 36.6), (49, 32.4), (38, 51), (42, 50.3), (32, 57))
w.table(50, 34.5, 53, 36)
w.crates((59, 34), (52, 41.2), z=208)
w.crates((26.6, 24), z=-160)
# every way in has a voice, and the hut has a button for each
hut = {"blast": ("clank", 33, 28, "BLAST DOOR"), "gen": ("buzz", 18.5, 35, "GENERATOR"), "office": ("creak", 45, 34, "OFFICE"), "roof": ("whoosh", 45, 43, "ROOF"), "drain": ("splash", 26.5, 27, "DRAIN")}
w.room(42, 1, 50, 6, "of")
w.door(42 - .0, 3, 42.5, 5, "of") if False else None
for i, (n, (wav, x, y, title)) in enumerate(hut.items()):
    z = {"roof": 208, "drain": -100}.get(n, 0)
    w.noise_at(n, wav, x, y, z + 60, LARGE)
    w.button("south", 43.4 + 1.4 * i, 6, 56, n, 6, (title.split()[0][:7], "FAKE"))
    r = {"blast": (31, 27, 35, 29), "gen": (16, 33, 18, 38), "office": (43, 33, 46, 35), "roof": (44, 41, 46, 45), "drain": (25, 28, 28, 30)}[n]
    w.zone_later("trigger_multiple", r[0], r[1], max(z, -160) if n != "drain" else -160, r[2], r[3], (z if n != "drain" else -160) + 150, target=n, wait=3)
w.sign("south", 46, 6, 130, ["INTERCOM", "PLEASE DO NOT LIE"], bg=(40, 60, 50), fg=(200, 255, 200))
w.sign("south", 33, 25, 200, ["THE LAST DOOR", "(THERE ARE 4 MORE)"], w=192, h=96)
w.sign("west", 14, 28, 150, ["DRAIN / GENERATOR", "WIPE YOUR FEET"])
w.sign("east", 50, 24, 150, ["OFFICES", "CLOSED SINCE LUNCH"])
w.board("A", "north", 33, 31, 230)
for n, q in {"road": (33, 20), "west pass": (11, 24), "generator": (18, 36), "east pass": (53, 22), "offices": (52, 33.4), "guard hut": (46, 3)}.items():
    w.place(n, *q)
w.place("roof gallery", 50, 43, 208)
w.place("drain", 26.5, 27, -160)
w.sounds = {**sfx("buzz", "creak", "whoosh"), "clank": (synth.at(1.2, (0, clank()), (.35, clank()), (.7, clank())), False), "splash": (synth.fade(synth.noise(.9, .5) * synth.decay(.9, 5), .01, .1), False)}
w.finish()
