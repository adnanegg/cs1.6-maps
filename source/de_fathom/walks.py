"""Stairs, tunnels (dry, and flooded: "high ..."), the swims through the canyon and the ways out of the pools, tried with a real player (lab/walks.py). Cells of 128 units."""
import math
UNIT, MID = 128, (24 * 128, 17 * 128)
S, UP, DECK = -272, 144, 252


def along(name, z, goal, *p, end=(), wet=False, pitch=0, speed=None):
    v = speed or (150 if wet or name.startswith("high ") else 205)
    steps = [("swim" if wet else "go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) * 128 / v + .15, 2), *([pitch] if wet else [])) for a, b in zip(p, p[1:])]
    return (name, (*p[0], z), steps + list(end), goal)


over = lambda v: (">", v - 6)  # noqa: E731
TESTS = [
    along("atrium stair up", 0, (None, None, over(UP)), (28.7, 15), (25.9, 15)), along("atrium stair down", UP, (None, None, ("<", 8)), (25.7, 15), (28.7, 15)),
    along("pool stair up", 0, (None, None, over(UP)), (16, 26.2), (19, 26.2)), along("pool stair down", UP, (None, None, ("<", 8)), (19, 26.2), (16, 26.2)),
    along("cable way", UP, (None, (">", 26), None), (26.2, 20.9), (24.9, 23.3), (24.6, 26.3)), along("catwalk", UP, (None, (">", 33.4), None), (20.46, 26.4), (20.46, 33.8)),
    along("dais north", 0, (None, None, over(48)), (43.4, 29.9), (45, 29.9)), along("dais south", 0, (None, None, over(48)), (43.4, 25.7), (45, 25.7)),
    along("down from the catwalk", UP, (None, None, ("<", 8)), (20.4, 33.8), (18.9, 33.8)), ("up to the catwalk", (18.8, 33.8, 0), [("climb", 0, 2.4)], (None, None, over(UP))),
    ("dive from the dock", (7.3, 5, -60), [("swim", 24, 6, 20)], ((">", 11), None, None)), ("dive from the pool", (20.4, 29.4, -60), [("wait", .2), ("swim", 237, 6, 25)], (None, ("<", 24.6), None)),
    ("dive from the hold", (39.7, 5.6, -60), [("wait", .2), ("swim", 90, 4, 35)], (None, (">", 9), None)),
    ("swim to the bell", (14, 14.4, S + 60), [("swim", 65, 1.8, 0), ("swim", 65, .5, -80)], (15.2, 17, None)),
]
for n, x, y, yaw in (("dock", 7.6, 5.8, 180), ("pool west", 20.1, 30.4, 0), ("pool east", 20.9, 30.4, 180), ("hold", 40, 6.1, 180)):
    TESTS.append((f"out of the {n} water", (x, y, -70), [("climb", yaw, 3)], (None, None, over(0))))
WEST, SOUTH, EAST = ((11, 7.7), (13.9, 9.3), (17.6, 12.4), (19.6, 14.3), (22, 15.6)), ((29.4, 13), (30.05, 12.15), (31.7, 11.5), (33.4, 10.7), (35.2, 9.6), (36.4, 7.6)), ((45, 13.2), (45, 10.55), (45, 7.6))
for n, p, back, forth in (("west tunnel", WEST, ("<", 11.8), (">", 21.2)), ("south tunnel", SOUTH, ("<", 30.6), (">", 36)), ("east tunnel", EAST, (">", 12.8), ("<", 8))):
    g = (lambda v: (v, None, 0)) if n != "east tunnel" else (lambda v: (None, v, 0))
    TESTS += [along(n, 0, g(forth), *p), along(n + " back", 0, g(back), *p[::-1])]
    TESTS += [along("high " + n, 0, g(forth), *p), along("high " + n + " back", 0, g(back), *p[::-1])]
