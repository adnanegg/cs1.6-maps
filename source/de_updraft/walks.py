"""Updrafts, bridges and the way below, tried with a real player (lab/walks.py). Positions in cells of 128 units."""
import math
UNIT, MID = 128, (20 * 128, 17 * 128)
HI, LOW, ROOF = 160, -144, 288


def along(name, z, goal, *p):
    steps = [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) * 128 / 205 + .15, 2)) for a, b in zip(p, p[1:])]
    return (name, (*p[0], z), steps, goal)


X = Y = lambda v: v
over = lambda v: (">", v - 6)  # noqa: E731
TESTS = [
    *((f"wind to the {n} roof from {round(a)}, {how}", (x - 2.5 * math.cos(math.radians(a)), y - 2.5 * math.sin(math.radians(a)), 0), [(how, a, 2.2, .62)] if how == "jump" else [(how, a, 2.6)], ("land", *field))
      for n, x, y, turns, field in (("kite", 17.95, 17.05, (45, 60), (18.6, 16.5, 24.3, 21.5, HI)), ("loft", 11, 21.35, (75, 90, 105), (9.3, 22.3, 13.3, 26.1, HI)), ("mill", 36.4, 6.2, (80, 90), (29.7, 8.1, 37.3, 13.5, ROOF)))
      for a in turns for how in ("go", "jump")),
    ("off the ledge without wind", (19.0, 14.9, 0), [("go", 0, 1.6), ("wait", 2)], (None, None, ("<", -200))),
    along("rope bridge", 0, (None, (">", Y(26)), None), (6.3, 19), (7.4, 25), (7.6, 27)), along("rope bridge back", 0, (None, ("<", Y(19)), None), (7.5, 26), (7.3, 24.6), (6.2, 18.4)),
    along("covered bridge", 0, (None, (">", Y(23.4)), None), (13.9, 17.2), (15.4, 21.3), (15.8, 24.2)), along("stone bridge", 0, ((">", X(26.6)), None, None), (20.4, 4.4), (26, 6.6), (27.6, 7.2)), along("stone bridge back", 0, (("<", X(20.6)), None, None), (27, 7), (26, 6.6), (21, 4.5), (19.6, 4.4)),
    along("way down", 0, (None, None, ("<", LOW + 10)), (18.8, 8.4), (18.2, 10.6), (19.9, 11.7), (21, 12.2)), along("way across and up", LOW, (None, None, over(0)), (20.4, 11.9), (22.3, 12.75), (23.4, 13.35), (24.8, 15.6), (25.8, 20.2), (26, 21)),
    along("way back", LOW, (None, ("<", Y(9)), over(0)), (22.2, 12.7), (19.9, 11.7), (18.2, 10.6), (18.8, 8), (18.8, 7)),
    along("kite steps", HI, (None, None, ("<", 8)), (22.6, 20.2), (22.2, 24)), along("kite steps up", 0, (None, None, over(HI)), (22.2, 24), (22.6, 20)), along("loft steps", 0, (None, None, over(HI)), (10.9, 28.6), (11.4, 24.6)),
    along("mill gallery", 0, (None, None, over(128)), (35.5, 9.1), (36.6, 9.1), (36.6, 13.4)), along("hopper", ROOF, (None, None, ("<", 140)), (33.4, 11.4), (35.6, 11.5)),
]
