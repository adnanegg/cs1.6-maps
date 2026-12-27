"""de_roundabout: the police start in the middle and the attackers drive around them."""
from big import *

k = {"st": (("wall", (196, 190, 178), (90, 96, 110), (60, 60, 70)), ("road", (84, 86, 92)), "sky"), "al": (("brick", (156, 92, 72), (90, 66, 58)), ("pave", (120, 116, 110)), "sky"),
     "hq": (("wall", (206, 214, 224), (44, 78, 140), (240, 240, 240)), ("tile", (200, 204, 210), (150, 160, 176)), (170, 176, 184)), "ga": (("wall", (170, 170, 160), (220, 150, 40)), ("plate", (120, 122, 126)), (110, 112, 116)),
     "ma": (("wall", (176, 206, 170), (50, 110, 80), (250, 240, 200)), ("tile", (226, 220, 200), (190, 110, 80)), (180, 170, 150))}
w = Big("de_roundabout", "The Roundabout", """
Terrorists: circle the police station. Garage (A) in the northwest, market (B) in the east.
Counter-Terrorists: you are surrounded. That was the plan of the architect.
""", (66, 61), k, sky="city", frames="dark", kit=("jersey", "tyres", "gascage", "case", "drums"), sun=(255, 236, 210, 100), crate_rgb=(120, 100, 80))
w.room(10, 8, 50, 16, "st")
w.room(10, 44, 50, 52, "st")
w.room(10, 16, 18, 44, "st")
w.room(42, 16, 50, 44, "st")
w.room(24, 24, 36, 36, "hq", 0, 208)
for r in ((28, 18 - 2, 31, 24), (31, 36, 34, 44), (18, 30, 24, 33), (36, 27, 42, 30)):
    w.door(*r, "hq", h=136)
w.room(20, 18, 26, 22, "hq", 0, 144)
w.door(26, 19, 28, 21, "hq", h=112)
w.door(18, 19, 20, 21, "hq", h=112)
w.room(23, 0, 39, 6, "al")
w.door(29, 6, 33, 8, "al", h=144)
# alleys outside the ring
w.room(3, 1, 23, 5, "al")
w.room(3, 5, 7, 40, "al")
w.door(7, 26, 10, 29, "al")
w.room(39, 1, 60, 5, "al")
w.room(56, 5, 60, 20, "al")
# A garage
w.room(0, 40, 8, 58, "ga", 0, 224)
w.door(8, 46, 10, 50, "ga", h=160)
w.door(8, 40.5, 10, 43, "ga")
w.room(8, 54, 24, 58, "ga", 0, 160)
w.door(20, 52, 23, 54, "ga")
# B market hall
w.room(53, 22, 64, 40, "ma", 0, 256)
w.door(50, 24, 53, 28, "ma", h=160)
w.door(57, 20, 59, 22, "ma")
w.door(56, 40, 59, 46, "ma")
w.room(50, 46, 60, 50, "al")
for r in ((27, 10.5, 34, 13.5), (28, 46.5, 33, 49.5), (12.5, 27, 15.5, 31), (44.5, 29.5, 47.5, 34)):
    w.house(*r, "st")
