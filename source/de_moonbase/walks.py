"""Air locks, gravity, roofs and the ways to B, tried with a real player (lab/walks.py). Cells of 128 units."""
import math
UNIT, MID = 128, (21 * 128, 18 * 128)
B, A = -200, -96


def along(name, z, goal, *p, wait=0):
    steps = [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) * 128 / 205 + .15, 2)) for a, b in zip(p, p[1:])]
    return (name, (*p[0], z), ([("wait", wait)] if wait else []) + steps, goal)


over = lambda v: (">", v - 6)  # noqa: E731
TESTS = [
    along("west lock in", 0, ((">", 12.4), None, None), (8.6, 21.5), (9.4, 21.5), (13, 21.5)), along("west lock out", 0, (("<", 8.4), None, None), (11.6, 21.5), (7.4, 21.5)),
    along("south lock", 0, (None, ("<", 13), None), (21, 15.6), (21, 12)), along("east lock", 0, ((">", 35), None, None), (32, 22), (36, 22)), along("rim lock and drop", 0, (("<", 13.4), None, ("<", A + 10)), (16.4, 28.4), (12.4, 28.4)),
    along("garage west", 0, (("<", 25.8), None, None), (29, 33.1), (25, 33.1)), along("garage east", 0, ((">", 38), None, None), (35.4, 30), (38.8, 30)),
    along("ramp", 0, (None, None, ("<", B + 10)), (37.8, 12.6), (40.6, 12.3), (41, 9.4), (39.6, 7.6), (37, 8.6)), along("ramp up", B, (("<", 38.4), None, over(0)), (37, 8.6), (39.6, 7.6), (41, 9.4), (40.5, 12.3), (37.6, 12.6)),
    along("conveyor", 0, (None, None, ("<", B + 10)), (38, 18), (35.8, 18), (34.7, 17.7), (34, 15.7), (33.9, 14)), along("conveyor up", B, ((">", 37.4), None, over(0)), (33.9, 14), (34, 15.7), (34.7, 17.8), (35.8, 18), (38.3, 18)),
    along("lab stair", 0, ((">", 29), None, ("<", B + 10)), (26.4, 16), (26.4, 11.1), (30.2, 11)), along("lab stair up", B, (None, (">", 15.2), over(0)), (29, 11), (26.4, 11), (26.4, 16)),
    along("lava tube", A, (None, ("<", 13.2), over(0)), (12.2, 27.7), (14.2, 24.4), (15.9, 17), (17.2, 12.6)), along("lava tube back", 0, (None, (">", 27), ("<", A + 10)), (17.3, 12.6), (15.9, 17), (14.2, 24.4), (12.2, 27.8)),
    ("jump onto the gallery roof", (7.3, 20.9, 0), [("jump", 0, 2.4)], (None, None, over(128))), ("jump out of the crater", (13.5, 28.4, A), [("jump", 0, 2.2)], ((">", 13.6), None, over(0))),
    ("no such jump inside", (14.4, 21.6, 0), [("jump", 0, 1.5)], (None, None, ("<", 60))),
    ("hatch ladder", (23.9, 22.5, 0), [("go", 0, 4)], (None, None, over(208))),
]
