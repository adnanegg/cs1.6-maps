"""Ladders, stairs and jumps that lab/walks.py tries with a real player. Positions in cells of 128 units."""
UNIT, MID = 128, (2560, 2432)
U = lambda z: (">", z - 6)  # noqa: E731
TESTS = [
    ("plaza corner", (15.5, 11.5, 0), [("go", 0, 1.4)], ((">", 17.5), None, None)), ("past the narrow part", (21, 13.2, 0), [("go", 0, 1.6)], ((">", 23.2), None, None)),
    ("ladder wheel engine", (29.45, 32.1, 0), [("climb", 90, 2.6)], (None, None, U(128))),
    ("ladder garden shaft", (21.85, 24.55, -144), [("climb", 180, 2.8)], (None, None, U(0))),
    ("ladder roof hatch", (25.5, 22.1, 128), [("climb", 0, 2.6)], (None, None, U(256))),
    ("ladder pool roof", (15.7, 20.85, 0), [("climb", 270, 4.5)], (None, None, U(256))),
    ("ladder shallow end", (10.35, 17.4, -56), [("climb", 180, 1.6)], (None, None, U(0))),
    ("ladder deep end north", (14.6, 18.7, -144), [("climb", 90, 2.8)], (None, None, U(0))),
    ("ladder deep end south", (14.2, 16.05, -144), [("climb", 270, 2.8)], (None, None, U(0))),
    ("ladder diving platform", (15.7, 16.75, 0), [("climb", 90, 1.35)], (None, None, U(108))),
    ("climbing dome", (11, 6.1, 0), [("climb", 90, 3)], (None, None, U(108))),
    ("ladder big wheel", (30.35, 29.6, 128), [("climb", 180, 1.35)], (None, None, U(275))),
    ("wall bars in the gym", (20.75, 18.5, 0), [("climb", 270, 2.8)], (None, ("<", 17.9), U(128))),
    ("pool stairs", (12.7, 13.12, 0), [("go", 0, 2.6)], (None, None, U(128))), ("pool stairs down", (15.7, 13.12, 128), [("go", 180, 2.6)], (None, None, ("<", 6))),
    ("flat stairs", (20, 6.75, 0), [("go", 0, 2.6)], (None, None, U(128))), ("house stairs", (27.5, 19.4, 0), [("go", 90, 2.4)], (None, None, U(128))), ("shop stairs", (36.25, 21.5, 0), [("go", 90, 2.6)], (None, None, U(128))),
    ("school stairs", (22.6, 14.5, 0), [("go", 0, 2.6)], (None, None, U(128))), ("garden steps", (24.6, 26.6, 0), [("go", 0, 2.4)], (None, None, U(128))), ("west steps", (5, 25.6, 0), [("go", 90, 2.8)], (None, None, U(128))),
    ("north steps", (11, 28, 0), [("go", 90, 2.8)], (None, None, U(128))), ("station steps", (19.5, 27, 0), [("go", 90, 2.4)], (None, None, U(128))), ("park steps", (32, 22.5, 0), [("go", 90, 2.6)], (None, None, U(128))),
    ("duct steps", (26.5, 5.5, 0), [("go", 180, 1.75), ("go", 135, .7)], (None, None, ("<", -138))), ("duct steps up", (23.5, 6, -144), [("go", 315, .3), ("go", 0, 2.4)], (None, None, U(0))), ("wheel steps", (28.7, 27.95, -144), [("go", 45, .5), ("go", 90, 2.6)], (None, None, U(0))),
    ("pool slope down", (10.6, 17.4, -56), [("go", 0, 1.6)], (None, None, ("<", -138))), ("pool slope up", (13.6, 17.4, -144), [("go", 180, 1.9)], (None, None, U(-56))),
    ("roof to roof over the alley", (18.6, 17, 256), [("jump", 180, .7, .36)], (("<", 17), None, U(256))), ("roof to roof back", (16.4, 17, 256), [("jump", 0, .7, .36)], ((">", 18), None, U(256))),
    ("covered way to the school", (15.5, 14.4, 128), [("go", 0, 2.4)], ((">", 18.3), None, U(128))), ("covered way to the pool", (18.6, 14.4, 128), [("go", 180, 2.4)], (("<", 15.9), None, U(128))),
    ("archway", (12.7, 8, 0), [("go", 90, 1.9)], (None, (">", 10.8), None)), ("on to the rink", (32, 30.75, 128), [("go", 0, .5)], ((">", 32.4), None, U(136))),
    ("drop from the balcony", (20.5, 10.6, 128), [("go", 90, .8), ("wait", .7)], (None, (">", 11), ("<", 6))), ("drop into the gym", (20.75, 17.5, 128), [("go", 90, 1.2), ("wait", .8)], (None, (">", 18), ("<", 6))),
]
