"""The bay at low and at high water, stairs, roofs and the two ways through the sluices, tried with a real player (lab/walks.py). Cells of 128 units. "high ...": with the tide in."""
import math
UNIT, MID = 128, (20 * 128, 18 * 128)
F, G = -64, -168


def along(name, z, goal, *p, end=()):
    steps = [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) * 128 / (150 if name.startswith("high ") else 205) + .15, 2)) for a, b in zip(p, p[1:])]
    return (name, (*p[0], z), steps + list(end), goal)


over = lambda v: (">", v - 6)  # noqa: E731
DRAIN, RACE = ((22.6, 13.2), (22.6, 15.5), (20, 18.6), (19.7, 21.2)), ((28.6, 12.6), (30.4, 11.5), (31.4, 10.5), (33.4, 10.3))
OUT = {"well": ("climb", 270, 1.6), "pit": ("climb", 90, 1.6)}
BRIDGE_N, BRIDGE_W = ((18.3, 28.8), (21.4, 25.8), (21.5, 22.8)), ((8.9, 18.47), (16.3, 19.66), (19, 20))
SHARED = [
    along("south gate up", F, (None, (">", 17.2), over(0)), (21.5, 14.4), (21.5, 18)), along("slipway up", F, (None, ("<", 8.4), over(0)), (12.4, 12.4), (11.4, 9.2), (9.9, 6.8)),
    along("jetty steps up", F, (("<", 8.4), None, over(0)), (10.8, 21.4), (8, 20.2)), along("strand steps up", F, ((">", 33), None, over(0)), (30.4, 20.8), (32.6, 21.2), (35, 21.6)),
    along("north strand up", F, ((">", 32), None, over(0)), (29.2, 24.3), (30.8, 25.2), (32.6, 26.1)), along("shed slip up", F, (None, ("<", 8.4), over(0)), (20.2, 10.8), (20.2, 7.8)),
]
HIGH = [("high " + n, *q) for n, *q in (                                          # the floating bridges: at low water they lie on the sand, below both gates
    along("bridge to the north gate", 0, (None, ("<", 23.4), None), *BRIDGE_N), along("and back", 0, (None, (">", 28.4), None), *BRIDGE_N[::-1]),
    along("bridge to the breach", 0, ((">", 18), None, None), *BRIDGE_W), along("and back west", 0, (("<", 9.4), None, None), *BRIDGE_W[::-1]))]
TESTS = SHARED + [("high " + n, p, [(k, y, q * 1.5) for k, y, q in s], g) for n, p, s, g in SHARED] + HIGH + [
    along("rampart stair", 0, (None, None, over(136)), (24, 21.9), (25.45, 18.8)),
    along("shed stair", 48, (None, None, ("<", 10)), (22.9, 4.4), (22.9, 7.4)), along("shed stair up", 0, (None, None, over(48)), (22.9, 7.5), (22.9, 4)),
    along("gully west out", G, (None, None, over(F)), (13.9, 14.2), (12.8, 15.2), (10.8, 17.5)), along("gully east out", G, (None, None, over(F)), (27.4, 12.8), (28.8, 16.6)), along("gully south out", G, (None, None, over(F)), (17.4, 12.9), (17.4, 9.8)),
    along("drain", G, (None, (">", 20.8), None), *DRAIN), along("tail race", G, ((">", 32.8), None, None), *RACE),
    ("out of the trawler", (24.4, 28, F + 48), [("jump", 260, 1.2, .25)], (None, ("<", 26.6), None)),
    ("high up the well", (19.7, 21.7, G), [OUT["well"]], (None, None, over(20))), ("high up the pit", (34.3, 10.1, G), [("climb", 270, 1.8)], (None, None, over(0))),
    along("high drain", G, (None, (">", 20.8), None), *DRAIN), along("high tail race", G, ((">", 32.8), None, None), *RACE),
    along("high into the mill", F, ((">", 31.9), None, over(0)), (29.4, 13.2), (32.4, 13.2)), along("high into the salt store", F, (None, ("<", 8.4), over(0)), (27.6, 11), (27.6, 7.6)),
    ("high up from the bottom", (22.4, 12.3, G), [("jump", 0, 1.5)], (None, None, (">", -90))),
]
