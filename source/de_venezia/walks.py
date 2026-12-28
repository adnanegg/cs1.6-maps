"""Bridges, the barge, stairs and the ways out of the water that lab/walks.py tries with a real player. Positions in cells of 128 units."""
UNIT, MID = 128, (2816, 2496)
U = lambda z: (">", z - 6)  # noqa: E731
UP, BED = 144, -150
W = ("wait", .3)
TESTS = [
    ("library stairs to the street", (20.7, 10, UP), [("go", 0, 3.6)], ((">", 24.2), None, None)), ("captain's stairs to the street", (24.6, 29.8, UP), [("go", 0, 3.4)], ((">", 28.1), None, None)),
    ("library stairs from the street", (24.4, 10, 0), [("go", 180, 3.2)], (None, None, U(UP))), ("captain's stairs from the street", (28.2, 29.8, 0), [("go", 180, 3)], (None, None, U(UP))),
    # steps out of the water: from the middle of the canal onto the quay
    ("riva west", (9.1, 17.4, -80), [("swim", 215, 3.6, -12), ("go", 270, .5)], (None, None, U(0))),
    ("riva north-west", (5.6, 19.1, -80), [("swim", 35, 3.6, -12), ("go", 90, .5)], (None, None, U(0))),
    ("riva long", (17.6, 25.4, -80), [("swim", 325, 3.6, -12), ("go", 270, .5)], (None, None, U(0))),
    ("riva turn", (24.9, 27.1, -80), [("swim", 145, 3.6, -12), ("go", 90, .5)], (None, None, U(0))),
    ("riva mid", (25.9, 22.7, -80), [("swim", 235, 3.6, -12), ("go", 180, .5)], (None, None, U(0))),
    ("riva corner", (27.6, 22.3, -80), [("swim", 55, 3.6, -12), ("go", 0, .5)], (None, None, U(0))),
    ("riva east", (29.4, 16.6, -80), [("swim", 35, 3.6, -12), ("go", 90, .5)], (None, None, U(0))),
    ("riva glass", (32.9, 14.9, -80), [("swim", 215, 3.6, -12), ("go", 270, .5)], (None, None, U(0))),
    ("riva fire", (27.4, 10.9, -80), [("swim", 305, 3.6, -12), ("go", 0, .5)], (None, None, U(0))),
    ("riva south", (25.9, 12.4, -80), [("swim", 235, 3.6, -12), ("go", 180, .5)], (None, None, U(0))),
    ("riva captain", (21.1, 34.9, -80), [("swim", 305, 3.6, -12), ("go", 0, .5)], (None, None, U(0))),
    # water way into B
    ("boat tunnel", (27, 11.5, -90), [("swim", 0, 3, 0)], ((">", 29.8), None, None)), ("boat steps into the glass hall", (29.8, 12.3, -60), [("swim", 0, 4.5, -14)], ((">", 32), None, U(0))),
    # stairs
    ("shed stairs", (1.45, 24.9, 0), [("go", 90, 2.6)], (None, None, U(UP))), ("shop stairs", (20, 20.4, -16), [("go", 0, 2.8)], (None, None, U(UP))), ("house stairs", (12.95, 10.4, 0), [("go", 90, 2.6)], (None, None, U(UP))),
    ("library stairs down", (20.7, 10, UP), [("go", 0, 2.8)], ((">", 23.4), None, ("<", 6))), ("library stairs up", (23.8, 10, 0), [("go", 180, 2.8)], (None, None, U(UP))),
    ("bakery stairs", (31.4, 19.19, 2), [("go", 90, 2.4)], (None, None, U(UP))), ("net stairs", (14.35, 29.45, 0), [("go", 90, 2.4)], (None, None, U(UP))), ("captain's stairs up", (27.7, 29.8, 0), [("go", 180, 2.8)], (None, None, U(UP))),
    ("coal steps", (41.8, 3.4, 0), [("go", 180, 2.4)], (None, None, U(UP))),
    # rooms above the streets
    ("house over the calle", (17.6, 21.95, UP), [("go", 180, 1.6)], (("<", 15.6), None, U(UP))), ("house over the canal", (19, 31, UP), [("go", 0, 2.2)], ((">", 21.8), None, U(UP))), ("over the arch", (15, 13, UP), [("go", 0, 1.8)], ((">", 17.1), None, U(UP))),
    ("loft window", (3.4, 28.7, UP), [("jump", 0, 1.1), W], ((">", 4.2), None, ("<", 40))), ("loft way out", (6, 31.5, UP), [("go", 0, .8), W], ((">", 6.6), None, ("<", 6))), ("gallery drop", (38.6, 4.3, UP), [("go", 180, 1.0), W], (("<", 37), None, ("<", 6))),
    ("flat to the quay", (23.5, 21.8, UP), [("go", 0, .8), W], ((">", 24), None, ("<", 6))),
]
