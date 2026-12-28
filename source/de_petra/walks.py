"""Paths, ladders, stairs, the well and the sluice that lab/walks.py tries with a real player. Plan positions in units."""
import math
MID, HI, LOW = (2900, 2700), 256, -144
U = lambda z: (">", z - 6)  # noqa: E731
D = lambda z: ("<", z + 12)  # noqa: E731


def along(name, z, goal, *p):
    """Walk from point to point."""
    steps = [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) / 235 + .1, 2)) for a, b in zip(p, p[1:])]
    return (name, (*p[0], z), steps, (None, None, goal))


def both(name, z0, z1, *p):
    lo, hi = (U(z1), D(z0)) if z1 > z0 else (D(z1), U(z0))
    return [along(name, z0, lo, *p), along(name + " back", z1, hi, *p[::-1])]


TESTS = [
    *both("siq mouth", 64, 0, (1300, 790), (1615, 712), (1860, 652), (2000, 680)), *both("processional", 0, HI, (2740, 2930), (2740, 2790), (2760, 2380), (2760, 2300)),
    *both("siq stairs", 0, HI, (2240, 1250), (2090, 1360), (2060, 1760), (2380, 1900), (2560, 1960)), *both("rim stairs", 0, 160, (1130, 2830), (1130, 2900), (1130, 3180), (1140, 3290)),
    *both("theatre seats", 0, 160, (1500, 3760), (960, 3760)), *both("rim path", 32, 160, (3160, 4240), (2820, 4540), (2240, 4640), (1760, 4560)),
    *both("tunnel", 64, 0, (1380, 1040), (1440, 1080), (1600, 1180), (1700, 1310)), *both("camp stairs", 64, 0, (4360, 4210), (4300, 4180), (3980, 3920), (3700, 3400)),
    *both("wadi", 64, 0, (900, 1160), (900, 1220), (690, 1690), (1080, 2160), (1000, 2640), (1300, 2960)), *both("east gully", 0, 64, (4160, 2260), (4460, 2640), (4780, 3060), (4640, 3640), (4800, 4080)),
    *both("store back", 0, 60, (4260, 3385), (4400, 3400), (4680, 3444)), *both("priests way", 0, 48, (4780, 1860), (4860, 1860), (5060, 1905), (5135, 2080), (5130, 2400), (5020, 2860), (4760, 3040)),
    along("treasury door", 0, U(0), (4200, 1860), (4700, 1860)), along("side chamber", 0, U(0), (4620, 1960), (4620, 2200)), along("home west", 0, U(0), (1000, 2490), (1500, 2490)), along("home east", 0, U(0), (2240, 2820), (2060, 2760), (1840, 2630)),
    along("bed cave", 0, U(0), (1660, 2500), (1660, 2280)), along("store door", 0, U(0), (3780, 3300), (4160, 3300)), along("eagle ledge", HI, U(HI), (2960, 2130), (3200, 2060), (3225, 2060)),
    ("court ladder up", (3380, 2060, 0), [("climb", 180, 2.6)], (None, None, U(HI))), ("down the well", (2740, 2160, HI), [("go", 270, .8), ("wait", 2)], (None, None, ("<", 0))),
    ("swim out", (2620, 2160, -60), [("swim", 290, .1, 0), ("swim", 130, 2.4, 0), ("go", 126, 1.6), ("go", 81, 1.6)], (None, None, (">", -70))),
]
