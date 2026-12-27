"""de_avalanche: a mountain pass. Shoot the supports and the fast road is closed until the next round."""
from big import *

k = {"sn": (("rock", (150, 162, 184)), ("flat", (206, 214, 228), 8), "sky"), "ca": (("rock", (104, 116, 138)), ("flat", (120, 130, 150), 20), (84, 94, 116)), "lo": (("plank", (150, 100, 60)), ("plank", (124, 84, 54)), (110, 76, 50)), "sk": (("plate", (196, 60, 52), (120, 40, 40)), ("plate", (150, 156, 164)), "sky")}
w = Big("de_avalanche", "The Avalanche", """
Terrorists: climb from the valley. Cable car station (west) or mountain lodge (east).
Counter-Terrorists: shoot the red wooden supports on a road and the mountain closes it.
The caves always stay open.
""", (78, 72), k, sky="snow", sun=(236, 240, 255, 86), amb=(160, 186, 230, 60), angle=300, pitch=-40, frames="timber", kit=("logs", "boulder", "bigrock", "sacks", "cask", "longbox"), skyrgb=(196, 208, 226), pal={"leaf": (40, 86, 72)}, crate_rgb=(130, 92, 60))
H = 208
w.room(28, 0, 48, 10, "sn")
w.lane(6, 4, 28, 10, "sn")
w.lane(48, 4, 72, 10, "sn")
w.lane(6, 10, 12, 20, "sn")
w.ramp("north", 6, 20, 12, 38, "sn", 0, H)
w.room(4, 38, 24, 58, "sk", H)
w.lane(66, 10, 72, 28, "sn")
w.ramp("north", 66, 28, 72, 44, "sn", 0, H)
w.room(54, 46, 74, 62, "lo", H, 272)
w.door(67, 44, 71, 46, "lo", H, 144)
# caves
w.door(36, 10, 39, 18, "ca", h=144)
w.room(28, 18, 48, 32, "ca", 0, 256)
w.ramp("west", 16, 22, 28, 26, "ca", 0, H)
w.room(13, 22, 16, 38, "ca", H, 144)
w.ramp("east", 48, 24, 60, 28, "ca", 0, H)
w.room(60, 24, 63, 46, "ca", H, 144)
w.ramp("north", 36, 32, 40, 50, "ca", 0, H)
w.room(30, 50, 48, 56, "sn", H)
w.door(33, 56, 36, 62, "lo", H, 144)
w.door(12, 14, 28, 17, "ca", h=128) if False else None
w.room(30, 62, 48, 72, "sn", H)
w.room(12, 58, 18, 66, "sn", H)
w.lane(18, 62, 30, 68, "sn", H, houses=False)
w.lane(48, 65, 68, 71, "sn", H)
w.door(62, 62, 65, 65, "lo", H, 144)
# frozen stream: crawl from the valley into the big cave
w.pipe([(56, 10), (56, 20), (48, 20)], tex=(120, 160, 190))
w.grate("north", 56, 10.1, 0)
w.sign("south", 58.4, 10, 90, ["9WADS", "FROZEN VERSION"], bg=(60, 90, 120), fg=(230, 250, 255))
w.meta["allowed"] = 4600
w.marks = {"A": ("sock", "LOST ON THE LIFT", (210, 70, 60)), "B": ("teapot", "HOT. FINALLY", (200, 120, 60))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)

w.paper, w.blockers = "wood", ["rock", "logs", "shed", "crates"]
w.flat(24, 32, """
########################
#pppp.pppp.#.kkkk......#
#..........D...........E
#pppp.pppp.D......G.G..E
#..........#...........#
######DD#######DD#######
#......................#
#.X..XX................#
#....XX....XXX.........#
#..........XXX...XX....#
####DD#####..#####DD####
#.........#..#.........#
#.AAAAAA..#..#.b.b.o.o.#
#.........D..D.b.b.....#
#..SSSS...D..D.....s.s.#
#.........#..#.........#
####DD#####..#####DD####
#......................#
#......................E
#..P...>>>>>>>......P..E
#......>>>>>>>.........#
####DD#############DD###
#.........#............#
#.KKKKOF..#..f....SSS..#
#.........D............#
#..tt.tt..D...rrrr.....#
#..tt.tt..D...rrrr.....#
#.........#.......RR...#
####DD########DD########
#......................#
#.VV...........dddd....#
#..............c..c....#
#......................#
#...SSS..........LLLL..#
#......................#
########WW##EE##########
""", """
########################
#BB..CC#BB..CC#BB..CC..#
#BB....#BB....#BB......#
#......#......#........#
#..l...#..l...#....l...#
####DD####DD#####DD#####
#......................#
#......................#
#####DD####..#####DD####
#.........#..#.........#
#.BB.BB...#..#..BB.BB..#
#.BB.BB...D..D..BB.BB..#
#.........D..D.........#
#..CC.CC..#..#..CC.CC..#
#.........#..#.........#
####DD#####..#####DD####
#......................#
#......................#
#......:::::::.........#
#......:::::::.........#
#......................#
####DD########DD########
#.........#............#
#.b..o.s..#..SSS..SSS..W
#.b.......D............W
#.........D...tttt.....#
#.........#...tttt.....#
####DD#####...........P#
#.........#..TT...R....#
#..LLLL...#............#
#.........########DD####
#.dd..............l....#
#.c....................#
#......................W
#......................W
##########NNNN##########
""", radio="Ski lift: closed. Gravity: open.")
# ---- roofs and ropes
w.kinds["roof"] = (("plank", (150, 100, 60)), ("flat", (214, 222, 236), 6), "sky")
w.roof(24, 32, 36, 50, 256, "roof", hatch=(29.5, 38, "north", "rope"), ways=[("east", 23.95, 43, 208), ("west", 36.05, 43.5, 0, "rope")], solid=[(30, 32, 36, 38)], gaps=[("north", 31, 34)],
       things=[("chimney", 27, 47), ("chimney", 33.4, 41), ("solar", 30, 45), ("hut", 26, 38.4), ("vent", 33, 47)], name="cabin roof")
