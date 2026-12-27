"""de_holdout: a farm where the attackers already live next to both sites. The round is the retake."""
from big import *

k = {"fi": (("hedge", (74, 108, 48)), ("flat", (150, 140, 74), 22), "sky"), "ya": (("plank", (168, 74, 56)), ("flat", (146, 116, 82), 16), "sky"), "ba": (("plank", (150, 104, 66)), ("plank", (132, 98, 62)), (96, 70, 46)),
     "ho": (("wall", (232, 222, 190), (120, 90, 60), (90, 130, 90)), ("plank", (140, 96, 58)), (190, 176, 146)), "cr": (("rock", (120, 104, 80)), ("flat", (112, 96, 70), 22), "sky")}
w = Big("de_holdout", "The Holdout", """
Terrorists: barn (A) and silo yard (B) are next door. Plant early, then hold.
Counter-Terrorists: you come too late. Retake the farm through field, orchard or creek.
""", (76, 69), k, sky="green", sun=(255, 240, 200, 120), amb=(170, 200, 240, 66), angle=140, longest=4100, budget=2000, frames="timber", kit=("hay", "logs", "cart", "cask", "hay", "bagpile"), pal={"leaf": (86, 126, 48)})
w.room(14, 25, 25, 36, "ho", 0, 176)
w.room(8, 40, 25, 55, "ba", 0, 320)
w.room(8, 4, 25, 20, "ya")
w.door(22, 36, 24.5, 40, "ho")
w.door(21.5, 20, 24.5, 25, "ho")
w.room(2, 8, 6, 52, "cr")
w.door(6, 13, 8, 16, "ya")
w.door(6, 44, 8, 47, "ba")
w.door(6, 29, 14, 32, "ho")
w.room(29, 42, 62, 57, "fi")
w.door(25, 46, 29, 50, "ba", h=176)
w.room(29, 27, 54, 34, "fi")
w.door(25, 29, 29, 32, "ho")
w.room(29, 3, 62, 15, "cr", -96, 480)
w.ramp("west", 25, 7, 31, 11, "cr", -96, 0)
w.room(54, 22, 65, 38, "ya")
w.room(56, 38, 61, 42, "fi")
w.ramp("north", 56, 13, 61, 22, "cr", -96, 0)
w.room(41, 34, 44, 42, "fi")
w.ramp("north", 38, 13, 42, 27, "fi", -96, 0)
w.pipe([(29, 21.5), (25, 18)]) if False else w.pipe([(38, 20), (31, 20), (31, 17.5), (25, 17.5)], z=-0) if False else None
w.pipe([(33, 27), (33, 17.5), (25, 17.5)])
w.grate("east", 25.05, 17.5, 0)
w.grate("south", 33, 27.05, 0)
w.lane(8, 60, 66, 66, "fi")
w.door(14, 55, 17, 60, "ba", h=144)
w.door(45, 57, 48, 60, "ba", h=144)
w.room(65, 22, 74, 38, "ya")
w.lane(66, 38, 72, 66, "fi")
w.B(54, 29.2, 0, 55, 34, 384, "fi_w", world=True)
w.marks = {"A": ("chicken", "BOSS OF THE BARN", (245, 235, 215)), "B": ("egg", "HER FAULT", (250, 190, 40))}
w.B(17.5, 27.2, 0, 25, 27.8, 176, "ho_w", world=True, top="NULL")
w.house(59.5, 24, 60.5, 31, "ya")
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.paper, w.blockers, w.kiosks = "wood", ["hay", "shed", "logs", "silo", "hedge"], []
w.flat(42, 15, """
#WW#######EE#####WW#####
#......P#......#KKKKO.F#
#.SSS...#......#.......#
#.......D......D...tt..#
#.rrr...D......D...tt..#
#.rrr...#......#.c.....#
#....TT.#..AA..#G......#
#########......#.......E
#ff..R..#......D.......E
#.......D......D..HHHH.#
#.tt....D......#..HHHH.#
#.tt.c..#......#.......#
#.......#..vv..#.kkk..X#
#LLLL...#..vv..#########
#########..vv..#b..o..s#
#BB....l#..vv..#b......#
#BB.....D..vv..D......M#
#BB.....D..vv..D.......#
#....CC.#..vv..#########
#....CC.#......#.......#
#########......D.pppp..#
#.......D......D.......#
#.XX.X..D......#.pppp..#
#########WWWWWW#########
""", """
##WW#####NNN#####WW#####
#BB..l..#......#BB...CC#
#BB.....#......#BB...CC#
#BB.....D......D.......#
#.......D......D..l....#
#..CC.P.#......#....dd.#
#..CC...#......#....c..#
#########......#########
#.......#......#.......W
#.HH.HH.D......D.......W
#.HH.HH.D......D..XX...#
#.......#......#.XXX...#
#..X....#..::..#.......#
#########..::..#########
#TT.....#..::..#BB..l..#
#.......#..::..#BB.....#
#..rrr..D..::..D.......#
#..rrr..D..::..D....CC.#
#.......#..::..#..P.CC.#
#SSS..R.#......#########
#########......#b.o.s..#
#LLL....D......D.......#
#.....$.D......D.......#
###WW####NNNNNN###WW####
""", radio="Farm news: the hen denies everything.")
w.flat(28, 34, """
####EE####WW#####WW#######
#........................#
#.kkkk......XXX....HHHH..#
#..................HHHH..E
#........................E
#..AAA..G.G..............#
######DD######...#########
#T.....#.....#...#KKKO..F#
#..SSS.D.....D...#.......#
#......D.tt..D...D..tt...#
#L....R#.tt.c#...D..tt.c.#
##############...#########
#..>>>>>>>...............#
#..>>>>>>>........P......#
#....................V...#
####WW###EE#######WW###WW#
""", """
###WW####WW####NN####WW###
#BB.l#BB..#BB..#BB..#BB.P#
#BB..#BB..#BB..#BB..#BB..#
#....#....#....#....#....#
#.d..#CC..#..R.#.CC.#.dd.#
###DD###DD###DD###DD###DD#
#........................W
#........................W
#####DD######DD#####DD####
#..........#TT.SSS#.LLLL.#
#..........#......#......#
#..........D.rrr..D...dd.#
#..:::::::.D.rrr..D...c..#
#..:::::::.#......#......#
#P.........#R....l#.P..$.#
###NN###WW####WW#####WW###
""", radio="Harvest: 400 bales. Missing: 1 tractor, 5 terrorists.")
w.sign("north", 45, 27, 150, ["FARMHOUSE", "BEWARE OF THE HEN"], bg=(150, 60, 50), fg=(255, 240, 210)) if False else None
w.sign("north", 34.6, 42, 150, ["WORKSHOP", "WE FIX, YOU BREAK"], bg=(150, 60, 50), fg=(255, 240, 210)) if False else None
w.sign("south", 35, 34, 150, ["WORKSHOP", "WE FIX, YOU BREAK"], bg=(150, 60, 50), fg=(255, 240, 210)) if False else None
# ---- roofs and ropes
w.kinds["roof"] = (("plank", (150, 70, 56)), ("plank", (120, 92, 60)), "sky")
w.roof(42, 15, 54, 27, 256, "roof", hatch=(50, 22, "north", "rope"), ways=[("south", 49.5, 27.05, 0), ("east", 41.95, 22, -96, "rope")], solid=[(42, 15, 46, 19)], gaps=[("east", 20, 23)],
       things=[("chimney", 48, 20), ("laundry", 50, 17), ("hut", 44.5, 24.4), ("seat", 52, 25.8)], name="farm roof")
