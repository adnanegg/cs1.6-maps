"""Shafts, inclines, ramps and tanks that lab/walks.py tries with a real player. Positions in cells of 128 units."""
import math
UNIT, MID = 128, (24 * 128, 23 * 128)
U = lambda z: (">", z - 6)  # noqa: E731
HI, MINE = 176, -224


def along(name, z, goal, *p):
    """Walk from point to point."""
    steps = [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) * 128 / 205 + .15, 2)) for a, b in zip(p, p[1:])]
    return (name, (*p[0], z), steps, (None, None, goal))


low = ("<", MINE + 12)
TESTS = [
    ("over the big hole", (29.0, 14.7, HI), [("go", 0, 1.9), ("wait", 2)], (None, None, ("<", -90))), ("down the light well", (15.2, 32.5, HI), [("go", 0, 1), ("wait", 1)], (None, None, ("<", 6))), ("windlass in", (24.4, 23.3, HI), [("go", 90, 1), ("swim", 90, 5, 80), ("wait", 2)], (None, None, low)),
    ("old shaft up", (15.6, 13.2, MINE), [("climb", 270, 5.4)], (None, None, U(HI))), ("windlass shaft up", (24.4, 24.8, MINE), [("climb", 90, 5.4)], (None, None, U(HI))),
    ("vault shaft up", (15.6, 33.6, MINE), [("climb", 0, 3.4)], (None, None, U(0))), ("guest breather up", (31.2, 31.6, 0), [("climb", 0, 3)], (None, None, U(HI))), ("bunk breather up", (12.8, 17.4, 0), [("climb", 270, 3)], (None, None, U(HI))),
    ("old shaft down", (15.6, 14.3, HI), [("go", 270, 1), ("swim", 270, 5, 80), ("wait", 2)], (None, None, low)), ("hill tank", (36.1, 26.6, HI), [("climb", 0, 2)], (None, None, U(HI + 93))),
    ("yard tank", (11.03, 7.15, 0), [("climb", 120, 2.4)], (None, None, U(127))), ("road tank", (40.23, 41.65, 0), [("climb", 120, 2.4)], (None, None, U(127))), ("court tank", (41.0, 4.4, 0), [("climb", 0, 2.4)], (None, None, U(127))),
    along("ramp yard", 0, U(HI), (12.6, 6.6), (15, 11.8)), along("ramp south", 0, U(HI), (26.4, 5.6), (27.6, 11)), along("ramp north", 0, U(HI), (40.0, 38.0), (35.8, 32.3)), along("ramp road", 0, U(HI), (24.5, 40.3), (20.5, 35.8)),
    along("adit down", 0, low, (38.4, 7.6), (38.7, 10.9), (39, 13), (38.6, 15.6), (36.0, 15.8)), along("adit up", MINE, U(0), (36.8, 15.8), (38.6, 15.6), (39, 13), (38.7, 10.9), (38.4, 7.2)),
    along("decline down", 0, low, (43, 19.2), (41.3, 20), (39.8, 19.8), (38.4, 18.6), (35.2, 17.7)), along("decline up", MINE, U(0), (35.6, 17.8), (38.4, 18.6), (39.8, 19.8), (41.3, 20), (43, 19.2)),
    along("cutters down", 0, low, (25, 31.8), (27.4, 30.6), (28.4, 28.2), (26.2, 25.6)), along("cutters up", MINE, U(0), (26.4, 25.8), (28.4, 28.2), (27.4, 30.6), (25, 31.8)),
    along("home incline down", 0, low, (13.8, 17.8), (17, 17.4), (19.4, 19.8), (23, 23)), along("home incline up", MINE, U(0), (22.8, 22.9), (19.4, 19.8), (17, 17.4), (12.8, 17.95)),
    along("lobby incline down", 0, low, (35.8, 26), (32.8, 25.2), (30.4, 23.4), (30.6, 21.4), (31, 19.2)), along("lobby incline up", MINE, U(0), (31, 19.6), (30.6, 21.4), (30.4, 23.4), (32.8, 25.2), (37.4, 26.6)),
    along("main drive", MINE, low, (27.8, 14.6), (24.6, 15.8), (23.2, 19.4), (24.4, 23)), along("opal drive", MINE, low, (22.8, 25.6), (19.8, 27.4), (17.8, 29.4), (17.2, 31.8)), along("old drive", MINE, low, (17.2, 13), (20.4, 11.6), (23.8, 12.8), (28, 12.2)),
]