w.dress(("st",))
w.sewer((15.5, 10.5, 17.7, 22.2), (17.7, 20, 46.6, 22.2), (44.4, 22.2, 46.6, 46))
w.shaft(16.6, 11.4, -192, 0, "north")
w.shaft(22.6, 21.1, -192, 0, "west")
w.shaft(45.5, 45.1, -192, 0, "south")
w.sign("north", 16.6, 8, 130, ["9WADS", "SHORTCUT, NO REFUND"], bg=(60, 70, 50), fg=(210, 230, 150))
w.meta["contact"] = 3
w.house(5, 20, 7, 23, "al")
w.house(3, 10, 5, 12, "al")
w.lane(24, 54, 66, 60, "al")
w.door(40, 52, 43, 54, "ga")
w.door(56, 50, 59, 54, "ga")
w.lane(66, 1, 72, 60, "al")
w.room(60, 1, 66, 5, "al")
w.door(64, 30, 66, 33, "ma")
w.lane(-6, 14, -1, 52, "al", houses=False)
w.door(-1, 16, 3, 19, "ga")
w.door(-1, 47, 0, 50, "ga")
w.marks = {"A": ("wheel", "ONE LEFT", (220, 150, 40)), "B": ("fish", "FRESH-ISH", (70, 130, 170))}
# ---- buildings, drawn by hand (see maplib/flats.py for the letters)
w.paper, w.blockers, w.kiosks = "cool", ["bus", "kiosk", "conts"], [["FALAFEL", "ROUND ON PURPOSE"], ["MAPS", "ALL CIRCLES"], ["TYRES", "ROUND ONES"]]
w.flat(18, 36, """
####EE##########EE########
#..........#.............#
#.VV.......D......dd.dd..#
#..........D......c..c...#
#.tt..tt...#.............#
#.tt..tt...#####DD########
#..........#......#.KKKOF#
####DD######......D......#
E.........D.......D.tt...#
E.........D..^^...#.tt...#
#..SSS....#..^^...####DD##
#.........#..^^...#......#
#..P......#..^^...#.b.o.s#
###DD######..^^...#.b....#
E..................D.....#
##########################
""", """
####WW####NN####WW####WW##
#BB....#........#LLLL....#
#BB....D........D........#
#...CC.D........D..dd.dd.#
#...CC.#........#..c..c..#
#####DD##......####DD#####
#................#.......#
#................D..TT...#
#######.......P..D..rrr..#
#.b.o.#......::..#..rrr..#
#.b...D......::..#..SSS..#
#....s#......::..#########
#..M..#......::..#.XX..X.#
#######......::..D.......#
#................D....XX.#
##########################
""", radio="Traffic: first exit, second exit, third exit, tea.")
w.flat(50, 5, """
#####WW#####
#KKKKKKOF..#
#..........#
#..tt..tt..#
#..tt..tt..#
E..........#
E..........#
####DD######
#..........#
#.^^.......#
#.^^..RR...#
#.^^.......#
#.^^.......E
#.^^.......E
#..........#
####DD######
#....#.....#
#.MM.D.....#
#....D..P..#
#.MM.#.....#
########DD##
E..........#
E...SSS....#
#..........E
#..tt......E
####DD######
#..........#
#.pppp..XX.#
#.......XX.#
#..........E
#.pppp.....E
#..........#
#...X......#
###EE#######
""", """
############
#BB...#BB..#
#BB...#BB..#
#.....D....#
W..CC.D.CC.W
W..CC.#.CC.W
###DD##DD###
#..........#
#..........#
#.::....LLL#
#.::.......#
#.::.......W
#.::.......W
#.::..P....#
#..........#
###DD###DD##
#b..o#.....#
#b...#.dd..#
#...s#.c...#
########DD##
#..........#
W.SSS......#
W......TT..#
#.rrr......#
###DD#######
#....#KKKO.#
#.BB.#.....#
#.BB.D.tt..W
#....D.tt..W
#..l.#.....#
#....###DD##
#..........#
#..........#
###WW###WW##
""", radio="Laundry song is off. Only soap sounds.")
# ---- roofs and ropes
w.kinds["roof"] = (("plate", (130, 136, 146), (100, 106, 116)), ("flat", (110, 112, 118), 14), "sky")
w.roof(18, 36, 31, 44, 256, "roof", hatch=(24, 42.5, "north"), ways=[("east", 17.95, 42, 0)], gaps=[("north", 20, 22)], things=[("ac", 21, 38), ("ac", 21, 40, 1), ("ac", 23, 39), ("solar", 28, 38), ("watertank", 29.4, 42)], name="depot roof")
w.roof(50, 5, 56, 22, 256, "roof", hatch=(52.5, 17.5, "north"), ways=[("west", 56.05, 13, 0), ("east", 49.95, 14, 0, "rope")], solid=[(50, 5, 56, 8)], gaps=[("east", 16, 18)], things=[("vent", 53, 11, 1), ("hut", 54.6, 15), ("dish", 54.6, 20.4)], name="corner roof")
w.team("T", 24, 1, 38, 5.5, yaw=90, cols=8)
w.team("CT", 25, 25, 35, 35, yaw=90)
w.site("A", "GARAGE", 0, 40, 8, 58, 0, (4, 50), [3, 10])
w.site("B", "MARKET", 53, 22, 64, 40, 0, (59, 31), [2, 10])
w.board("A", "east", 0, 50, 150)
w.board("A", "west", 10, 45, 180, 96)
w.board("B", "west", 64, 31, 170)
w.board("B", "west", 53, 31.5, 180, 96) if False else w.board("B", "east", 42, 31.5, 180) if False else None
for x, y in ((56, 26), (61, 26), (56, 36), (61, 36)):
    w.pillar(x, y, 0, 256, 22, "white")
