"""Ladders, stairs, gangways, swims and tight corners that lab/walks.py tries with a real player. Positions in plan units."""
UNIT, MID = 1, (2800, 2700)
U = lambda z: (">", z - 8)  # noqa: E731
W = ("wait", .3)
TESTS = [
    # the galleon
    ("gangway to the west door", (1040, 3240, 24), [("go", 0, 1.4)], ((">", 1260), None, None)), ("east door", (1760, 3430, 24), [("go", 180, 1.4)], (("<", 1520), None, None)),
    ("hold stairs up", (1400, 3510, 16), [("go", 90, 1.6)], (None, None, U(152))), ("hatch, straight down", (1400, 3140, 152), [("go", 90, .5), ("wait", .8)], (None, None, ("<", 60))),
    ("stairs to the quarterdeck", (1247, 2965, 152), [("go", 270, 1.4)], (None, None, U(290))), ("cabin door", (1400, 2880, 152), [("go", 270, 1.0)], (None, ("<", 2760), None)),
    ("walk out through the breach", (1320, 3640, 16), [("go", 45, 1.0), ("swim", 0, 1.8, 40)], ((">", 1570), None, None)),
    
    # shelves, brig, fort
    ("fort steps down", (3760, 4560, 160), [("go", 270, 2.4)], (None, ("<", 4100), ("<", 40))), ("fort steps up", (3760, 4010, 24), [("go", 90, 2.4)], (None, (">", 4500), U(160))),
    # town
    ("beach to the west pier", (2420, 960, 8), [("go", 90, 1.0)], (None, (">", 1150), U(40))), ("beach to the east pier", (2950, 960, 8), [("go", 90, 1.0)], (None, (">", 1150), U(40))),
    ("through the hull house", (3230, 1640, 40), [("go", 90, 1.4)], (None, (">", 1820), None)),
    # cave
    ("into the cave", (4720, 1960, 24), [("go", 0, 1.4)], ((">", 4980), None, None)), ("gallery drop", (5190, 2300, 160), [("go", 270, .8), ("wait", .8)], (None, ("<", 2200), ("<", 60))),
    ("over the sloop", (4060, 1870, 24), [("go", 30, 2.4)], ((">", 4330), None, None)),
    # places the checker called tight
    ("tight: beside the sloop", (4160, 1884, 24), [("go", 0, .5), ("go", 180, .9)], (("<", 4100), None, None)),
]
