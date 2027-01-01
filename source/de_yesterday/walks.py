"""Every time door both ways and in all three lanes, the fallen bridge, stairs, roofs and the way into the mill from above, tried with a real player (lab/walks.py). x and y in cells, y from the middle of the canal of the town."""
import math
UNIT, MID = 128, (20 * 128, 27 * 128)
OY = (13.4, 40.4)
UP, G = 144, -120
DOORS = {"bakery": (10.625, 4.5625), "watchmaker": (20.375, 5.125), "porter": (29.625, 4.4375), "post": (11.375, -5.375), "tailor": (23.375, -4.875)}


def along(name, e, z, goal, *p):
    steps = [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) * 128 / 205 + .15, 2)) for a, b in zip(p, p[1:])]
    return (name, (p[0][0], p[0][1] + OY[e], z), steps, goal)


TESTS = []
for n, (x, y) in DOORS.items():
    for e in (0, 1):
        for d in (1, -1):
            for k in (-.24, 0, .24):
                there = y + OY[1 - e] + d * .4
                TESTS.append((f"time door {n} {('1920', 'today')[e]} {('south', 'north')[d > 0]} {k}", (x + k, y + OY[e] - d * .75, 0), [("go", 90 * d % 360, .9)], ((x + k), there + d * .1, None)))
over = lambda v: (">", v - 6)  # noqa: E731
TESTS += [
    along("bridge of 1920", 0, 0, (None, ("<", 13.4 - 1.6), None), (16.65, 2.1), (16.65, -2.1)), along("bridge of 1920 back", 0, 0, (None, (">", 13.4 + 1.6), None), (16.65, -2.1), (16.65, 2.1)),
    along("over the fallen bridge north", 1, 0, (None, (">", 40.4 + 1.4), over(0)), (16.6, -2), (16.7, 2.2)), along("over the fallen bridge south", 1, 0, (None, ("<", 40.4 - 1.5), over(0)), (16.7, 2), (16.6, -2.2)),
    along("planks", 1, 0, (None, ("<", 40.4 - 1.9), None), (30.35, 1.3), (30.35, -2.5)),
    along("quay steps north", 1, G, (None, None, over(0)), (26.4, .5), (30, .33)), along("quay steps south", 1, G, (None, None, over(0)), (12.7, -1.4), (9, -1.55)),
    along("porter's stairs", 0, 0, (None, None, over(UP)), (30.6, 3.1), (31.74, 3.1), (31.75, 5.6)), along("porter's stairs today", 1, 0, (None, None, over(UP)), (30.6, 3.1), (31.74, 3.1), (31.75, 5.6)),
    along("bridge to the mill", 0, UP, (None, (">", 13.4 + 9), None), (28.75, 5.8), (28.75, 9.3)), along("stairs of the mill", 0, 0, (None, None, over(UP)), (22.55, 10.4), (22.55, 9.32), (25.6, 9.32)),
    along("boarding house stairs", 0, 0, (None, None, over(UP)), (14.4, -6.1), (14.4, -3.6)), along("boarding house stairs today", 1, 0, (None, None, over(UP)), (14.4, -6.1), (14.4, -3.6)),
    along("rubble hill", 1, 0, (None, None, over(UP + 8)), (19.7, -1.9), (19.5, -5.6)), along("off the roof", 1, UP + 8, (None, None, ("<", 10)), (20, -6.6), (20, -8.4)),
]