w.roof(28, 34, 41, 42, 256, "roof", ways=[("west", 41.05, 36, 0)], hatch=(32, 36.5, "north"), gaps=[("north", 36, 38)],
       things=[("vent", 31, 40), ("chimney", 38.5, 40), ("dish", 36, 35.5), ("ac", 35, 38)], name="workshop roof")
w.team("T", 15, 28.2, 24, 35.6, yaw=0)
w.team("CT", 66, 24, 73, 36, yaw=180)
w.meta["contact"] = 6
w.site("A", "THE BARN", 8, 40, 25, 55, 0, (12, 49), [-24, -5])
w.site("B", "SILO YARD", 8, 4, 25, 20, 0, (15, 12), [-24, -5])
w.board("A", "west", 25, 53, 190)
w.board("B", "west", 25, 14, 180)
w.board("A", "west", 29, 53, 200) if False else None
w.board("B", "north", 21, 4, 180)
# hayloft around the barn, with its own stairs
w.B(8, 50.5, 132, 25, 55, 144, "wood", world="float")
w.ramp("north", 21.5, 43, 24.5, 50.5, "ba", 0, 144, room=False)
for x in (12, 18.5):
    w.pillar(x, 50.7, 0, 132, 12, "wood", 4)
for x, y in ((12, 45), (18.5, 45)):
    w.pillar(x, y, 0, 320, 14, "wood", 4)
