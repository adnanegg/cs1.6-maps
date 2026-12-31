"""Stairs, steps and doors before the blasts; "high ...": the ways that they open and shut, with everything fallen (lab/walks.py, lab/hightide.py). x and y in cells."""
import math
UNIT, MID = 128, (18.5 * 128, 21.5 * 128)
UP, G = 144, -144
over = lambda v: (">", v - 6)  # noqa: E731


def along(name, z, goal, *p):
    return (name, (*p[0], z), [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) * 128 / 205 + .15, 2)) for a, b in zip(p, p[1:])], goal)


TESTS = [
    along("middle stairs", 0, (None, None, over(UP)), (23, 22.8), (20.1, 22.8)), along("middle stairs down", UP, (None, None, ("<", 6)), (20.2, 22.8), (23.2, 22.8)),
    along("cellar steps", 0, (None, None, ("<", G + 6)), (22.6, 19.6), (22.6, 16)), along("cellar steps up", G, (None, None, over(0)), (22.6, 16), (22.6, 19.6)),
    along("boiler steps", 0, (None, None, ("<", G + 6)), (24, 9.8), (27, 9.8)), along("boiler steps up", G, (None, None, over(0)), (27.4, 9.8), (24, 9.8)),
    along("west stairs", 0, (None, None, over(UP)), (15.4, 29.8), (15.4, 33)), along("east stairs", 0, (None, None, over(UP)), (28.8, 28.4), (28.8, 31.4)),
    along("door to the stairs", 0, (None, (">", 22.1), None), (23.3, 20.6), (23.3, 22.6)),
    along("high door to the stairs is shut", 0, (None, ("<", 21.6), None), (23.3, 20.6), (23.3, 22.6)),
    along("high ramp", 0, (None, (">", 17.4), over(UP)), (18.1, 14), (18.1, 18.4)), along("high ramp west edge", 0, (None, (">", 17.4), over(UP)), (17.3, 14), (17.3, 18.4)), along("high ramp down", UP, (None, ("<", 14.6), ("<", 6)), (18.1, 18.2), (18.1, 13.8)),
    along("high bridge", UP, (None, (">", 28), over(UP)), (17.25, 23), (17.25, 28.8)), along("high bridge back", UP, (None, ("<", 23.2), over(UP)), (17.25, 28.8), (17.25, 22.6)),
    along("high through the fallen wall", 12, (None, (">", 27.6), None), (20.5, 24.6), (20.5, 28.4)), along("high out of the hall", 0, (None, ("<", 25.4), None), (20.5, 28.4), (20.5, 24.8)),
    along("high hole in the boiler house", 0, (None, ("<", 10.4), None), (22.85, 11.8), (22.85, 9.9)),
    along("wall of the hall holds", 0, (None, ("<", 26.8), None), (20.5, 25), (20.5, 28)), along("wall of the boiler house holds", 0, (None, (">", 11.3), None), (22.85, 12), (22.85, 9.9)),
]