w.table(57, 28, 60, 29.5)
w.table(57, 33, 60, 34.5)
w.crates((62.8, 23), (62.8, 33), (54, 38.8), (58, 24, 64, 40))
w.cont(1, 42, "blue", "x", l=4)
w.crates((0.3, 46), (6.6, 52), (3, 55), (4, 55, 64, 40), (14, 56.8), (21, 54.2))
w.car(1, 47.6, "white")
w.car(13, 10, "yellow")
w.put(("truck", 39, 14.4, 0), ("bigcrate", 24.5, 10), ("truck", 36.5, 50.5, 0), ("tower", 12, 23))
w.car(44, 20, "blue", "y")
w.car(47.6, 38, "white", "y")
w.car(11, 34, "green", "y")
w.car(20, 49.8, "red")
w.crates((20, 14.8), (36, 8.3), (10.2, 22), (16.8, 26), (16.8, 38), (24, 44.2), (38, 50.8), (45, 44.4), (42.2, 36), (48.8, 30), (45, 10))
w.crates((3.2, 14), (5.8, 24), (3.2, 33), (14, 3.8), (45, 1.2), (52, 3.8), (56.2, 12), (52, 46.2))
w.table(28, 32, 32, 33.2)
w.crates((24.3, 24.3), (34.6, 34.7), (22, 18.2, 64, 48))
w.sign("south", 34.4, 24 + 12, 120, ["POLICE HQ", "EXITS: ALL OF THEM"], bg=(44, 78, 140), fg=(255, 255, 255)) if False else None
w.sign("north", 34, 16 + 0, 0 + 150, ["x", "x"]) if False else None
w.sign("south", 24, 16, 160, ["POLICE HQ", "NO PARKING. YES, YOU."], bg=(44, 78, 140), fg=(255, 255, 255))
w.sign("north", 26, 44, 160, ["POLICE HQ", "BACK DOOR"], bg=(44, 78, 140), fg=(255, 255, 255))
w.sign("west", 50, 42, 150, ["MARKET  B", "FRESH-ISH FISH"], bg=(50, 110, 80), fg=(255, 250, 220))
w.sign("east", 10, 38, 150, ["GARAGE  A", "KEYS IN THE CAR"], bg=(220, 150, 40), fg=(30, 30, 30))
w.button("south", 26, 36, 60, "siren", 8, ("SIREN", "TEST"), bg=(44, 78, 140), tex="blue")
w.noise_at("siren", "alarm", 30, 30, 150, EVERYWHERE)
w.say("siren", "POLICE HQ: This is a test. We do not know what it tests.", everyone=True)
for n, q in {"south road": (24, 12), "west road": (17, 24), "north road": (36, 45.5), "east road": (46, 24), "west alley": (5, 20), "east alley": (58, 12), "cells": (23, 20), "back lane": (14, 56)}.items():
    w.place(n, *q)
w.sounds = sfx("alarm")
w.finish()