w.put(("silo", 12, 16), ("silo", 12, 8), ("tank", 21, 6), ("hay", 10, 53, 1), ("bigcrate", 9.2, 42), ("truck", 58, 25.5, 0), ("boat", 45, 7), ("bigrock", 50, 11), ("bigrock", 34, 5), ("machine", 61, 34))
w.put(("hay", 23, 53, 1), ("hay", 15, 53.6, 0), z=144)
w.cover((33, 45), (38, 52), (36, 47.6), (43, 48), (47, 54), (49, 44), (53, 50), (57, 46), (59.5, 54), (32, 55), (22, 16), (18, 17), (9, 11), (14, 5), (22, 11), (15.5, 43), (12, 48), (3, 18), (5, 25), (3, 36), (5, 41), (16, 34.8), (23.6, 26))
w.cover((55, 6), (59.5, 11), (40, 5), (47, 13), (31, 13.8), kit=("boulder", "logs", "mossrock"), z=-96)
for x in (32, 36, 40, 46, 50):
    for y in (28.6, 32.4):
        w.tree(x + (y > 30) * 1.7, y, r=48, h=112)
w.B(44, 27, 0, 45, 30.6, 384, "fi_w", world=True)
w.B(36, 30.6, 0, 37, 34, 384, "fi_w", world=True)
w.house(40, 50.5, 44, 57, "fi")
w.house(51, 42, 54, 48, "fi")
w.B(29, 6, -96, 62, 8.4, -92, "fi_f")
w.wet(33, 6, -94, 62, 9, -84, rgb=(90, 120, 110), amount=140)
w.sofa = None
w.put(("sofa", 16, 27.4, 1), ("desk", 22.5, 34))
w.sign("west", 54, 35.4, 150, ["FARM", "VISITORS: NO"], bg=(150, 60, 50), fg=(255, 240, 210)) if False else None
w.sign("east", 54, 23.4, 150, ["RETAKE", "3 KM THAT WAY"], bg=(150, 60, 50), fg=(255, 240, 210))
w.sign("south", 11, 20, 150, ["SILO B", "GRAIN AND DRAMA"], bg=(150, 60, 50), fg=(255, 240, 210))
w.button("north", 11, 25 if False else 4, 56, "cow", 6, ("CALL", "THE COW"), bg=(150, 60, 50))
w.noise_at("cow", "cow", 14, 8, 60)
w.say("cow", "COW: I plant grass. You plant that. We are not the same.")
for n, q in {"field": (45, 51), "orchard": (47.5, 31), "farm lane": (4, 30), "loft side": (10, 45)}.items():
    w.place(n, *q)
w.place("creek", 50, 9.5, -96)
w.sounds = {"cow": (synth.fade(synth.tone(synth.np.interp(synth.t(1.7), [0, .4, 1.7], [130, 175, 110]), 1.7, "saw") * .6 + synth.noise(1.7, .1) * .15, .15, .5), False)}
w.finish()