w.team("T", 30, 1, 46, 8, yaw=90)
w.team("CT", 32, 63, 46, 71, z=H, yaw=270)
w.site("A", "CABLE CAR", 4, 38, 24, 58, H, (13, 49), [0, 10])
w.site("B", "LODGE", 54, 46, 74, 62, H, (63, 54), [0, 12])
w.board("A", "east", 4, 50, H + 170)
w.board("A", "north", 16, 4, 170)
w.board("B", "west", 74, 54, H + 150)
w.board("B", "north", 60, 4, 170)
# the two slides: rock and snow wait inside the slope
w.add("snowy", rock((196, 206, 222)), 3)
for i, (x0, x1, move, gx, sx, y0, side) in enumerate(((0, 5.9, "east", 9, 11.6, 25, "west"), (72.1, 78, "west", 69, 66.4, 33, "east"))):
    n = f"slide{i}"
    w.gate(n, x0, y0, 40, x1, y0 + 2.6, 330, "snowy", move, stay=-1, speed=620, shut=False, dmg=300, glow=(gx, y0 - 1, 200))
    w.B(sx - .4, y0 - 2.4, 0, sx + .4, y0 - 1.6, 210, "wood")
    w.weak(sx - .55, y0 - 2.55, 90, sx + .55, y0 - 1.45, 150, "red", n, health=60, material=1, shut=False)
    w.noise_at(n, "avalanche", gx, y0, 220, EVERYWHERE)
    w.after(w.say, n, ("WEST", "EAST")[i] + " ROAD: closed by the mountain.", everyone=True)
# scenery
for x, y, z in ((9, 13, 0), (24, 8.6, 0), (52, 9, 0), (70.6, 14, 0), (31.4, 1.4, 0), (46.6, 1.6, 0), (22.6, 40, H), (5.6, 56.6, H), (31.4, 70.6, H), (46.6, 54.6, H)):
    w.tree(x, y, z, r=46)
w.B(7, 44, H, 11, 46.4, H + 100, "yellow", world=True)
w.B(8.8, 45, H + 100, 9.2, 45.4, H + 330, "dark", world="float")
w.B(4, 44.9, H + 330, 24, 45.5, H + 338, "dark", world="float")
w.put(("sofa", 58, 48.4), ("sofa", 70, 60.4), ("cask", 73, 48), ("desk", 56, 60), ("bigcrate", 22, 56), ("tower", 20, 43), z=H)
w.B(66, 57, H, 68.4, 59.4, H + 272, "stone", world=True)
w.cover((31, 20), (45, 30), (44, 21), (33, 29.6), (30, 30), (34, 6), (43, 7.6))
w.cover((6, 40), (15, 55.6), (17, 45), (8, 54), (32, 52), (45, 52), (57, 57), (60, 50), (68, 50), (72, 56), (15, 62), (24, 66.6), (37, 70), z=H)
w.button("west", 74, 50, H + 56, "echo", 7, ("SHOUT", "HELLO"), bg=(60, 90, 120))
w.noise_at("echo", "echo", 64, 54, H + 100, EVERYWHERE)
w.say("echo", "THE MOUNTAIN: Hello yourself. Keep it down, I am loaded.")
w.sign("south", 9, 10 + 0, 0, ["x", "x"]) if False else None
w.sign("east", 6, 14, 150, ["FAST ROAD", "UNTIL IT IS NOT"], bg=(60, 90, 120), fg=(255, 255, 255))
w.sign("west", 72, 20, 150, ["FALLING ROCKS", "THEY PRACTISE"], bg=(60, 90, 120), fg=(255, 255, 255))
w.hum("wind", 39, 53, H + 120, LARGE)
for n, q in {"valley": (24, 6), "west road": (9, 17), "east road": (69, 20), "big cave": (38, 25)}.items():
    w.place(n, *q)
for n, q in {"pass": (39, 53), "west cave": (14.5, 32), "east cave": (61.5, 36), "ridge path": (56, 68)}.items():
    w.place(n, *q, H)
w.levels = [0, H]
w.sounds = {**sfx("wind"), "avalanche": (rumble(4.5), False), "echo": (synth.at(2.4, *((i * .55, synth.fade(synth.tone(synth.np.interp(synth.t(.45), [0, .2, .45], [240, 330, 210]), .45, "saw") * .5 / (i + 1), .05, .15)) for i in range(4))), False)}
w.finish()
